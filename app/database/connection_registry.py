from typing import Dict, Type, Callable

from app.database.interfaces.database_connection import IDatabaseConnection


class ConnectionRegistry:

    _connections: Dict[str, Type[IDatabaseConnection]] = {}
    _factories: Dict[str, Callable[[], IDatabaseConnection]]= {}

    @classmethod
    def register_connection(cls, name: str, connection_class: Type[IDatabaseConnection]):
        cls._connections[name] = connection_class

    @classmethod
    def register_factory(cls, name: str, factory_func: Callable[[], IDatabaseConnection]):
        cls._factories[name] = factory_func

    @classmethod
    def get_available_types(cls) -> list[str]:
        return list(set(cls._connections.keys())) | set(cls._factories.keys())

    @classmethod
    def clear(cls):
        cls._connections.clear()
        cls._factories.clear()