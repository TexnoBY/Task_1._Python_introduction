import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from app.data_importer.importers.student_data_importer import StudentDataImporter
from app.models.student import Student
from app.factories.repository_factory import RepositoryFactory


class TestStudentDataImporter:

    @pytest.fixture
    def student_importer(self, mock_repository_factory):
        return StudentDataImporter(mock_repository_factory)

    @pytest.fixture
    def mock_factory_instance(self, mock_repository_factory, mock_student_repository):
        mock_factory = MagicMock()
        mock_repository_factory.return_value = mock_factory
        mock_factory.create_repository.return_value = mock_student_repository
        return mock_factory

    @pytest.mark.parametrize("test_data,description", [
        ("sample_students", "Multiple students"),
        ("empty_students_list", "Empty list"),
        ("single_student", "Single student"),
    ])
    async def test_import_data_success_various_scenarios(
        self, 
        student_importer, 
        mock_repository_factory, 
        mock_connection,
        mock_factory_instance,
        mock_student_repository,
        test_data,
        description,
        request
    ):
        students = request.getfixturevalue(test_data)

        await student_importer.import_data(mock_connection, students)

        mock_repository_factory.assert_called_once_with(mock_connection)
        mock_factory_instance.create_repository.assert_called_once_with(Student)
        mock_student_repository.bulk_insert.assert_called_once_with(students)

    async def test_import_data_repository_factory_error(self, student_importer, mock_repository_factory, mock_connection, sample_students):
        mock_repository_factory.side_effect = Exception("Factory error")

        with pytest.raises(Exception, match="Factory error"):
            await student_importer.import_data(mock_connection, sample_students)

    async def test_import_data_bulk_insert_error(
        self, 
        student_importer, 
        mock_repository_factory, 
        mock_connection,
        mock_factory_instance,
        mock_student_repository,
        sample_students
    ):
        mock_student_repository.bulk_insert.side_effect = Exception("Database error")

        with pytest.raises(Exception, match="Database error"):
            await student_importer.import_data(mock_connection, sample_students)

    def test_initialization(self, mock_repository_factory):
        importer = StudentDataImporter(mock_repository_factory)
        assert importer._repository_factory == mock_repository_factory

    async def test_import_data_various_student_types(
        self,
        student_importer,
        mock_repository_factory,
        mock_connection,
        mock_factory_instance,
        mock_student_repository
    ):
        various_students = [
            Student(id=1, name="Male Student", birthday=datetime(1990, 1, 1), room=101, sex="M"),
            Student(id=2, name="Female Student", birthday=datetime(1992, 2, 2), room=102, sex="F"),
            Student(id=3, name="Another Male", birthday=datetime(1991, 3, 3), room=103, sex="M")
        ]

        await student_importer.import_data(mock_connection, various_students)

        mock_student_repository.bulk_insert.assert_called_once_with(various_students)