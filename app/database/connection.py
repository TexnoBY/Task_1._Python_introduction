import psycopg
from psycopg import AsyncCursor

from app.interfaces.database_connection import IDatabaseConnection
from app.interfaces.transaction import ITransaction


class DatabaseConnection(IDatabaseConnection):
    def __init__(self, raw_connection: psycopg.AsyncConnection):
        self._connection = raw_connection

    async def cursor(self) -> AsyncCursor:
        return self._connection.cursor()

    async def close(self) -> None:
        if self._connection:
            await self._connection.close()

    async def begin_transaction(self) -> ITransaction:
        from app.database.database_transaction import DatabaseTransaction
        return DatabaseTransaction(self._connection)

    async def __aenter__(self) -> IDatabaseConnection:
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.close()
