import pytest
import asyncio
from datetime import datetime

from app.data_importer.importers.student_data_importer import StudentDataImporter
from app.factories.repository_factory import RepositoryFactory
from app.models.student import Student


@pytest.mark.integration
class TestStudentDataImporterIntegration:

    async def test_import_real_data_to_database(self, test_connection, setup_test_schema):
        students = [
            Student(id=1, name="John Doe", birthday=datetime(1990, 1, 15), room=101, sex="M"),
            Student(id=2, name="Jane Smith", birthday=datetime(1992, 3, 20), room=102, sex="F"),
            Student(id=3, name="Bob Johnson", birthday=datetime(1991, 7, 10), room=101, sex="M")
        ]

        importer = StudentDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, students)

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM students")
                count = await cursor.fetchone()
                assert count[0] == 3

                await cursor.execute("SELECT id, name, birthday, room, sex FROM students ORDER BY id")
                results = await cursor.fetchall()
                
                assert len(results) == 3
                assert results[0][1] == "John Doe"
                assert results[1][1] == "Jane Smith" 
                assert results[2][1] == "Bob Johnson"

    async def test_import_empty_list_to_database(self, test_connection, setup_test_schema):
        importer = StudentDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, [])

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM students")
                count = await cursor.fetchone()
                assert count[0] == 0

    async def test_import_single_student_to_database(self, test_connection, setup_test_schema):
        single_student = [Student(id=1, name="Single Student", birthday=datetime(1990, 1, 1), room=101, sex="M")]
        importer = StudentDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, single_student)

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM students")
                count = await cursor.fetchone()
                assert count[0] == 1

                await cursor.execute("SELECT name, birthday, room, sex FROM students")
                result = await cursor.fetchone()
                assert result[0] == "Single Student"
                assert result[1] == datetime(1990, 1, 1)
                assert result[2] == 101
                assert result[3] == "M"

    async def test_import_various_student_types_to_database(self, test_connection, setup_test_schema):
        various_students = [
            Student(id=1, name="Male Student", birthday=datetime(1990, 1, 1), room=101, sex="M"),
            Student(id=2, name="Female Student", birthday=datetime(1992, 2, 2), room=102, sex="F"),
            Student(id=3, name="Another Male", birthday=datetime(1991, 3, 3), room=103, sex="M")
        ]
        importer = StudentDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, various_students)

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM students")
                count = await cursor.fetchone()
                assert count[0] == 3

                await cursor.execute("SELECT name, sex FROM students ORDER BY id")
                results = await cursor.fetchall()
                assert results[0] == ("Male Student", "M")
                assert results[1] == ("Female Student", "F")
                assert results[2] == ("Another Male", "M")

    async def test_import_large_dataset(self, test_connection, setup_test_schema):
        large_students = [
            Student(id=i, name=f"Student {i}", birthday=datetime(1990 + (i % 10), 1, 1), room=100 + (i % 10), sex="M" if i % 2 == 0 else "F")
            for i in range(1, 101)
        ]
        importer = StudentDataImporter(RepositoryFactory)

        async with await test_connection as conn:
            await importer.import_data(conn, large_students)

            async with conn.cursor() as cursor:
                await cursor.execute("SELECT COUNT(*) FROM students")
                count = await cursor.fetchone()
                assert count[0] == 100

    async def test_transaction_rollback_on_error(self, test_connection, setup_test_schema):
        valid_students = [
            Student(id=1, name="Valid Student", birthday=datetime(1990, 1, 1), room=101, sex="M")
        ]
        
        invalid_student = Student(id=1, name="Invalid Student", birthday=datetime(1990, 1, 1), room=101, sex="M")
        
        # First insert valid data
        importer = StudentDataImporter(RepositoryFactory)
        async with await test_connection as conn:
            await importer.import_data(conn, valid_students)

        # Try to insert duplicate ID (should fail and rollback)
        async with await test_connection as conn:
            async with conn.begin_transaction() as tx:
                try:
                    await importer.import_data(conn, [invalid_student])
                except Exception:
                    await tx.rollback()
                
                # Verify only the original data exists
                async with conn.cursor() as cursor:
                    await cursor.execute("SELECT COUNT(*) FROM students")
                    count = await cursor.fetchone()
                    assert count[0] == 1

                    await cursor.execute("SELECT name FROM students")
                    result = await cursor.fetchone()
                    assert result[0] == "Valid Student"