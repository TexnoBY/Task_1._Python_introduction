from app.repository.DatavaseRepository import DatabaseRepository
from app.repository.analytics_repository import AnalyticsRepository


class UnitOfWork:
    def __init__(self, connection):
        self.conn = connection
        self.rooms = DatabaseRepository(connection, "myapp.rooms")
        self.students = DatabaseRepository(connection, "myapp.students")
        self.analytics = AnalyticsRepository(connection)

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.conn.rollback()
        else:
            await self.conn.commit()
        await self.conn.close()

