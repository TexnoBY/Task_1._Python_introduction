from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.analytics.query_providers.file_based_query_provider import FileBasedQueryProvider


class QueryProviderFactory:
    
    @staticmethod
    def create_file_based(sql_directory: str) -> FileBasedQueryProvider:
        return FileBasedQueryProvider(sql_directory)
    
    @staticmethod
    def create(sql_directory: str) -> IQueryProvider:
        """Create the default file-based query provider"""
        return QueryProviderFactory.create_file_based(sql_directory)