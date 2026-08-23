from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from . import schemas
from ..deps import get_db
from ...platform_db.models.connection import Connection
from ...platform_db.models.dashboard_plan import DashboardPlan
from ...ai.text_to_sql.schema_retriever import SchemaRetriever
from ...ai.visualization.intent import IntentDetector
from ...ai.visualization.visualization_spec_generator import VisualizationSpecGenerator

router = APIRouter()

@router.post("/plan", response_model=schemas.PlanResponse)
def request_dashboard_plan(req: schemas.PlanRequest, db: Session = Depends(get_db)):
    """
    1. Checks if the request is actually a dashboard request.
    2. Extracts schema context.
    3. Generates a JSON visualization specification.
    4. Saves it in 'pending_approval' state.
    """
    conn = db.query(Connection).filter(Connection.id == req.connection_id).first()
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
        
    intent_detector = IntentDetector()
    is_viz = intent_detector.is_visualization_request(req.request)
    
    if not is_viz:
        raise HTTPException(status_code=400, detail="This doesn't seem to be a dashboard request. Try using the normal query window.")
        
    # Retrieve schema (context)
    retriever = SchemaRetriever(db, req.connection_id)
    relevant_schema = retriever.retrieve_relevant_schema(req.request)
    
    # Generate Spec
    spec_generator = VisualizationSpecGenerator()
    try:
        spec_dict = spec_generator.generate_spec(req.request, relevant_schema)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate spec: {str(e)}")
        
    # Save Plan
    plan = DashboardPlan(
        connection_id=req.connection_id,
        request_text=req.request,
        spec_json=spec_dict,
        status="pending_approval"
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)
    
    return plan

@router.get("/plans", response_model=List[schemas.PlanResponse])
def get_plans(connection_id: int = None, db: Session = Depends(get_db)):
    query = db.query(DashboardPlan)
    if connection_id:
        query = query.filter(DashboardPlan.connection_id == connection_id)
    return query.all()

from fastapi import Header
import json

@router.post("/plans/{plan_id}/approve")
def approve_plan(plan_id: int, channel_id: str = None, idempotency_key: str = Header(None), db: Session = Depends(get_db)):
    """
    Approves the plan and triggers the background worker to execute SQL 
    and push to Power BI.
    Uses Idempotency-Key to prevent duplicate deployments.
    """
    from ..stream.redis_client import redis_client
    
    if idempotency_key:
        cache_key = f"idemp_viz_{idempotency_key}"
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)
            
    plan = db.query(DashboardPlan).filter(DashboardPlan.id == plan_id).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
        
    if plan.status != "pending_approval":
        raise HTTPException(status_code=400, detail="Plan is already approved or deployed")
        
    plan.status = "approved"
    db.commit()
    
    # Trigger Celery Worker for Generation
    from ...workers.dashboard_generation import generate_dashboard_task
    task = generate_dashboard_task.delay(plan.id, channel_id)
    
    response_data = {"message": "Plan approved. Generation started.", "task_id": task.id}
    
    if idempotency_key:
        redis_client.setex(f"idemp_viz_{idempotency_key}", 3600, json.dumps(response_data))
        
    return response_data
