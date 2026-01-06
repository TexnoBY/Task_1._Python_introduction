from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from app.database.interfaces.database_connection import IDatabaseConnection

class IQueryProvider(ABC):
    
    @abstractmethod
    async def execute_query(self, query_name: str, connection: IDatabaseConnection, params: Optional[Dict[str, Any]] = None) -> List[Any]:
        pass
    
    @abstractmethod
    async def execute_scalar(self, query_name: str, connection: IDatabaseConnection, params: Optional[Dict[str, Any]] = None) -> Any:
        pass
    
    @abstractmethod
    async def execute_scalar(self, query_name: str, connection: Any, params: Optional[Dict[str, Any]] = None) -> Any:
        pass
    
    @abstractmethod
    def get_query_text(self, query_name: str) -> str:
        pass