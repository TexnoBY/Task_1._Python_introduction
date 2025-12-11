import logging

from app.models.analytics import AnalyticsRoomStudentCount, AnalyticsRoomAvgAge, AnalyticsRoomAgeDiff, AnalyticsRoomNameWithMixedSex
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError

logger = logging.getLogger(__name__)

class AnalyticsRepository:
    def __init__(self, connection):
        self.conn = connection

    async def get_rooms_with_student_count(self) -> list[AnalyticsRoomStudentCount]:
        try:
            logger.info("Выполнение запроса get_rooms_with_student_count")

            async with self.conn.cursor() as cursor:
                await cursor.execute("SELECT * FROM myapp.get_rooms_with_student_count()")
                results = await cursor.fetchall()

                data = [AnalyticsRoomStudentCount(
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

    async def get_5_rooms_with_lowest_avg_age(self) -> list[AnalyticsRoomAvgAge]:
        try:
            logger.info("Выполнение запроса get_5_rooms_with_lowest_avg_age")

            async with self.conn.cursor() as cursor:
                await cursor.execute("SELECT * FROM myapp.get_5_rooms_with_lowest_avg_age()")

                results = await cursor.fetchall()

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
            logger.error(f"Ошибка при выполнении запроса get_5_rooms_with_lowest_avg_age: {e}")
            raise AnalyticsQueryError(
                message=f"Failed to execute query: {e}",
                query_name="get_5_rooms_with_lowest_avg_age",
                original_error=e
            )


    async def get_5_rooms_with_max_age_diff(self) -> list[AnalyticsRoomAgeDiff]:
        try:
            logger.info("Выполнение запроса get_5_rooms_with_max_age_diff")
            
            async with self.conn.cursor() as cursor:
                await cursor.execute("SELECT * FROM myapp.get_5_rooms_with_max_age_diff()")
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
            logger.error(f"Ошибка при выполнении запроса get_5_rooms_with_max_age_diff: {e}")
            raise AnalyticsQueryError(
                message=f"Failed to execute query: {e}",
                query_name="get_5_rooms_with_max_age_diff",
                original_error=e
            )

    async def get_rooms_with_diff_sex(self) -> list[AnalyticsRoomNameWithMixedSex]:
        try:
            logger.info("Выполнение запроса get_rooms_with_diff_sex")
            
            async with self.conn.cursor() as cursor:
                await cursor.execute("SELECT * FROM myapp.get_rooms_with_diff_sex()")
                results = await cursor.fetchall()
                
                data = [
                    AnalyticsRoomNameWithMixedSex(
                        room_name=row[0]
                    )
                    for row in results
                ]
                
                logger.info(f"Получено {len(data)} записей")
                return data
                
        except Exception as e:
            logger.error(f"Ошибка при выполнении запроса get_rooms_with_diff_sex: {e}")
            raise AnalyticsQueryError(
                message=f"Failed to execute query: {e}",
                query_name="get_rooms_with_diff_sex",
                original_error=e
            )

