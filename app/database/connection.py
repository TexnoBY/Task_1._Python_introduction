import psycopg
from psycopg import AsyncCursor

from app.interfaces.database_connection import IDatabaseConnection
from app.interfaces.transaction import ITransaction
from app.interfaces.transaction_factory import ITransactionFactory


class DatabaseConnection(IDatabaseConnection):
    def __init__(self, raw_connection: psycopg.AsyncConnection, transaction_factory: ITransactionFactory):
        self.connection = raw_connection
        self._transaction_factory = transaction_factory

    async def cursor(self) -> AsyncCursor:
        return self.connection.cursor()

    async def close(self) -> None:
        if self.connection:
            await self.connection.close()

    async def begin_transaction(self) -> ITransaction:
        return self._transaction_factory.create_transaction(self.connection)

    async def __aenter__(self) -> IDatabaseConnection:
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.close()
