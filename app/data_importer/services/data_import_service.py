from typing import List, Any

from app.data_importer.interfaces.data_import_service import IDataImportService
from app.database.interfaces.database_connection_factory import IDatabaseConnectionFactory
from app.factories.repository_factory import RepositoryFactory
from app.file.file_service import FileService
from app.models.room import Room
from app.models.student import Student
from app.data_importer.importers.room_data_importer import RoomDataImporter
from app.data_importer.importers.student_data_importer import StudentDataImporter

import logging

logger = logging.getLogger(__name__)


class DataImportService(IDataImportService):
    def __init__(
        self,
        file_service: FileService,
        connection_factory: IDatabaseConnectionFactory,
        repository_factory: type[RepositoryFactory]
    ):
        self._file_service = file_service
        self._connection_factory = connection_factory
        self._repository_factory = repository_factory

    async def load_initial_data(self, rooms_path: str, students_path: str) -> None:
        try:
            rooms = await self._file_service.read_file(rooms_path, Room)
            students = await self._file_service.read_file(students_path, Student)

            async with await self._connection_factory.create_connection() as conn:
                async with await conn.begin_transaction() as tx:
                    room_importer = RoomDataImporter(self._repository_factory)
                    await room_importer.import_data(conn, rooms)
                    
                    student_importer = StudentDataImporter(self._repository_factory)
                    await student_importer.import_data(conn, students)
            
        except Exception as e:
            logger.error(f"Ошибка при загрузке начальных данных: {e}")
            raise

    async def import_rooms(self, rooms_data: List[Any]) -> None:
        try:
            room_importer = RoomDataImporter(self._repository_factory)
            async with await self._connection_factory.create_connection() as conn:
                async with await conn.begin_transaction() as tx:
                    await room_importer.import_data(conn, rooms_data)
            
        except Exception as e:
            logger.error(f"Ошибка при импорте комнат: {e}")
            raise

    async def import_students(self, students_data: List[Any]) -> None:
        try:
            student_importer = StudentDataImporter(self._repository_factory)
            async with await self._connection_factory.create_connection() as conn:
                async with await conn.begin_transaction() as tx:
                    await student_importer.import_data(conn, students_data)
            
        except Exception as e:
            logger.error(f"Ошибка при импорте студентов: {e}")
            raise