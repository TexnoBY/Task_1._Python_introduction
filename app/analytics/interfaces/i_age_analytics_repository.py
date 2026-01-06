from abc import ABC, abstractmethod
from app.models.analytics import AnalyticsRoomAvgAge, AnalyticsRoomAgeDiff


class IAgeAnalyticsRepository(ABC):
    
    @abstractmethod
    async def get_rooms_with_lowest_avg_age(self, limit: int = 5) -> list[AnalyticsRoomAvgAge]:
        pass
    
    @abstractmethod
    async def get_rooms_with_max_age_diff(self, limit: int = 5) -> list[AnalyticsRoomAgeDiff]:
        pass