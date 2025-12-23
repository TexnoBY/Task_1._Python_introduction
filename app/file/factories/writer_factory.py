from typing import Dict
from app.file.factories.interfaces import IWriterFactory
from app.file.interfaces.file_writer import IFileWriter
from app.file.writers.json_file_writer import JsonFileWriter
from app.file.writers.xml_file_writer import XmlFileWriter


class WriterFactory(IWriterFactory):
    def __init__(self):
        self._writers: Dict[str, IFileWriter] = {
            'json': JsonFileWriter(),
            'xml': XmlFileWriter()
        }
    
    def get_writer(self, ext: str) -> IFileWriter:
        if ext not in self._writers:
            raise ValueError(f"Unsupported output format: {ext}")
        return self._writers[ext]