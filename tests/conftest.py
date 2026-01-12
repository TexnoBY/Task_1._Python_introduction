from pathlib import Path

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from app.config import Settings
from app.database.connection_factory import DatabaseConnectionFactory
from app.database.interfaces.database_connection import IDatabaseConnection
from app.database.transaction_factory import DatabaseTransactionFactory
from app.models.room import Room
from app.models.student import Student
from app.file.file_service import FileService
from app.factories.repository_factory import RepositoryFactory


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


@pytest.fixture
async def test_db_settings():
    return Settings(
        POSTGRES_DB="test_myapp",
        POSTGRES_USER="test_user",
        POSTGRES_PASSWORD="test_password",
        POSTGRES_HOST="test-db",
        POSTGRES_PORT=5432
    )


@pytest.fixture
async def connection_factory():
    transaction_factory = DatabaseTransactionFactory()
    return DatabaseConnectionFactory(transaction_factory)


@pytest.fixture
async def test_connection_factory(test_db_settings):
    from app.config import settings
    original_settings = {}

    for attr in ['POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD', 'POSTGRES_HOST', 'POSTGRES_PORT']:
        original_settings[attr] = getattr(settings, attr, None)
        setattr(settings, attr, getattr(test_db_settings, attr))
    
    transaction_factory = DatabaseTransactionFactory()
    factory = DatabaseConnectionFactory(transaction_factory)
    
    try:
        yield factory
    finally:
        for attr, value in original_settings.items():
            setattr(settings, attr, value)


@pytest.fixture
async def test_connection(connection_factory):
    conn = await connection_factory.create_connection()
    try:
        yield conn
    finally:
        await conn.close()


@pytest.fixture
async def test_transaction(test_connection):
    async with await test_connection as conn:
        async with conn.begin_transaction() as tx:
            yield tx


@pytest.fixture
async def setup_test_schema(test_connection_factory):
    schema_path = Path(__file__).parent.parent / "schema.sql"
    
    async with await test_connection_factory.create_connection() as conn:
        cursor = await conn.cursor()
        await cursor.execute("DROP SCHEMA IF EXISTS myapp CASCADE;")
        await cursor.execute("CREATE SCHEMA myapp;")
        await cursor.execute("GRANT ALL ON SCHEMA myapp TO test_user;")
        await cursor.execute("GRANT ALL ON SCHEMA myapp TO PUBLIC;")
        await cursor.close()

        if schema_path.exists():
            schema_sql = schema_path.read_text()
            
            cursor = await conn.cursor()
            await cursor.execute(schema_sql)
            await cursor.execute("SET search_path TO myapp, public;")
            await cursor.close()
        
        yield conn
        
        cursor = await conn.cursor()
        await cursor.execute("DROP SCHEMA IF EXISTS myapp CASCADE;")
        await cursor.close()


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


@pytest.fixture
def mock_connection():
    connection = AsyncMock()
    connection.__aenter__.return_value = connection
    connection.__aexit__.return_value = None
    
    transaction = AsyncMock()
    transaction.__aenter__.return_value = transaction
    transaction.__aexit__.return_value = None
    connection.begin_transaction.return_value = transaction
    
    return connection


@pytest.fixture
def mock_repository_factory():
    return MagicMock(spec=RepositoryFactory)


@pytest.fixture
def mock_file_service():
    return MagicMock(spec=FileService)


@pytest.fixture
def mock_connection_factory():
    factory = MagicMock()
    
    connection = AsyncMock()
    connection.__aenter__.return_value = connection
    connection.__aexit__.return_value = None
    
    transaction = AsyncMock()
    transaction.__aenter__.return_value = transaction
    transaction.__aexit__.return_value = None
    connection.begin_transaction = AsyncMock(return_value=transaction)
    
    factory.create_connection = AsyncMock(return_value=connection)
    return factory


@pytest.fixture
def sample_rooms():
    return [
        Room(id=1, name="Room 101"),
        Room(id=2, name="Room 102"),
        Room(id=3, name="Room 103")
    ]


@pytest.fixture
def sample_students():
    return [
        Student(id=1, name="John Doe", birthday=datetime(1990, 1, 15), room=101, sex="M"),
        Student(id=2, name="Jane Smith", birthday=datetime(1992, 3, 20), room=102, sex="F"),
        Student(id=3, name="Bob Johnson", birthday=datetime(1991, 7, 10), room=101, sex="M")
    ]


@pytest.fixture
def single_room():
    return Room(id=1, name="Single Room")


@pytest.fixture
def single_student():
    return [Student(id=1, name="Single Student", birthday=datetime(1990, 1, 1), room=101, sex="M"),]


@pytest.fixture
def empty_rooms_list():
    return []


@pytest.fixture
def empty_students_list():
    return []


@pytest.fixture
def query_provider():
    from app.analytics.query_providers.file_based_query_provider import FileBasedQueryProvider
    return FileBasedQueryProvider("sql")


@pytest.fixture
async def repository_with_connection(test_connection_factory, query_provider):
    """Create repository with fresh connection"""
    from app.analytics.repositories.age_analytics_repository import AgeAnalyticsRepository
    conn = await test_connection_factory.create_connection()
    try:
        yield AgeAnalyticsRepository(conn, query_provider)
    finally:
        await conn.close()


@pytest.fixture
def mock_room_repository():
    repository = AsyncMock()
    repository.bulk_insert = AsyncMock()
    return repository


@pytest.fixture
def mock_student_repository():
    repository = AsyncMock()
    repository.bulk_insert = AsyncMock()
    return repository