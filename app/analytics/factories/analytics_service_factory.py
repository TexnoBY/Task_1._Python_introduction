from app.database.interfaces.database_connection import IDatabaseConnection
from app.analytics.interfaces.i_query_provider import IQueryProvider
from typing import Optional
from app.analytics.factories.query_provider_factory import QueryProviderFactory
from app.analytics.repositories.student_count_repository import StudentCountRepository
from app.analytics.repositories.age_analytics_repository import AgeAnalyticsRepository
from app.analytics.repositories.sex_analytics_repository import SexAnalyticsRepository
from app.analytics.services.student_count_service import StudentCountService
from app.analytics.services.age_analytics_service import AgeAnalyticsService
from app.analytics.services.sex_analytics_service import SexAnalyticsService
from app.analytics.services.analytics_service import AnalyticsService


class AnalyticsServiceFactory:
    
    @staticmethod
    def create(
        connection: IDatabaseConnection,
        query_provider: Optional[IQueryProvider] = None,
        sql_directory: str = "sql"
    ) -> AnalyticsService:
        
        if query_provider is None:
            query_provider = QueryProviderFactory.create(sql_directory)

        student_count_repo = StudentCountRepository(connection, query_provider)
        age_analytics_repo = AgeAnalyticsRepository(connection, query_provider)
        sex_analytics_repo = SexAnalyticsRepository(connection, query_provider)

        student_count_service = StudentCountService(student_count_repo)
        age_analytics_service = AgeAnalyticsService(age_analytics_repo)
        sex_analytics_service = SexAnalyticsService(sex_analytics_repo)

        return AnalyticsService(
            student_count_service=student_count_service,
            age_analytics_service=age_analytics_service,
            sex_analytics_service=sex_analytics_service
        )