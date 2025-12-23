from abc import ABC, abstractmethod

from psycopg import AsyncCursor

from app.database.interfaces.transaction import ITransaction


class IDatabaseConnection(ABC):
    @abstractmethod
    async def cursor(self) -> AsyncCursor: pass

    @abstractmethod
    async def close(self) -> None: pass

    @abstractmethod
    async def begin_transaction(self) -> ITransaction: pass

    @abstractmethod
    async def __aenter__(self) -> "IDatabaseConnection": 
        pass

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None: pass