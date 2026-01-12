import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from pathlib import Path
from app.analytics.query_providers.file_based_query_provider import FileBasedQueryProvider
from app.database.interfaces.database_connection import IDatabaseConnection


class TestFileBasedQueryProvider:
    
    @patch('builtins.open', create=True)
    @patch('pathlib.Path.exists')
    def test_init_loads_queries(self, mock_exists, mock_open):
        mock_exists.return_value = True
        mock_file = MagicMock()
        mock_file.read.return_value = "SELECT * FROM test_table"
        mock_open.return_value.__enter__.return_value = mock_file
        
        provider = FileBasedQueryProvider("test_sql_dir")
        
        assert len(provider._query_cache) == 4
        assert 'rooms_with_student_count' in provider._query_cache
        assert 'rooms_with_lowest_avg_age' in provider._query_cache
        assert 'rooms_with_max_age_diff' in provider._query_cache
        assert 'rooms_with_mixed_sex' in provider._query_cache
    
    @patch('builtins.open', side_effect=FileNotFoundError)
    @patch('pathlib.Path.exists')
    def test_init_file_not_found_error(self, mock_exists, mock_open):
        mock_exists.return_value = False
        
        with pytest.raises(FileNotFoundError):
            FileBasedQueryProvider("nonexistent_dir")
    
    def test_get_query_text_success(self):
        provider = FileBasedQueryProvider.__new__(FileBasedQueryProvider)
        provider._query_cache = {'test_query': 'SELECT * FROM test'}
        
        result = provider.get_query_text('test_query')
        
        assert result == 'SELECT * FROM test'
    
    def test_get_query_text_not_found(self):
        provider = FileBasedQueryProvider.__new__(FileBasedQueryProvider)
        provider._query_cache = {}
        
        with pytest.raises(ValueError, match="Query 'unknown_query' not found"):
            provider.get_query_text('unknown_query')
    
    @pytest.mark.asyncio
    async def test_execute_query_success(self):
        mock_connection = AsyncMock(spec=IDatabaseConnection)
        mock_cursor = AsyncMock()
        mock_cursor.fetchall.return_value = [('Room1', 5), ('Room2', 3)]
        mock_cursor.__aenter__.return_value = mock_cursor
        mock_cursor.__aexit__.return_value = None
        
        mock_connection.cursor.return_value = mock_cursor
        
        provider = FileBasedQueryProvider.__new__(FileBasedQueryProvider)
        provider._query_cache = {'test_query': 'SELECT * FROM rooms'}
        
        result = await provider.execute_query('test_query', mock_connection)
        
        assert result == [('Room1', 5), ('Room2', 3)]
        mock_cursor.execute.assert_called_once_with('SELECT * FROM rooms')
        mock_cursor.fetchall.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_execute_query_with_params(self):
        mock_connection = AsyncMock(spec=IDatabaseConnection)
        mock_cursor = AsyncMock()
        mock_cursor.fetchall.return_value = [('Room1', 5)]
        mock_cursor.__aenter__.return_value = mock_cursor
        mock_cursor.__aexit__.return_value = None
        
        mock_connection.cursor.return_value = mock_cursor
        
        provider = FileBasedQueryProvider.__new__(FileBasedQueryProvider)
        provider._query_cache = {'test_query': 'SELECT * FROM rooms WHERE name = %s'}
        
        result = await provider.execute_query('test_query', mock_connection, {'name': 'Room1'})
        
        assert result == [('Room1', 5)]
        mock_cursor.execute.assert_called_once_with('SELECT * FROM rooms WHERE name = %s', {'name': 'Room1'})
    
    @pytest.mark.asyncio
    async def test_execute_scalar_success(self):
        mock_connection = AsyncMock(spec=IDatabaseConnection)
        mock_cursor = AsyncMock()
        mock_cursor.fetchone.return_value = (42,)
        mock_cursor.__aenter__.return_value = mock_cursor
        mock_cursor.__aexit__.return_value = None
        
        mock_connection.cursor.return_value = mock_cursor
        
        provider = FileBasedQueryProvider.__new__(FileBasedQueryProvider)
        provider._query_cache = {'count_query': 'SELECT COUNT(*) FROM rooms'}
        
        result = await provider.execute_scalar('count_query', mock_connection)
        
        assert result == 42
        mock_cursor.execute.assert_called_once_with('SELECT COUNT(*) FROM rooms')
        mock_cursor.fetchone.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_execute_scalar_no_result(self):
        mock_connection = AsyncMock(spec=IDatabaseConnection)
        mock_cursor = AsyncMock()
        mock_cursor.fetchone.return_value = None
        mock_cursor.__aenter__.return_value = mock_cursor
        mock_cursor.__aexit__.return_value = None
        
        mock_connection.cursor.return_value = mock_cursor
        
        provider = FileBasedQueryProvider.__new__(FileBasedQueryProvider)
        provider._query_cache = {'count_query': 'SELECT COUNT(*) FROM empty_table'}
        
        result = await provider.execute_scalar('count_query', mock_connection)
        
        assert result is None
        mock_cursor.execute.assert_called_once_with('SELECT COUNT(*) FROM empty_table')
        mock_cursor.fetchone.assert_called_once()