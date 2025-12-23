import pytest
from unittest.mock import Mock
import asyncio
from app.file.file_service import FileService
from app.file.interfaces.file_reader import IFileReader
from app.file.interfaces.file_writer import IFileWriter
from app.file.factories.interfaces import IReaderFactory, IWriterFactory
from pydantic import BaseModel


class TestModel(BaseModel):
    id: int
    name: str


@pytest.fixture
def mock_reader_factory():
    factory = Mock(spec=IReaderFactory)
    reader = Mock(spec=IFileReader)
    factory.get_reader.return_value = reader
    return factory, reader


@pytest.fixture
def mock_writer_factory():
    factory = Mock(spec=IWriterFactory)
    writer = Mock(spec=IFileWriter)
    factory.get_writer.return_value = writer
    return factory, writer


class TestFileService:
    def test_write_json_creates_file_with_correct_content(self, tmp_path, sample_students_data):
        file_path = tmp_path / "test_output.json"
        reader_factory = Mock(spec=IReaderFactory)
        writer_factory = Mock(spec=IWriterFactory)
        
        writer_mock = Mock(spec=IFileWriter)
        writer_factory.get_writer.return_value = writer_mock
        
        file_service = FileService(reader_factory=reader_factory, writer_factory=writer_factory)

        asyncio.run(file_service.write(str(file_path), sample_students_data))

        writer_factory.get_writer.assert_called_once_with('json')
        writer_mock.write.assert_called_once_with(str(file_path), sample_students_data)

    def test_write_xml_creates_file_with_correct_content(self, tmp_path, sample_students_data):
        file_path = tmp_path / "test_output.xml"
        root_name = "students"
        item_name = "student"
        reader_factory = Mock(spec=IReaderFactory)
        writer_factory = Mock(spec=IWriterFactory)
        
        writer_mock = Mock(spec=IFileWriter)
        writer_factory.get_writer.return_value = writer_mock
        
        file_service = FileService(reader_factory=reader_factory, writer_factory=writer_factory)

        asyncio.run(file_service.write(str(file_path), sample_students_data, root_element_name=root_name, item_element_name=item_name))

        writer_factory.get_writer.assert_called_once_with('xml')
        writer_mock.write.assert_called_once_with(str(file_path), sample_students_data, root_element_name=root_name, item_element_name=item_name)

    @pytest.mark.asyncio
    async def test_read_file_uses_reader_factory_with_model(self, mock_reader_factory, sample_students_data):
        factory_mock, reader_mock = mock_reader_factory
        writer_factory = Mock(spec=IWriterFactory)
        
        file_service = FileService(reader_factory=factory_mock, writer_factory=writer_factory)
        test_file_path = "data/test.json"
        
        reader_mock.read_file.return_value = sample_students_data

        result = await file_service.read_file(test_file_path, TestModel)

        factory_mock.get_reader.assert_called_once_with("json")
        reader_mock.read_file.assert_called_once_with(test_file_path)
        assert len(result) == len(sample_students_data)
        assert all(isinstance(item, TestModel) for item in result)

    @pytest.mark.asyncio
    async def test_read_file_with_json_extension(self, mock_reader_factory, sample_students_data):
        factory_mock, reader_mock = mock_reader_factory
        writer_factory = Mock(spec=IWriterFactory)
        
        file_service = FileService(reader_factory=factory_mock, writer_factory=writer_factory)
        test_file_path = "data/test.json"
        
        reader_mock.read_file.return_value = sample_students_data

        await file_service.read_file(test_file_path, TestModel)

        factory_mock.get_reader.assert_called_once_with("json")
        reader_mock.read_file.assert_called_once_with(test_file_path)