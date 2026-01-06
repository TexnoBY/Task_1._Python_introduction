from abc import ABC, abstractmethod
from app.models.analytics import AnalyticsRoomNameWithMixedSex


class ISexAnalyticsRepository(ABC):
    
    @abstractmethod
    async def get_rooms_with_mixed_sex(self) -> list[AnalyticsRoomNameWithMixedSex]:
        pass