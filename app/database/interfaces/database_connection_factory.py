from abc import abstractmethod, ABC

from app.database.interfaces.database_connection import IDatabaseConnection


class IDatabaseConnectionFactory(ABC):
    @abstractmethod
    async def create_connection(self) -> IDatabaseConnection: pass

    @abstractmethod
    async def create_readonly_connection(self) -> IDatabaseConnection: pass

