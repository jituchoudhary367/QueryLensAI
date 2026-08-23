from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .api.connections.router import router as connections_router
from .api.schema.router import router as schema_router
from .api.query.router import router as query_router
from .api.saved_queries.router import router as saved_queries_router
from .api.analysis.router import router as analysis_router
from .api.visualization.router import router as visualization_router
from .platform_db.database import Base, engine

import logging
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

# Set up basic structured logging
logging.basicConfig(
    level=logging.INFO,
    format='{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}'
)
logger = logging.getLogger(__name__)

# Initialize OpenTelemetry for Phase 2 basic hooks
trace.set_tracer_provider(TracerProvider())
trace.get_tracer_provider().add_span_processor(
    SimpleSpanProcessor(ConsoleSpanExporter())
)

# Initialize Prometheus Metrics
from prometheus_client import make_asgi_app, Counter, Histogram
visualization_requests_total = Counter('visualization_requests_total', 'Total number of dashboard requests')
dashboard_generation_success_total = Counter('dashboard_generation_success_total', 'Total successful dashboard generations')
dashboard_generation_failure_total = Counter('dashboard_generation_failure_total', 'Total failed dashboard generations')
powerbi_api_latency = Histogram('powerbi_api_latency_seconds', 'Latency of Power BI API calls')
query_execution_latency = Histogram('query_execution_latency_seconds', 'Latency of NL to SQL Query Executions')
query_errors_total = Counter('query_errors_total', 'Total number of failed queries')

# Create platform tables if they don't exist (useful for dev, migrations better for prod)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

from .api.gateway.middleware import APIGatewayMiddleware

# Expose Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Instrument FastAPI and SQLAlchemy
FastAPIInstrumentor.instrument_app(app)
SQLAlchemyInstrumentor().instrument(engine=engine)

# Add API Gateway Middleware
app.add_middleware(APIGatewayMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(connections_router, prefix=f"{settings.API_V1_STR}/connections", tags=["connections"])
app.include_router(schema_router, prefix=f"{settings.API_V1_STR}/schema", tags=["schema"])
app.include_router(query_router, prefix=f"{settings.API_V1_STR}/query", tags=["query"])
app.include_router(saved_queries_router, prefix=f"{settings.API_V1_STR}/saved-queries", tags=["saved-queries"])
app.include_router(analysis_router, prefix=f"{settings.API_V1_STR}/analysis", tags=["analysis"])
app.include_router(visualization_router, prefix=f"{settings.API_V1_STR}/visualization", tags=["visualization"])

from .api.glossary.router import router as glossary_router
app.include_router(glossary_router, prefix=f"{settings.API_V1_STR}/glossary", tags=["glossary"])

from .api.permissions.router import router as permissions_router
app.include_router(permissions_router, prefix=f"{settings.API_V1_STR}/permissions", tags=["permissions"])

from .api.stream.router import router as stream_router
app.include_router(stream_router, prefix=f"{settings.API_V1_STR}/stream", tags=["stream"])

@app.get("/health")
def health_check():
    return {"status": "ok"}
