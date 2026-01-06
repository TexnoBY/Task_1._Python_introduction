import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.database.interfaces.database_connection import IDatabaseConnection

logger = logging.getLogger(__name__)


class FileBasedQueryProvider(IQueryProvider):
    
    def __init__(self, sql_directory: str):
        self.sql_directory = Path(sql_directory)
        self._query_cache: Dict[str, str] = {}
        self._load_queries()
    
    def _load_queries(self):
        query_mappings = {
            'rooms_with_student_count': 'room_list_with_student_count.sql',
            'rooms_with_lowest_avg_age': '5_rooms_with_lowest_avg_age.sql',
            'rooms_with_max_age_diff': '5_rooms_with_max_age_diff.sql',
            'rooms_with_mixed_sex': 'diff_sex.sql'
        }
        
        for query_name, filename in query_mappings.items():
            file_path = self.sql_directory / filename
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    self._query_cache[query_name] = f.read().strip()
                logger.info(f"Loaded SQL query '{query_name}' from {filename}")
            except FileNotFoundError:
                logger.error(f"SQL file not found: {file_path}")
                raise
    
    def get_query_text(self, query_name: str) -> str:
        if query_name not in self._query_cache:
            raise ValueError(f"Query '{query_name}' not found")
        return self._query_cache[query_name]
    
    async def execute_query(self, query_name: str, connection: IDatabaseConnection, params: Optional[Dict[str, Any]] = None) -> List[Any]:
        query = self.get_query_text(query_name)
        logger.info(f"Executing query '{query_name}' from file")
        
        async with (await connection.cursor()) as cursor:
            if params:
                await cursor.execute(query, params)
            else:
                await cursor.execute(query)
            return await cursor.fetchall()
    
    async def execute_scalar(self, query_name: str, connection: IDatabaseConnection, params: Optional[Dict[str, Any]] = None) -> Any:
        query = self.get_query_text(query_name)
        logger.info(f"Executing scalar query '{query_name}' from file")
        
        async with (await connection.cursor()) as cursor:
            if params:
                await cursor.execute(query, params)
            else:
                await cursor.execute(query)
            result = await cursor.fetchone()
            return result[0] if result else None