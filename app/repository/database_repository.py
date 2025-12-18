from pydantic import BaseModel
from typing import Type, TypeVar, Generic, Optional
import psycopg

from app.interfaces.database_connection import IDatabaseConnection
from app.interfaces.repository import IRepository
from app.interfaces.sql_generator import ISQLGenerator

T = TypeVar('T', bound=BaseModel)


class DatabaseRepository(IRepository[T]):
    def __init__(self, connection: IDatabaseConnection, table_name: str, sql_generator: ISQLGenerator[T]):
        self.conn = connection
        self.table_name = table_name
        self.sql_generator = sql_generator

    async def insert(self, model: T) -> None:
        # TODO: Future improvement - add return status and error handling
        sql = self.sql_generator.generate_insert_sql(model, self.table_name)
        values = list(model.model_dump().values())
        async with self.conn.cursor() as cursor:
            await cursor.execute(sql, values)

    async def bulk_insert(self, models: list[T]) -> None:
        # TODO: Future improvement - add return status and error handling
        sample: T
        try:
            sample = models[0]
        except IndexError as ex:
            print('List for bulk insert is empty')
            return

        sql = self.sql_generator.generate_insert_sql(sample, self.table_name)
        values = [list(model.model_dump().values()) for model in models]
        async with self.conn.cursor() as cursor:
            await cursor.executemany(sql, values)

    async def get_by_id(self, id: int) -> Optional[T]:
        pass
