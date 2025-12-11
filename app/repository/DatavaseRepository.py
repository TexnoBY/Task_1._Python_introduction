from pydantic import BaseModel
from typing import Type, TypeVar, Generic
import psycopg


T = TypeVar('T', bound=BaseModel)


class DatabaseRepository(Generic[T]):
    def __init__(self, connection: psycopg.AsyncConnection, table_name: str):
        self.conn = connection
        self.table_name = table_name

    async def insert(self, model: T) -> None:
        # TODO: Future improvement - add return status and error handling
        sql = self._generate_insert_sql(model)
        values = list(model.model_dump().values())
        async with self.conn.cursor() as cursor:
            await cursor.execute(sql, values)

    async def bulk_insert(self, models_list: list[T]) -> None:
        # TODO: Future improvement - add return status and error handling
        sample: T
        try:
            sample = models_list[0]
        except IndexError as ex:
            print('List for bulk insert is empty')
            return

        sql = self._generate_insert_sql(sample)
        values = [list(model.model_dump().values()) for model in models_list]
        async with self.conn.cursor() as cursor:
            await cursor.executemany(sql, values)

    def _generate_insert_sql(self, model: T) -> str:
        columns = ', '.join(model.model_fields.keys())
        placeholders = ', '.join(['%s'] * len(model.model_fields))

        sql = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders}) ON CONFLICT (id) DO NOTHING"

        return sql
