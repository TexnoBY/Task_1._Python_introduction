import xml.etree.ElementTree as ET
from typing import List, Dict, Any

from app.file.interfaces.file_writer import IFileWriter


class XmlFileWriter(IFileWriter):
    async def write(self, filepath: str, data: List[Dict[str, Any]], **kwargs) -> None:

        root_element_name: str = kwargs.get('root_element_name', 'items')
        item_element_name: str = kwargs.get('item_element_name', 'item')
        root = ET.Element(root_element_name)
        for item_data in data:
            item = ET.SubElement(root, item_element_name)
            for key, value in item_data.items():
                element = ET.SubElement(item, key)
                element.text = str(value)

        tree = ET.ElementTree(root)
        tree.write(filepath, encoding='utf-8', xml_declaration=True)