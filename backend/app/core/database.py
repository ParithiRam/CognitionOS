import cognee
from app.config import settings
from app.core.cache import cache
from app.core.analytics import analytics
from app.core.event_bus import event_bus
import structlog
import os

logger = structlog.get_logger(__name__)


class CogneeEngine:
    def __init__(self):
        self.initialized = False

    async def initialize(self):
        if self.initialized:
            return

        logger.info("initializing cognee engine")

        os.environ["ENABLE_BACKEND_ACCESS_CONTROL"] = "false"

        if settings.nvidia_api_key:
            os.environ["OPENAI_API_KEY"] = settings.nvidia_api_key
            os.environ["OPENAI_BASE_URL"] = settings.nvidia_base_url
            cognee.config.set_llm_provider(settings.cognee_llm_provider)
            cognee.config.set_llm_model(settings.cognee_llm_model)

        cognee.config.set_embedding_provider(settings.cognee_embedding_provider)
        cognee.config.set_embedding_model(settings.cognee_embedding_model)

        logger.info(
            "cognee engine initialized",
            graph_db="default (cognee internal)",
            llm=settings.cognee_llm_model,
            llm_provider=settings.cognee_llm_provider,
            embedding=settings.cognee_embedding_model,
        )
        self.initialized = True

    async def close(self):
        logger.info("cognee engine shutting down")
        self.initialized = False


cognee_engine = CogneeEngine()
