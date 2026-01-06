import logging
from app.database.interfaces.database_connection import IDatabaseConnection
from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.analytics.interfaces.i_student_count_repository import IStudentCountRepository
from app.models.analytics import AnalyticsRoomStudentCount
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError

logger = logging.getLogger(__name__)


class StudentCountRepository(IStudentCountRepository):
    
    def __init__(self, connection: IDatabaseConnection, query_provider: IQueryProvider):
        self.connection = connection
        self.query_provider = query_provider
    
    async def get_rooms_with_student_count(self) -> list[AnalyticsRoomStudentCount]:
        try:
            logger.info("Выполнение запроса get_rooms_with_student_count")
            
            results = await self.query_provider.execute_query(
                'rooms_with_student_count', 
                self.connection
            )
            
            data = [
                AnalyticsRoomStudentCount(
                    room_name=row[0],
                    students_count=row[1]
                )
                for row in results
            ]
            
            logger.info(f"Получено {len(data)} записей")
            return data
            
        except Exception as e:
            logger.error(f"Ошибка при выполнении запроса get_rooms_with_student_count: {e}")
            raise AnalyticsQueryError(
                message=f"Failed to execute query: {e}",
                query_name="get_rooms_with_student_count",
                original_error=e
            )