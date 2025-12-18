import psycopg
from abc import ABC, abstractmethod
from app.interfaces.transaction import ITransaction

class ITransactionFactory(ABC):
    @abstractmethod
    def create_transaction(self, connection: psycopg.AsyncConnection) -> ITransaction:
        pass
