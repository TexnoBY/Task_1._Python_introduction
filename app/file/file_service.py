from typing import List, Dict, Any, TypeVar, Type
from pydantic import BaseModel, ValidationError

from app.file.interfaces.file_service import IFileService
from app.file.factories.interfaces import IReaderFactory, IWriterFactory

T = TypeVar('T', bound=BaseModel)

class FileService(IFileService):
    def __init__(self, reader_factory: IReaderFactory, writer_factory: IWriterFactory):
        self.reader_factory = reader_factory
        self.writer_factory = writer_factory

    async def read_file(self, filepath: str, model: Type[T]) -> List[T]:
        ext = filepath.split('.')[-1]
        reader = self.reader_factory.get_reader(ext)
        raw_data = await reader.read_file(filepath)
        
        try:
            return [model(**item) for item in raw_data]
        except ValidationError as e:
            raise ValueError(f"Ошибка валидации данных из {filepath} для модели {model.__name__}: {e}")

    async def write(self, filepath: str, data: List[Dict[str, Any]], **kwargs) -> None:
        ext = filepath.split('.')[-1]
        writer = self.writer_factory.get_writer(ext)
        await writer.write(filepath, data, **kwargs)


