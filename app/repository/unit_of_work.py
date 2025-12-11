from app.repository.DatavaseRepository import DatabaseRepository
from app.repository.analytics_repository import AnalyticsRepository


class UnitOfWork:
    def __init__(self, connection):
        self.conn = connection
        self.rooms = DatabaseRepository(connection, "myapp.rooms")
        self.students = DatabaseRepository(connection, "myapp.students")
        self.analytics = AnalyticsRepository(connection)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.conn.rollback()
        else:
            self.conn.commit()
        self.conn.close()

