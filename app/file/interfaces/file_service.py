from abc import ABC, abstractmethod
from typing import List, Dict, Any, TypeVar, Type

from pydantic import BaseModel

T = TypeVar('T', bound=BaseModel)

class IFileService(ABC):
    @abstractmethod
    async def read_file(self, filepath: str, model: Type[T]) -> List[T]:
        pass

    @abstractmethod
    async def write(self, filepath: str, data: List[Dict[str, Any]], **kwargs) -> None:
        pass