import psycopg

from app.database.database_transaction import DatabaseTransaction
from app.database.interfaces.transaction import ITransaction
from app.database.interfaces.transaction_factory import ITransactionFactory


class DatabaseTransactionFactory(ITransactionFactory):
    def create_transaction(self, connection: psycopg.AsyncConnection) -> ITransaction:
        return DatabaseTransaction(connection)
