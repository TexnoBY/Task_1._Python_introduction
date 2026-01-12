import pytest
from unittest.mock import mock_open, patch
import json

from app.file.writers.xml_file_writer import XmlFileWriter


class TestXmlFileWriter:
    
    @pytest.mark.asyncio
    async def test_write_success(self):
        test_data = [
            {"id": 1, "name": "Room 101"},
            {"id": 2, "name": "Room 102"}
        ]
        
        with patch("xml.etree.ElementTree.ElementTree.write") as mock_write:
            writer = XmlFileWriter()
            await writer.write("output.xml", test_data)
            
            mock_write.assert_called_once_with("output.xml", encoding='utf-8', xml_declaration=True)
    
    @pytest.mark.asyncio
    async def test_write_empty_list(self):
        test_data = []
        
        with patch("xml.etree.ElementTree.ElementTree.write") as mock_write:
            writer = XmlFileWriter()
            await writer.write("empty.xml", test_data)
            
            mock_write.assert_called_once_with("empty.xml", encoding='utf-8', xml_declaration=True)