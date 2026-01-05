import pytest
import asyncio
from datetime import datetime

from app.data_importer.importers.room_data_importer import RoomDataImporter
from app.factories.repository_factory import RepositoryFactory
from app.models.room import Room


@pytest.mark.integration
class TestRoomDataImporterIntegration:

    async def test_import_real_data_to_database(self, test_connection, setup_test_schema):
        rooms = [
            Room(id=1, name="Room 101"),
            Room(id=2, name="Room 102"),
            Room(id=3, name="Room 103")
        ]

        importer = RoomDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, rooms)

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                count = await cursor.fetchone()
                assert count[0] == 3

                await cursor.execute("SELECT id, name FROM rooms ORDER BY id")
                results = await cursor.fetchall()
                
                assert len(results) == 3
                assert results[0] == (1, "Room 101")
                assert results[1] == (2, "Room 102")
                assert results[2] == (3, "Room 103")

    async def test_import_empty_list_to_database(self, test_connection, setup_test_schema):
        importer = RoomDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, [])

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                count = await cursor.fetchone()
                assert count[0] == 0

    async def test_import_single_room_to_database(self, test_connection, setup_test_schema):
        single_room = [Room(id=1, name="Single Room")]
        importer = RoomDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, single_room)

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                count = await cursor.fetchone()
                assert count[0] == 1

                await cursor.execute("SELECT id, name FROM rooms")
                result = await cursor.fetchone()
                assert result == (1, "Single Room")

    async def test_import_various_room_types_to_database(self, test_connection, setup_test_schema):
        various_rooms = [
            Room(id=1, name="Conference Room A"),
            Room(id=2, name="Lecture Hall B"),
            Room(id=3, name="Lab Room C"),
            Room(id=4, name="Office 101"),
            Room(id=5, name="Storage Room")
        ]
        importer = RoomDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, various_rooms)

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                count = await cursor.fetchone()
                assert count[0] == 5

                await cursor.execute("SELECT name FROM rooms ORDER BY id")
                results = await cursor.fetchall()
                expected_names = [
                    "Conference Room A", "Lecture Hall B", "Lab Room C", 
                    "Office 101", "Storage Room"
                ]
                assert [result[0] for result in results] == expected_names

    async def test_import_large_dataset(self, test_connection, setup_test_schema):
        large_rooms = [
            Room(id=i, name=f"Room {i:03d}")
            for i in range(1, 51)
        ]
        importer = RoomDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, large_rooms)

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                count = await cursor.fetchone()
                assert count[0] == 50

                await cursor.execute("SELECT name FROM rooms WHERE id = 1")
                result = await cursor.fetchone()
                assert result[0] == "Room 001"

                await cursor.execute("SELECT name FROM rooms WHERE id = 50")
                result = await cursor.fetchone()
                assert result[0] == "Room 050"

    async def test_unique_constraint_violation(self, test_connection, setup_test_schema):
        existing_room = [Room(id=1, name="Existing Room")]
        duplicate_room = [Room(id=2, name="Existing Room")]
        
        importer = RoomDataImporter(RepositoryFactory)
        
        async with await test_connection as conn:
            await importer.import_data(conn, existing_room)
            
            with pytest.raises(Exception):  # Should raise unique constraint violation
                await importer.import_data(conn, duplicate_room)

    async def test_transaction_rollback_on_error(self, test_connection, setup_test_schema):
        valid_rooms = [
            Room(id=1, name="Valid Room"),
            Room(id=2, name="Another Valid Room")
        ]
        
        invalid_rooms = [
            Room(id=3, name="Valid Room"),  # Duplicate name
        ]
        
        importer = RoomDataImporter(RepositoryFactory)
        
        async with await test_connection as conn:
            await importer.import_data(conn, valid_rooms)

            await conn.begin_transaction()
            try:
                await importer.import_data(conn, invalid_rooms)
                await conn.commit()
            except Exception:
                await conn.rollback()
                
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                count = await cursor.fetchone()
                assert count[0] == 2

                await cursor.execute("SELECT name FROM rooms ORDER BY id")
                results = await cursor.fetchall()
                expected = ["Valid Room", "Another Valid Room"]
                assert [result[0] for result in results] == expected