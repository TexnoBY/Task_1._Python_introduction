import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime

from app.data_importer.services.data_import_service import DataImportService
from app.factories.repository_factory import RepositoryFactory
from app.models.room import Room
from app.models.student import Student
from app.file.file_service import FileService


@pytest.mark.integration
class TestDataImportServiceIntegration:

    @pytest.fixture
    def temp_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Create test rooms file
            rooms_file = temp_path / "rooms.json"
            rooms_data = [
                {"id": 1, "name": "Room 101"},
                {"id": 2, "name": "Room 102"},
                {"id": 3, "name": "Room 103"}
            ]
            rooms_file.write_text(json.dumps(rooms_data))
            
            # Create test students file
            students_file = temp_path / "students.json"
            students_data = [
                {"id": 1, "name": "John Doe", "birthday": "1990-01-15", "room": 1, "sex": "M"},
                {"id": 2, "name": "Jane Smith", "birthday": "1992-03-20", "room": 2, "sex": "F"},
                {"id": 3, "name": "Bob Johnson", "birthday": "1991-07-10", "room": 1, "sex": "M"}
            ]
            students_file.write_text(json.dumps(students_data))
            
            yield {
                "rooms_path": str(rooms_file),
                "students_path": str(students_file)
            }

    @pytest.fixture
    def file_service(self):
        from app.file.factories.reader_factory import ReaderFactory
        from app.file.factories.writer_factory import WriterFactory
        return FileService(ReaderFactory(), WriterFactory())

    @pytest.fixture
    def data_import_service(self, file_service, connection_factory):
        return DataImportService(
            file_service=file_service,
            connection_factory=connection_factory,
            repository_factory=RepositoryFactory
        )

    async def test_load_initial_data_complete_workflow(
        self, 
        data_import_service, 
        temp_files, 
        test_connection, 
        setup_test_schema
    ):
        await data_import_service.load_initial_data(
            temp_files["rooms_path"], 
            temp_files["students_path"]
        )

        async with await test_connection as conn:
            # Check rooms were imported
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                room_count = await cursor.fetchone()
                assert room_count[0] == 3

                await cursor.execute("SELECT id, name FROM rooms ORDER BY id")
                rooms = await cursor.fetchall()
                assert rooms[0] == (1, "Room 101")
                assert rooms[1] == (2, "Room 102")
                assert rooms[2] == (3, "Room 103")

            # Check students were imported
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM students")
                student_count = await cursor.fetchone()
                assert student_count[0] == 3

                await cursor.execute("SELECT id, name, room, sex FROM students ORDER BY id")
                students = await cursor.fetchall()
                assert students[0][1:] == ("John Doe", 1, "M")
                assert students[1][1:] == ("Jane Smith", 2, "F")
                assert students[2][1:] == ("Bob Johnson", 1, "M")

    async def test_import_rooms_with_file_service(
        self, 
        data_import_service, 
        temp_files, 
        test_connection, 
        setup_test_schema
    ):
        room_data = [
            Room(id=1, name="Test Room 1"),
            Room(id=2, name="Test Room 2")
        ]
        
        await data_import_service.import_rooms(room_data)

        async with await test_connection as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                count = await cursor.fetchone()
                assert count[0] == 2

                await cursor.execute("SELECT name FROM rooms ORDER BY id")
                rooms = await cursor.fetchall()
                assert rooms[0][0] == "Test Room 1"
                assert rooms[1][0] == "Test Room 2"

    async def test_import_students_with_file_service(
        self, 
        data_import_service, 
        temp_files, 
        test_connection, 
        setup_test_schema
    ):
        student_data = [
            Student(id=1, name="Test Student", birthday=datetime(1990, 1, 1), room=1, sex="M")
        ]
        
        await data_import_service.import_students(student_data)

        async with await test_connection as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM students")
                count = await cursor.fetchone()
                assert count[0] == 1

                await cursor.execute("SELECT name, sex FROM students")
                result = await cursor.fetchone()
                assert result == ("Test Student", "M")

    async def test_load_initial_data_with_empty_files(
        self, 
        data_import_service, 
        temp_files, 
        test_connection, 
        setup_test_schema
    ):
        # Create empty files
        empty_rooms_path = Path(temp_files["rooms_path"]).parent / "empty_rooms.json"
        empty_students_path = Path(temp_files["students_path"]).parent / "empty_students.json"
        
        empty_rooms_path.write_text("[]")
        empty_students_path.write_text("[]")

        await data_import_service.load_initial_data(
            str(empty_rooms_path), 
            str(empty_students_path)
        )

        async with await test_connection as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                room_count = await cursor.fetchone()
                assert room_count[0] == 0

                await cursor.execute("SELECT COUNT(*) FROM students")
                student_count = await cursor.fetchone()
                assert student_count[0] == 0

    async def test_load_initial_data_file_not_found(self, data_import_service):
        with pytest.raises(FileNotFoundError):
            await data_import_service.load_initial_data(
                "/nonexistent/rooms.json", 
                "/nonexistent/students.json"
            )

    async def test_import_large_dataset(
        self, 
        data_import_service, 
        test_connection, 
        setup_test_schema
    ):
        large_rooms = [Room(id=i, name=f"Room {i}") for i in range(1, 101)]
        large_students = [
            Student(
                id=i, 
                name=f"Student {i}", 
                birthday=datetime(1990 + (i % 20), 1, 1), 
                room=(i % 50) + 1, 
                sex="M" if i % 2 == 0 else "F"
            )
            for i in range(1, 201)
        ]
        
        await data_import_service.import_rooms(large_rooms)
        await data_import_service.import_students(large_students)

        async with await test_connection as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                room_count = await cursor.fetchone()
                assert room_count[0] == 100

                await cursor.execute("SELECT COUNT(*) FROM students")
                student_count = await cursor.fetchone()
                assert student_count[0] == 200

    async def test_transaction_rollback_on_error(
        self, 
        data_import_service, 
        temp_files, 
        test_connection, 
        setup_test_schema
    ):
        # First, successful import
        await data_import_service.load_initial_data(
            temp_files["rooms_path"], 
            temp_files["students_path"]
        )

        # Count after successful import
        async with await test_connection as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                rooms_after_success = await cursor.fetchone()
                
                await cursor.execute("SELECT COUNT(*) FROM students") 
                students_after_success = await cursor.fetchone()

        # Create invalid data file that will cause an error
        invalid_students_path = Path(temp_files["students_path"]).parent / "invalid_students.json"
        invalid_students_data = [
            {"id": 1, "name": "Invalid Student", "birthday": "invalid-date", "room": 999, "sex": "X"}
        ]
        invalid_students_path.write_text(json.dumps(invalid_students_data))

        # Try to import invalid data (should fail and rollback)
        with pytest.raises(Exception):  # Should fail on invalid data
            await data_import_service.load_initial_data(
                temp_files["rooms_path"], 
                str(invalid_students_path)
            )

        # Verify data is unchanged after failed import
        async with await test_connection as conn:
            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM rooms")
                rooms_after_failure = await cursor.fetchone()
                
                await cursor.execute("SELECT COUNT(*) FROM students")
                students_after_failure = await cursor.fetchone()

                assert rooms_after_success[0] == rooms_after_failure[0]
                assert students_after_success[0] == students_after_failure[0]