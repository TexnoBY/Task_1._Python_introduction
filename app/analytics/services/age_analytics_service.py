import logging
from app.analytics.interfaces.i_age_analytics_repository import IAgeAnalyticsRepository
from app.models.analytics import AnalyticsRoomAvgAge, AnalyticsRoomAgeDiff

logger = logging.getLogger(__name__)


class AgeAnalyticsService:
    
    def __init__(self, repository: IAgeAnalyticsRepository):
        self.repository = repository
    
    async def get_rooms_with_lowest_avg_age(self, limit: int = 5) -> list[AnalyticsRoomAvgAge]:
        logger.info(f"Getting rooms with lowest average age, limit={limit}")
        return await self.repository.get_rooms_with_lowest_avg_age(limit)
    
    async def get_rooms_with_max_age_diff(self, limit: int = 5) -> list[AnalyticsRoomAgeDiff]:
        logger.info(f"Getting rooms with max age difference, limit={limit}")
        return await self.repository.get_rooms_with_max_age_diff(limit)