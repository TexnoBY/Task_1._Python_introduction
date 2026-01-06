from abc import ABC, abstractmethod
from app.models.analytics import AnalyticsRoomStudentCount


class IStudentCountRepository(ABC):
    
    @abstractmethod
    async def get_rooms_with_student_count(self) -> list[AnalyticsRoomStudentCount]:
        pass