import logging
from app.repository.analytics_repository import AnalyticsRepository

logger = logging.getLogger(__name__)


class AnalyticsContext:
    """Контекстный менеджер для аналитических запросов (только чтение)"""
    
    def __init__(self, connection):
        self.conn = connection
        self.analytics = AnalyticsRepository(connection)
    
    async def __aenter__(self):
        return self.analytics
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        # TODO: Future improvement - connection pooling integration
        await self.conn.close()