from abc import ABC, abstractmethod

import psycopg

from app.database.interfaces.transaction import ITransaction


class ITransactionFactory(ABC):
    @abstractmethod
    def create_transaction(self, connection: psycopg.AsyncConnection) -> ITransaction:
        pass
