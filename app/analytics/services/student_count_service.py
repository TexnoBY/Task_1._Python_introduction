import logging
from app.analytics.interfaces.i_student_count_repository import IStudentCountRepository
from app.models.analytics import AnalyticsRoomStudentCount

logger = logging.getLogger(__name__)


class StudentCountService:
    
    def __init__(self, repository: IStudentCountRepository):
        self.repository = repository
    
    async def get_rooms_with_student_count(self) -> list[AnalyticsRoomStudentCount]:
        logger.info("Getting rooms with student count")
        return await self.repository.get_rooms_with_student_count()