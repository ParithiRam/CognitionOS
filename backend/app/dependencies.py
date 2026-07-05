from app.services.graph_service import graph_service
from app.services.query_engine import query_engine
from app.services.security_scanner import security_scanner
from app.services.memory_observatory import memory_observatory
from app.services.mcp_intelligence import mcp_intelligence
from app.services.software_intelligence import software_intelligence
from app.services.company_intelligence import company_intelligence
from app.services.predictive_intelligence import predictive_intelligence
from app.services.advanced_security import advanced_security
from app.services.coordination_service import coordination
from app.services.dashboard_service import dashboard_service
from app.services.alerts_service import alerts_service


async def get_graph_service():
    return graph_service


async def get_query_engine():
    return query_engine


async def get_security_scanner():
    return security_scanner


async def get_memory_observatory():
    return memory_observatory


async def get_mcp_intelligence():
    return mcp_intelligence


async def get_software_intelligence():
    return software_intelligence


async def get_company_intelligence():
    return company_intelligence


async def get_predictive_intelligence():
    return predictive_intelligence


async def get_advanced_security():
    return advanced_security


async def get_coordination():
    return coordination


async def get_dashboard():
    return dashboard_service


async def get_alerts():
    return alerts_service
