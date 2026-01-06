import logging
from app.database.interfaces.database_connection import IDatabaseConnection
from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.analytics.interfaces.i_age_analytics_repository import IAgeAnalyticsRepository
from app.models.analytics import AnalyticsRoomAvgAge, AnalyticsRoomAgeDiff
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError

logger = logging.getLogger(__name__)


class AgeAnalyticsRepository(IAgeAnalyticsRepository):
    
    def __init__(self, connection: IDatabaseConnection, query_provider: IQueryProvider):
        self.connection = connection
        self.query_provider = query_provider
    
    async def get_rooms_with_lowest_avg_age(self, limit: int = 5) -> list[AnalyticsRoomAvgAge]:
        try:
            print(f"Выполнение запроса get_rooms_with_lowest_avg_age с limit={limit}")
            
            query = self.query_provider.get_query_text('rooms_with_lowest_avg_age')
            logger.debug(f"Original query: {query}")
            if limit != 5:
                query = query.replace('limit 5', f'limit {limit}').replace('limit 5;', f'limit {limit};')
                logger.debug(f"Modified query: {query}")
            
            async with (await self.connection.cursor()) as cursor:
                try:
                    await cursor.execute(query)
                    results = await cursor.fetchall()
                finally:
                    pass
            
            data = [
                AnalyticsRoomAvgAge(
                    room_name=row[0],
                    avg_age=float(row[1])
                )
                for row in results
            ]
            
            logger.info(f"Получено {len(data)} записей")
            return data
            
        except Exception as e:
            logger.error(f"Ошибка при выполнении запроса get_rooms_with_lowest_avg_age: {e}")
            raise AnalyticsQueryError(
                message=f"Failed to execute query: {e}",
                query_name="get_rooms_with_lowest_avg_age",
                original_error=e
            )
    
    async def get_rooms_with_max_age_diff(self, limit: int = 5) -> list[AnalyticsRoomAgeDiff]:
        try:
            logger.info(f"Выполнение запроса get_rooms_with_max_age_diff с limit={limit}")
            
            query = self.query_provider.get_query_text('rooms_with_max_age_diff')
            if limit != 5:
                query = query.replace('limit 5', f'limit {limit}').replace('limit 5;', f'limit {limit};')
            
            async with (await self.connection.cursor()) as cursor:
                await cursor.execute(query)
                results = await cursor.fetchall()
            
            data = [
                AnalyticsRoomAgeDiff(
                    room_name=row[0],
                    age_diff=float(row[1])
                )
                for row in results
            ]
            
            logger.info(f"Получено {len(data)} записей")
            return data
            
        except Exception as e:
            logger.error(f"Ошибка при выполнении запроса get_rooms_with_max_age_diff: {e}")
            raise AnalyticsQueryError(
                message=f"Failed to execute query: {e}",
                query_name="get_rooms_with_max_age_diff",
                original_error=e
            )