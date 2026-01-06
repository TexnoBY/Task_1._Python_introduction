import logging
from app.database.interfaces.database_connection import IDatabaseConnection
from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.analytics.interfaces.i_sex_analytics_repository import ISexAnalyticsRepository
from app.models.analytics import AnalyticsRoomNameWithMixedSex
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError

logger = logging.getLogger(__name__)


class SexAnalyticsRepository(ISexAnalyticsRepository):
    
    def __init__(self, connection: IDatabaseConnection, query_provider: IQueryProvider):
        self.connection = connection
        self.query_provider = query_provider
    
    async def get_rooms_with_mixed_sex(self) -> list[AnalyticsRoomNameWithMixedSex]:
        try:
            logger.info("Выполнение запроса get_rooms_with_mixed_sex")
            
            results = await self.query_provider.execute_query(
                'rooms_with_mixed_sex', 
                self.connection
            )
            
            data = [
                AnalyticsRoomNameWithMixedSex(
                    room_name=row[0]
                )
                for row in results
            ]
            
            logger.info(f"Получено {len(data)} записей")
            return data
            
        except Exception as e:
            logger.error(f"Ошибка при выполнении запроса get_rooms_with_mixed_sex: {e}")
            raise AnalyticsQueryError(
                message=f"Failed to execute query: {e}",
                query_name="get_rooms_with_mixed_sex",
                original_error=e
            )