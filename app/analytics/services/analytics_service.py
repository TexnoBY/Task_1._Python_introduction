import logging
from app.analytics.services.student_count_service import StudentCountService
from app.analytics.services.age_analytics_service import AgeAnalyticsService
from app.analytics.services.sex_analytics_service import SexAnalyticsService
from app.models.analytics import (
    AnalyticsRoomStudentCount,
    AnalyticsRoomAvgAge,
    AnalyticsRoomAgeDiff,
    AnalyticsRoomNameWithMixedSex
)

logger = logging.getLogger(__name__)


class AnalyticsService:
    
    def __init__(
        self,
        student_count_service: StudentCountService,
        age_analytics_service: AgeAnalyticsService,
        sex_analytics_service: SexAnalyticsService
    ):
        self.student_count_service = student_count_service
        self.age_analytics_service = age_analytics_service
        self.sex_analytics_service = sex_analytics_service
    
    async def get_rooms_with_student_count(self) -> list[AnalyticsRoomStudentCount]:
        logger.info("Getting rooms with student count")
        return await self.student_count_service.get_rooms_with_student_count()
    
    async def get_rooms_with_lowest_avg_age(self, limit: int = 5) -> list[AnalyticsRoomAvgAge]:
        logger.info(f"Getting rooms with lowest average age, limit={limit}")
        return await self.age_analytics_service.get_rooms_with_lowest_avg_age(limit)
    
    async def get_rooms_with_max_age_diff(self, limit: int = 5) -> list[AnalyticsRoomAgeDiff]:
        logger.info(f"Getting rooms with max age difference, limit={limit}")
        return await self.age_analytics_service.get_rooms_with_max_age_diff(limit)
    
    async def get_rooms_with_mixed_sex(self) -> list[AnalyticsRoomNameWithMixedSex]:
        logger.info("Getting rooms with mixed sex")
        return await self.sex_analytics_service.get_rooms_with_mixed_sex()