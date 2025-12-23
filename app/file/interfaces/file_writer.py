from abc import ABC, abstractmethod
from typing import List, Dict, Any


class IFileWriter(ABC):
    @abstractmethod
    async def write(self, filepath: str, data: List[Dict[str, Any]], **kwargs) -> None:
        pass
