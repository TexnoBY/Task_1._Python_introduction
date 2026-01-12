import pytest
from unittest.mock import mock_open, patch, AsyncMock
import json
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from app.file.readers.json_file_reader import JsonFileReader


class TestJsonFileReader:
    
    @pytest.mark.asyncio
    async def test_read_file_success(self):
        mock_data = [
            {"id": 1, "name": "Room 101"},
            {"id": 2, "name": "Room 102"}
        ]
        
        with patch("builtins.open", mock_open(read_data=json.dumps(mock_data))):
            reader = JsonFileReader()
            result = await reader.read_file("test.json")
            
            assert len(result) == 2
            assert result[0]["id"] == 1
            assert result[0]["name"] == "Room 101"
            assert result[1]["id"] == 2
            assert result[1]["name"] == "Room 102"
    
    @pytest.mark.asyncio
    async def test_read_empty_file(self):
        with patch("builtins.open", mock_open(read_data="[]")):
            reader = JsonFileReader()
            result = await reader.read_file("empty.json")
            
            assert result == []
    
    @pytest.mark.asyncio
    async def test_read_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            reader = JsonFileReader()
            await reader.read_file("nonexistent.json")