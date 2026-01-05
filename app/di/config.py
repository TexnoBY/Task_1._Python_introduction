from app.di.container import DIContainer
from app.file.file_service import FileService
from app.file.factories.reader_factory import ReaderFactory
from app.file.factories.writer_factory import WriterFactory
import psycopg

from app.database.connection import DatabaseConnection
from app.database.transaction_factory import DatabaseTransactionFactory
from app.database.connection_factory import DatabaseConnectionFactory

from app.repository.repository_factory import RepositoryFactory
from app.data_importer.interfaces.data_import_service import IDataImportService

container = DIContainer()

# File services
container.register_singleton("ReaderFactory", lambda: ReaderFactory())
container.register_singleton("WriterFactory", lambda: WriterFactory())
container.register_singleton("FileService", lambda: FileService(
    container.resolve("ReaderFactory"),
    container.resolve("WriterFactory")
))

# Database services
try:
    import asyncio
    
    def get_connection_string():
        from app.config import settings
        return (
            f"dbname={settings.POSTGRES_DB} "
            f"user={settings.POSTGRES_USER} "
            f"password={settings.POSTGRES_PASSWORD} "
            f"host={settings.POSTGRES_HOST} "
            f"port={settings.POSTGRES_PORT}"
        )
    
    async def test_connection():
        return await psycopg.AsyncConnection.connect(get_connection_string())
    
    raw_connection = asyncio.run(test_connection())
    
    container.register_singleton("TransactionFactory", lambda: DatabaseTransactionFactory())
    container.register_singleton(
        "DatabaseConnection", 
        lambda: DatabaseConnection(raw_connection, container.resolve("TransactionFactory"))
    )
    
    container.register_singleton(
        "ConnectionFactory",
        lambda: DatabaseConnectionFactory(container.resolve("TransactionFactory"))
    )
    
except Exception as e:
    print(f"Warning: Could not establish DB connection on startup: {e}")
    container.register_singleton("TransactionFactory", lambda: None)
    container.register_singleton("DatabaseConnection", lambda: None)
    container.register_singleton("ConnectionFactory", lambda: None)

# Repository and Import services
container.register_singleton("RepositoryFactory", lambda: RepositoryFactory)

# Import DataImportService dynamically to avoid import issues
def create_data_import_service():
    from app.data_importer.services.data_import_service import DataImportService
    return DataImportService(
        file_service=container.resolve("FileService"),
        connection_factory=container.resolve("ConnectionFactory"),
        repository_factory=container.resolve("RepositoryFactory")
    )

container.register_singleton(IDataImportService, create_data_import_service)