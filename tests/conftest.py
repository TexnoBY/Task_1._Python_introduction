import asyncio
import pytest
import psycopg
from typing import AsyncGenerator
from pathlib import Path

from app.config import Settings
from app.database.connection_factory import DatabaseConnectionFactory
from app.database.connection import DatabaseConnection
from app.database.transaction_factory import DatabaseTransactionFactory
from app.interfaces.database_connection import IDatabaseConnection


class TestConnectionManager:
    def __init__(self, factory: DatabaseConnectionFactory):
        self._factory = factory
        self._connection: IDatabaseConnection | None = None

    async def __aenter__(self) -> IDatabaseConnection:
        self._connection = await self._factory.create_connection()
        return self._connection

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._connection:
            await self._connection.close()


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_db_settings():
    """Test database settings"""
    return Settings(
        POSTGRES_DB="test_myapp",
        POSTGRES_USER="test_user",
        POSTGRES_PASSWORD="test_password",
        POSTGRES_HOST="localhost",
        POSTGRES_PORT=5433
    )


@pytest.fixture
async def connection_factory():
    transaction_factory = DatabaseTransactionFactory()
    return DatabaseConnectionFactory(transaction_factory)


@pytest.fixture
async def test_connection(connection_factory) -> TestConnectionManager:
    """Provides a context manager for database connections."""
    return TestConnectionManager(connection_factory)


@pytest.fixture
async def test_transaction(test_connection):
    """Provides a transaction context manager."""
    async with await test_connection as conn:
        async with await conn.begin_transaction() as tx:
            yield tx


@pytest.fixture
async def setup_test_schema(test_connection):
    schema_path = Path(__file__).parent.parent / "schema.sql"
    if schema_path.exists():
        schema_sql = schema_path.read_text()
        schema_sql = schema_sql.replace("myapp", "public")

        async with await test_connection as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(schema_sql)
    
    yield test_connection

    async with await test_connection as conn:
        async with conn.cursor() as cursor:
            await cursor.execute("""
                DROP SCHEMA public CASCADE;
                CREATE SCHEMA public;
                GRANT ALL ON SCHEMA public TO test_user;
                GRANT ALL ON SCHEMA public TO PUBLIC;
            """)


@pytest.fixture
async def sample_rooms_data():
    return [
        {"id": 1, "name": "Room 101"},
        {"id": 2, "name": "Room 102"},
        {"id": 3, "name": "Room 103"}
    ]


@pytest.fixture
async def sample_students_data():
    return [
        {"id": 1, "name": "John Doe", "birthday": "2000-01-15", "room": 1, "sex": "M"},
        {"id": 2, "name": "Jane Smith", "birthday": "2001-02-20", "room": 1, "sex": "F"},
        {"id": 3, "name": "Bob Johnson", "birthday": "1999-12-10", "room": 2, "sex": "M"}
    ]