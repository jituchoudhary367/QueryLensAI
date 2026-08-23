from celery import shared_task
from sqlalchemy.orm import Session
from typing import Dict, Any

from ..platform_db.database import SessionLocal
from ..platform_db.models.dashboard_plan import DashboardPlan
from ..platform_db.models.connection import Connection
from ..ai.visualization.dashboard_planner import DashboardPlanner
from ..ai.text_to_sql.schema_retriever import SchemaRetriever
from ..ai.text_to_sql.sql_validator import SQLValidator
from ..db.query_executor import QueryExecutor

from ..powerbi.dataset_service import DatasetService
from ..powerbi.report_service import ReportService
from ..powerbi.dashboard_service import DashboardService

@shared_task(bind=True)
def generate_dashboard_task(self, plan_id: int, channel_id: str = None):
    """
    1. Loads the approved DashboardPlan.
    2. Plans independent SQL queries for each visual.
    3. Validates each query through the Phase 1 SQLValidator.
    4. Executes the queries.
    5. Transforms data and pushes to Power BI.
    """
    from ..api.stream.redis_client import publish_status
    
    db = SessionLocal()
    try:
        if channel_id: publish_status(channel_id, "planning", {"message": "Loading plan and analyzing schema..."})
        plan = db.query(DashboardPlan).filter(DashboardPlan.id == plan_id).first()
        if not plan:
            if channel_id: publish_status(channel_id, "error", {"message": "Plan not found"})
            return {"status": "error", "message": "Plan not found"}
            
        conn_model = db.query(Connection).filter(Connection.id == plan.connection_id).first()
        
        # 1. Retrieve Schema for Planning
        retriever = SchemaRetriever(db, conn_model.id)
        schema = retriever.retrieve_relevant_schema(plan.request_text)
        
        # 2. Plan independent SQL
        planner = DashboardPlanner(db_engine=conn_model.engine)
        sql_plans = planner.plan_sql_for_visuals(plan.spec_json, schema)
        
        # 3. Validate & Execute
        if channel_id: publish_status(channel_id, "executing sql", {"message": f"Executing {len(sql_plans)} independent SQL queries..."})
        validator = SQLValidator(db_engine=conn_model.engine, db=db, connection_id=conn_model.id)
        executor = QueryExecutor(conn_model.get_connection_url())
        
        datasets_data = {}
        for visual_plan in sql_plans:
            sql = visual_plan["sql"]
            # Validate through Phase 1 Policy Engine
            validation = validator.validate(sql)
            if not validation["is_safe"]:
                raise Exception(f"Validation failed for visual {visual_plan['title']}: {validation['reason']}")
            
            # Apply row limits/timeouts if rewritten
            final_sql = validation.get("rewritten_sql", sql)
            
            # Execute independently
            result = executor.execute_query(final_sql)
            datasets_data[visual_plan["title"]] = result
            
        # 4. Power BI Adapter execution
        if channel_id: publish_status(channel_id, "preparing dataset", {"message": "Creating Power BI datasets..."})
        dataset_svc = DatasetService()
        report_svc = ReportService()
        dashboard_svc = DashboardService()
        
        # Simulating creating a dataset
        schema_def = {"tables": [{"name": "MainTable", "columns": []}]} # Simplified
        dataset_id = dataset_svc.create_dataset(plan.spec_json.get("dashboard_title", "Generated Dashboard"), schema_def)
        
        if channel_id: publish_status(channel_id, "publishing to power bi", {"message": "Publishing data and generating report..."})
        # Simulating pushing data
        for title, result in datasets_data.items():
            dataset_svc.push_data(dataset_id, "MainTable", result["rows"])
            
        # Create Report
        report_id = report_svc.create_report(dataset_id, f"Report for {plan.id}")
        report_svc.configure_visuals(report_id, plan.spec_json.get("visuals", []))
        
        # Create Dashboard
        dash_id = dashboard_svc.create_dashboard(plan.spec_json.get("dashboard_title", "Generated Dashboard"))
        for visual in plan.spec_json.get("visuals", []):
            dashboard_svc.pin_visual(dash_id, report_id, dataset_id, visual.get("title"))
            
        plan.status = "deployed"
        db.commit()
        
        if channel_id: publish_status(channel_id, "done", {"message": "Dashboard successfully deployed.", "embedUrl": "https://app.powerbi.com/reportEmbed?reportId=dummy", "token": "dummy_token"})
        
        return {"status": "success", "dashboard_id": dash_id, "report_id": report_id, "dataset_id": dataset_id}
        
    except Exception as e:
        if channel_id: publish_status(channel_id, "error", {"message": f"Generation failed: {str(e)}"})
        if plan:
            plan.status = "failed"
            db.commit()
        return {"status": "error", "message": str(e)}
    finally:
        db.close()
