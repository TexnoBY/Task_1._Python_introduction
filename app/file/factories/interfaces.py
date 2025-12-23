from abc import ABC, abstractmethod

from app.file.interfaces.file_reader import IFileReader
from app.file.interfaces.file_writer import IFileWriter


class IReaderFactory(ABC):
    @abstractmethod
    def get_reader(self, ext: str) -> IFileReader:
        pass


class IWriterFactory(ABC):
    @abstractmethod
    def get_writer(self, ext: str) -> IFileWriter:
        pass