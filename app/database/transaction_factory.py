import psycopg
from app.interfaces.transaction import ITransaction
from app.interfaces.transaction_factory import ITransactionFactory
from app.database.database_transaction import DatabaseTransaction

class DatabaseTransactionFactory(ITransactionFactory):
    def create_transaction(self, connection: psycopg.AsyncConnection) -> ITransaction:
        return DatabaseTransaction(connection)
