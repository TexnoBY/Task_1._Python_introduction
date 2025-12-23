from typing import Dict
from app.file.interfaces.file_reader import IFileReader
from app.file.readers.json_file_reader import JsonFileReader
from app.file.factories.interfaces import IReaderFactory


class ReaderFactory(IReaderFactory):
    def __init__(self):
        self._readers: Dict[str, IFileReader] = {
            'json': JsonFileReader()
        }
    
    def get_reader(self, ext: str) -> IFileReader:
        if ext == 'json':
            return self._readers[ext]
        else:
            raise ValueError(f"Unsupported input format: {ext}. Only JSON is supported for reading.")