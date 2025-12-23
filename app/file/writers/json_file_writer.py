import json
from typing import List, Dict, Any

from app.file.interfaces.file_writer import IFileWriter


class JsonFileWriter(IFileWriter):
    async def write(self, filepath: str, data: List[Dict[str, Any]], **kwargs) -> None:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
