from typing import List

from app.factories.repository_factory import RepositoryFactory
from app.models.room import Room


class RoomDataImporter:
    def __init__(self, repository_factory: type[RepositoryFactory]):
        self._repository_factory = repository_factory

    async def import_data(self, connection, data: List[Room]) -> None:
        repository_factory = self._repository_factory(connection)
        room_repository = repository_factory.create_repository(Room)
        await room_repository.bulk_insert(data)