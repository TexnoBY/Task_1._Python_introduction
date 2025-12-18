from app.database.connection_factory import DatabaseConnectionFactory
from app.database.transaction_factory import DatabaseTransactionFactory


async def test_connection_factory_creates_connection(test_connection):
    async with test_connection as conn:
        assert conn is not None

        cursor = await conn.cursor()
        result = await cursor.execute("SELECT 1")
        row = await result.fetchone()
        assert row[0] == 1
        await cursor.close()


async def test_connection_factory_creates_readonly_connection():
    transaction_factory = DatabaseTransactionFactory()
    factory = DatabaseConnectionFactory(transaction_factory)

    conn = await factory.create_readonly_connection()
    try:
        cursor = await conn.cursor()
        result = await cursor.execute("SELECT 1")
        row = await result.fetchone()
        assert row[0] == 1
        await cursor.close()
    finally:
        await conn.close()
