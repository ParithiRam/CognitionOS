from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.core.database import cognee_engine
from app.core.cache import cache
from app.core.analytics import analytics
from app.core.kafka import producer
from app.api import events, agents, query, graph
from app.api import memory, mcp, software, company, security_advanced, predict, coordination, dashboard
import structlog

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("starting cognitionos", version=settings.app_version)
    await cognee_engine.initialize()
    await cache.connect()
    analytics.connect()
    producer.connect()
    yield
    await cognee_engine.close()
    await cache.close()
    analytics.close()
    producer.close()
    logger.info("cognitionos shut down")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Core routes
app.include_router(events.router, prefix="/api/v1")
app.include_router(agents.router, prefix="/api/v1")
app.include_router(query.router, prefix="/api/v1")
app.include_router(graph.router, prefix="/api/v1")

# Enterprise feature routes
app.include_router(memory.router, prefix="/api/v1")
app.include_router(mcp.router, prefix="/api/v1")
app.include_router(software.router, prefix="/api/v1")
app.include_router(company.router, prefix="/api/v1")
app.include_router(security_advanced.router, prefix="/api/v1")
app.include_router(predict.router, prefix="/api/v1")
app.include_router(coordination.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "version": settings.app_version,
        "service": settings.app_name,
        "cognee": cognee_engine.initialized,
        "features": [
            "agent_observability", "memory_observatory", "mcp_intelligence",
            "software_intelligence", "company_intelligence", "security",
            "predictive_intelligence", "multi_agent_coordination", "dashboard",
        ],
    }
