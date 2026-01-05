import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.data_importer.services.data_import_service import DataImportService
from app.models.room import Room
from app.models.student import Student
from app.file.file_service import FileService
from app.factories.repository_factory import RepositoryFactory


class TestDataImportService:

    @pytest.fixture
    def mock_file_service(self):
        return MagicMock(spec=FileService)

    @pytest.fixture
    def data_import_service(self, mock_file_service, mock_connection_factory, mock_repository_factory):
        return DataImportService(
            file_service=mock_file_service,
            connection_factory=mock_connection_factory,
            repository_factory=mock_repository_factory
        )

    async def test_load_initial_data_success(
        self, 
        data_import_service, 
        mock_file_service, 
        mock_connection_factory,
        mock_repository_factory,
        sample_rooms,
        sample_students
    ):
        mock_file_service.read_file.side_effect = lambda path, model: {
            'rooms.json': sample_rooms,
            'students.json': sample_students
        }[path]

        with patch('app.data_importer.services.data_import_service.RoomDataImporter') as mock_room_importer, \
             patch('app.data_importer.services.data_import_service.StudentDataImporter') as mock_student_importer:
            
            mock_room_importer.return_value.import_data = AsyncMock()
            mock_student_importer.return_value.import_data = AsyncMock()

            await data_import_service.load_initial_data('rooms.json', 'students.json')

            mock_file_service.read_file.assert_any_call('rooms.json', Room)
            mock_file_service.read_file.assert_any_call('students.json', Student)
            assert mock_file_service.read_file.call_count == 2

            mock_connection_factory.create_connection.assert_called_once()

            mock_room_importer.assert_called_once_with(mock_repository_factory)
            mock_student_importer.assert_called_once_with(mock_repository_factory)

            mock_room_importer.return_value.import_data.assert_called_once()
            mock_student_importer.return_value.import_data.assert_called_once()

    async def test_load_initial_data_file_service_error(self, data_import_service, mock_file_service):
        mock_file_service.read_file.side_effect = Exception("File read error")

        with pytest.raises(Exception, match="File read error"):
            await data_import_service.load_initial_data('rooms.json', 'students.json')

    async def test_load_initial_data_connection_error(self, data_import_service, mock_connection_factory):
        mock_connection_factory.create_connection.side_effect = Exception("Connection error")

        with pytest.raises(Exception, match="Connection error"):
            await data_import_service.load_initial_data('rooms.json', 'students.json')

    async def test_load_initial_data_importer_error(
        self, 
        data_import_service, 
        mock_file_service, 
        mock_connection_factory,
        mock_repository_factory
    ):
        mock_file_service.read_file.side_effect = lambda path, model: {
            'rooms.json': [Room(id=1, name="Test")],
            'students.json': [Student(id=1, name="Test", birthday=datetime.now(), room=1, sex="M")]
        }[path]

        with patch('app.data_importer.services.data_import_service.RoomDataImporter') as mock_room_importer:
            mock_room_importer.return_value.import_data.side_effect = Exception("Import error")

            with pytest.raises(Exception, match="Import error"):
                await data_import_service.load_initial_data('rooms.json', 'students.json')

    async def test_import_rooms_success(
        self, 
        data_import_service, 
        mock_connection_factory,
        mock_repository_factory,
        sample_rooms
    ):
        with patch('app.data_importer.services.data_import_service.RoomDataImporter') as mock_room_importer:
            mock_room_importer.return_value.import_data = AsyncMock()

            await data_import_service.import_rooms(sample_rooms)

            mock_connection_factory.create_connection.assert_called_once()
            connection = mock_connection_factory.create_connection.return_value
            connection.begin_transaction.assert_called_once()

            mock_room_importer.assert_called_once_with(mock_repository_factory)
            mock_room_importer.return_value.import_data.assert_called_once_with(
                connection, sample_rooms
            )

    async def test_import_students_success(
        self, 
        data_import_service, 
        mock_connection_factory,
        mock_repository_factory,
        sample_students
    ):
        with patch('app.data_importer.services.data_import_service.StudentDataImporter') as mock_student_importer:
            mock_student_importer.return_value.import_data = AsyncMock()

            await data_import_service.import_students(sample_students)

            mock_connection_factory.create_connection.assert_called_once()
            connection = mock_connection_factory.create_connection.return_value
            connection.begin_transaction.assert_called_once()

            mock_student_importer.assert_called_once_with(mock_repository_factory)
            mock_student_importer.return_value.import_data.assert_called_once_with(
                connection, sample_students
            )

    async def test_import_rooms_empty_list(
        self, 
        data_import_service, 
        mock_connection_factory,
        mock_repository_factory
    ):
        with patch('app.data_importer.services.data_import_service.RoomDataImporter') as mock_room_importer:
            mock_room_importer.return_value.import_data = AsyncMock()

            await data_import_service.import_rooms([])

            mock_room_importer.assert_called_once_with(mock_repository_factory)
            mock_room_importer.return_value.import_data.assert_called_once()

    async def test_import_students_empty_list(
        self, 
        data_import_service, 
        mock_connection_factory,
        mock_repository_factory
    ):
        with patch('app.data_importer.services.data_import_service.StudentDataImporter') as mock_student_importer:
            mock_student_importer.return_value.import_data = AsyncMock()

            await data_import_service.import_students([])

            mock_student_importer.assert_called_once_with(mock_repository_factory)
            mock_student_importer.return_value.import_data.assert_called_once()

    def test_initialization(self, mock_file_service, mock_connection_factory, mock_repository_factory):
        service = DataImportService(
            file_service=mock_file_service,
            connection_factory=mock_connection_factory,
            repository_factory=mock_repository_factory
        )

        assert service._file_service == mock_file_service
        assert service._connection_factory == mock_connection_factory
        assert service._repository_factory == mock_repository_factory

    async def test_import_rooms_connection_error(
        self, 
        data_import_service, 
        mock_connection_factory,
        sample_rooms
    ):
        mock_connection_factory.create_connection.side_effect = Exception("Connection failed")

        with pytest.raises(Exception, match="Connection failed"):
            await data_import_service.import_rooms(sample_rooms)

    async def test_import_students_connection_error(
        self, 
        data_import_service, 
        mock_connection_factory,
        sample_students
    ):
        mock_connection_factory.create_connection.side_effect = Exception("Connection failed")

        with pytest.raises(Exception, match="Connection failed"):
            await data_import_service.import_students(sample_students)