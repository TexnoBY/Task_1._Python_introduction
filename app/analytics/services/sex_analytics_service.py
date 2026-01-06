import logging
from app.analytics.interfaces.i_sex_analytics_repository import ISexAnalyticsRepository
from app.models.analytics import AnalyticsRoomNameWithMixedSex

logger = logging.getLogger(__name__)


class SexAnalyticsService:
    
    def __init__(self, repository: ISexAnalyticsRepository):
        self.repository = repository
    
    async def get_rooms_with_mixed_sex(self) -> list[AnalyticsRoomNameWithMixedSex]:
        logger.info("Getting rooms with mixed sex")
        return await self.repository.get_rooms_with_mixed_sex()