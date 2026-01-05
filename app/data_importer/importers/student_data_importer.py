from typing import List

from app.factories.repository_factory import RepositoryFactory
from app.models.student import Student


class StudentDataImporter:
    def __init__(self, repository_factory: type[RepositoryFactory]):
        self._repository_factory = repository_factory

    async def import_data(self, connection, data: List[Student]) -> None:
        repository_factory = self._repository_factory(connection)
        student_repository = repository_factory.create_repository(Student)
        await student_repository.bulk_insert(data)