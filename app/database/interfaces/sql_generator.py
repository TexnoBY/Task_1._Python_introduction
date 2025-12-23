from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)

class ISQLGenerator(ABC):
    @abstractmethod
    def generate_insert_sql(self, model: T, table_name: str) -> str: pass
