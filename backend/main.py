from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .api.connections.router import router as connections_router
# from .api.schema.router import router as schema_router
# from .api.query.router import router as query_router
from .platform_db.database import Base, engine

# Create platform tables if they don't exist (useful for dev, migrations better for prod)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(connections_router, prefix=f"{settings.API_V1_STR}/connections", tags=["connections"])
# app.include_router(schema_router, prefix=f"{settings.API_V1_STR}/schema", tags=["schema"])
# app.include_router(query_router, prefix=f"{settings.API_V1_STR}/query", tags=["query"])

@app.get("/health")
def health_check():
    return {"status": "ok"}
