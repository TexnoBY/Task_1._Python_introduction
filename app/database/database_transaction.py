import psycopg

from app.interfaces.transaction import ITransaction


class DatabaseTransaction(ITransaction):
    def __init__(self, raw_connection: psycopg.AsyncConnection):
        self._transaction = raw_connection.transaction()
        self._active = False

    async def __aenter__(self):
        await self._transaction.__aenter__()
        self._active = True
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._active:
            await self._transaction.__aexit__(exc_type, exc_val, exc_tb)
            self._active = False

    async def commit(self) -> None:
        if self._active:
            await self._transaction.__aexit__(None, None, None)
            self._active = False

    async def rollback(self) -> None:
        if self._active:
            await self._transaction.__aexit__(Exception, None, None)
            self._active = False