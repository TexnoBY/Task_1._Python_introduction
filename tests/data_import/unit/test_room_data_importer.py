import pytest
from unittest.mock import AsyncMock, MagicMock

from app.data_importer.importers.room_data_importer import RoomDataImporter
from app.models.room import Room
from app.factories.repository_factory import RepositoryFactory


class TestRoomDataImporter:

    @pytest.fixture
    def room_importer(self, mock_repository_factory):
        return RoomDataImporter(mock_repository_factory)

    async def test_import_data_success(self, room_importer, mock_repository_factory, mock_connection, sample_rooms, mock_room_repository):
        mock_factory_instance = MagicMock()
        mock_repository_factory.return_value = mock_factory_instance
        mock_factory_instance.create_repository.return_value = mock_room_repository

        await room_importer.import_data(mock_connection, sample_rooms)

        mock_repository_factory.assert_called_once_with(mock_connection)
        mock_factory_instance.create_repository.assert_called_once_with(Room)
        mock_room_repository.bulk_insert.assert_called_once_with(sample_rooms)

    async def test_import_data_with_empty_list(self, room_importer, mock_repository_factory, mock_connection, empty_rooms_list, mock_room_repository):
        mock_factory_instance = MagicMock()
        mock_repository_factory.return_value = mock_factory_instance
        mock_factory_instance.create_repository.return_value = mock_room_repository

        await room_importer.import_data(mock_connection, empty_rooms_list)

        mock_repository_factory.assert_called_once_with(mock_connection)
        mock_factory_instance.create_repository.assert_called_once_with(Room)
        mock_room_repository.bulk_insert.assert_called_once_with(empty_rooms_list)

    async def test_import_data_repository_factory_error(self, room_importer, mock_repository_factory, mock_connection, sample_rooms):
        mock_repository_factory.side_effect = Exception("Factory error")

        with pytest.raises(Exception, match="Factory error"):
            await room_importer.import_data(mock_connection, sample_rooms)

    async def test_import_data_bulk_insert_error(self, room_importer, mock_repository_factory, mock_connection, sample_rooms, mock_room_repository):
        mock_factory_instance = MagicMock()
        mock_repository_factory.return_value = mock_factory_instance
        mock_factory_instance.create_repository.return_value = mock_room_repository
        mock_room_repository.bulk_insert.side_effect = Exception("Database error")

        with pytest.raises(Exception, match="Database error"):
            await room_importer.import_data(mock_connection, sample_rooms)

    def test_initialization(self, mock_repository_factory):
        importer = RoomDataImporter(mock_repository_factory)
        assert importer._repository_factory == mock_repository_factory

    async def test_import_data_single_room(self, room_importer, mock_repository_factory, mock_connection, mock_room_repository):
        single_room = [Room(id=1, name="Single Room")]
        
        mock_factory_instance = MagicMock()
        mock_repository_factory.return_value = mock_factory_instance
        mock_factory_instance.create_repository.return_value = mock_room_repository

        await room_importer.import_data(mock_connection, single_room)

        mock_room_repository.bulk_insert.assert_called_once_with(single_room)