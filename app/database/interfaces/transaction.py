from abc import ABC, abstractmethod


class ITransaction(ABC):
    @abstractmethod
    async def __aenter__(self) -> "ITransaction":
        pass

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None: 
        pass
