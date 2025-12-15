import psycopg

from app.config import settings
from app.database.connection import DatabaseConnection
from app.interfaces.database_connection import IDatabaseConnection
from app.interfaces.database_connection_factory import IDatabaseConnectionFactory


class DatabaseConnectionFactory(IDatabaseConnectionFactory):
    def __init__(self):
        self._connection_string = self._build_connection_string()

    def _build_connection_string(self) -> str:
        return (
            f"dbname={settings.POSTGRES_DB} "
            f"user={settings.POSTGRES_USER} "
            f"password={settings.POSTGRES_PASSWORD} "
            f"host={settings.POSTGRES_HOST} "
            f"port={settings.POSTGRES_PORT}"
        )
    async def create_connection(self) -> IDatabaseConnection:
        raw_conn = await psycopg.AsyncConnection.connect(self._connection_string)
        return DatabaseConnection(raw_conn)

    async def create_readonly_connection(self) -> IDatabaseConnection:
        raw_conn = await psycopg.AsyncConnection.connect(self._connection_string, readonly=True)
        return DatabaseConnection(raw_conn)

