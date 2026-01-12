import pytest
from unittest.mock import MagicMock

from app.file.factories.reader_factory import ReaderFactory
from app.file.readers.json_file_reader import JsonFileReader


class TestReaderFactory:
    
    def test_get_json_reader(self):
        factory = ReaderFactory()
        reader = factory.get_reader("json")
        
        assert isinstance(reader, JsonFileReader)
    
    def test_get_unsupported_format(self):
        factory = ReaderFactory()
        
        with pytest.raises(ValueError, match="Unsupported input format: xml"):
            factory.get_reader("xml")