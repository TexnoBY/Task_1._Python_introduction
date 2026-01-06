from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar

T = TypeVar('T')


class IRepository(ABC, Generic[T]):
    @abstractmethod
    async def insert(self, model: T) -> None:
        pass

    @abstractmethod
    async def bulk_insert(self, models: List[T]) -> None:
        pass
