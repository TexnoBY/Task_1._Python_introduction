from abc import abstractmethod, ABC
from typing import Any, Dict, List


class IFileReader(ABC):
    @abstractmethod
    async def read_file(self, filepath: str) -> List[Dict[str, Any]]: pass
