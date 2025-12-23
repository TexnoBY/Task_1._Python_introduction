import psycopg

from app.database.interfaces.transaction import ITransaction


class DatabaseTransaction(ITransaction):
    def __init__(self, connection: psycopg.AsyncConnection):
        self._connection = connection
        self._transaction_context = None

    async def __aenter__(self):
        self._transaction_context = self._connection.transaction()
        await self._transaction_context.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._transaction_context:
            await self._transaction_context.__aexit__(exc_type, exc_val, exc_tb)