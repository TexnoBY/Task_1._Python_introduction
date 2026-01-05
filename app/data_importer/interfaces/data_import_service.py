from abc import ABC, abstractmethod
from typing import List, Any


class IDataImportService(ABC):
    @abstractmethod
    async def load_initial_data(self, rooms_path: str, students_path: str) -> None:
        """Загружает начальные данные из файлов"""
        pass
    
    @abstractmethod
    async def import_rooms(self, rooms_data: List[Any]) -> None:
        """Импортирует данные о комнатах"""
        pass
    
    @abstractmethod
    async def import_students(self, students_data: List[Any]) -> None:
        """Импортирует данные о студентах"""
        pass