from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.interfaces.database_connection import IDatabaseConnection


class ITransaction(ABC):
    @abstractmethod
    async def __aenter__(self) -> "ITransaction":
        pass

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None: 
        pass
