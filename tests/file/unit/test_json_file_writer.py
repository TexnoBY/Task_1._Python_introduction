import pytest
from unittest.mock import mock_open, patch
import json

from app.file.writers.json_file_writer import JsonFileWriter


class TestJsonFileWriter:
    
    @pytest.mark.asyncio
    async def test_write_success(self):
        test_data = [
            {"id": 1, "name": "Room 101"},
            {"id": 2, "name": "Room 102"}
        ]
        
        with patch("builtins.open", mock_open()) as mock_file:
            writer = JsonFileWriter()
            await writer.write("output.json", test_data)
            
            mock_file.assert_called_once_with("output.json", 'w', encoding='utf-8')
            handle = mock_file()
            written_data = ''.join(call[0][0] for call in handle.write.call_args_list)
            assert json.loads(written_data) == test_data
    
    @pytest.mark.asyncio
    async def test_write_empty_list(self):
        test_data = []
        
        with patch("builtins.open", mock_open()) as mock_file:
            writer = JsonFileWriter()
            await writer.write("empty.json", test_data)
            
            mock_file.assert_called_once_with("empty.json", 'w', encoding='utf-8')
            handle = mock_file()
            written_data = ''.join(call[0][0] for call in handle.write.call_args_list)
            assert json.loads(written_data) == []