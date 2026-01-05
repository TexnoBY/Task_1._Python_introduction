from typing import TypeVar

from pydantic import BaseModel

from app.database.interfaces.database_connection import IDatabaseConnection
from app.interfaces.repository import IRepository
from app.repository.database_repository import DatabaseRepository
from app.database.pydantic_sql_generator import PydanticSQLGenerator
from config.database_config import DatabaseConfig

T = TypeVar('T', bound=BaseModel)

class RepositoryFactory:
    def __init__(self, connection: IDatabaseConnection):
        self.connection = connection

    def create_repository(self, model_class: type[T]) -> IRepository[T]:
        table_name = DatabaseConfig.get_table_name(model_class)
        sql_generator = PydanticSQLGenerator[T]()
        return DatabaseRepository(self.connection, table_name, sql_generator)

