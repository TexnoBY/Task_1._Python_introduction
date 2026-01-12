import pytest
from unittest.mock import AsyncMock
from app.analytics.repositories.age_analytics_repository import AgeAnalyticsRepository
from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.models.analytics import AnalyticsRoomAvgAge, AnalyticsRoomAgeDiff
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError


class TestAgeAnalyticsRepository:
    
    @pytest.fixture
    def mock_connection(self):
        return AsyncMock()
    
    @pytest.fixture
    def mock_query_provider(self):
        return AsyncMock(spec=IQueryProvider)
    
    @pytest.fixture
    def repository(self, mock_connection, mock_query_provider):
        return AgeAnalyticsRepository(mock_connection, mock_query_provider)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_lowest_avg_age_default_limit(self, repository, mock_query_provider, mock_connection):
        """Test getting rooms with lowest average age with default limit"""
        mock_query_provider.get_query_text.return_value = "SELECT * FROM rooms ORDER BY avg_age ASC limit 5"
        
        mock_results = [
            ('Room A', 18.5),
            ('Room B', 19.2),
            ('Room C', 20.1)
        ]
        
        mock_cursor = AsyncMock()
        cursor_context = AsyncMock()
        cursor_context.__aenter__ = AsyncMock(return_value=mock_cursor)
        cursor_context.__aexit__ = AsyncMock(return_value=None)
        mock_connection.cursor.return_value = cursor_context
        mock_cursor.fetchall.return_value = mock_results
        
        result = await repository.get_rooms_with_lowest_avg_age()
        
        assert len(result) == 3
        assert result[0].room_name == 'Room A'
        assert result[0].avg_age == 18.5
        assert result[1].room_name == 'Room B'
        assert result[1].avg_age == 19.2
        
        mock_query_provider.get_query_text.assert_called_once_with('rooms_with_lowest_avg_age')
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_lowest_avg_age_custom_limit(self, repository, mock_query_provider, mock_connection):
        """Test getting rooms with lowest average age with custom limit"""
        mock_query_provider.get_query_text.return_value = "SELECT * FROM rooms ORDER BY avg_age ASC limit 5"
        
        mock_results = [('Room X', 22.0)]
        
        mock_cursor = AsyncMock()
        cursor_context = AsyncMock()
        cursor_context.__aenter__ = AsyncMock(return_value=mock_cursor)
        cursor_context.__aexit__ = AsyncMock(return_value=None)
        mock_connection.cursor.return_value = cursor_context
        mock_cursor.fetchall.return_value = mock_results
        
        result = await repository.get_rooms_with_lowest_avg_age(limit=10)
        
        assert len(result) == 1
        assert result[0].room_name == 'Room X'
        assert result[0].avg_age == 22.0
        
        mock_query_provider.get_query_text.assert_called_once_with('rooms_with_lowest_avg_age')
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_max_age_diff_default_limit(self, repository, mock_query_provider, mock_connection):
        """Test getting rooms with max age difference with default limit"""
        mock_query_provider.get_query_text.return_value = "SELECT * FROM rooms ORDER BY age_diff DESC limit 5"
        
        mock_results = [
            ('Room X', 15.5),
            ('Room Y', 12.3)
        ]
        
        mock_cursor = AsyncMock()
        cursor_context = AsyncMock()
        cursor_context.__aenter__ = AsyncMock(return_value=mock_cursor)
        cursor_context.__aexit__ = AsyncMock(return_value=None)
        mock_connection.cursor.return_value = cursor_context
        mock_cursor.fetchall.return_value = mock_results
        
        result = await repository.get_rooms_with_max_age_diff()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room X'
        assert result[0].age_diff == 15.5
        assert result[1].room_name == 'Room Y'
        assert result[1].age_diff == 12.3
        
        mock_query_provider.get_query_text.assert_called_once_with('rooms_with_max_age_diff')
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_max_age_diff_custom_limit(self, repository, mock_query_provider, mock_connection):
        """Test getting rooms with max age difference with custom limit"""
        mock_query_provider.get_query_text.return_value = "SELECT * FROM rooms ORDER BY age_diff DESC limit 5"
        
        mock_results = [('Room Z', 8.7)]
        
        mock_cursor = AsyncMock()
        cursor_context = AsyncMock()
        cursor_context.__aenter__ = AsyncMock(return_value=mock_cursor)
        cursor_context.__aexit__ = AsyncMock(return_value=None)
        mock_connection.cursor.return_value = cursor_context
        mock_cursor.fetchall.return_value = mock_results
        
        result = await repository.get_rooms_with_max_age_diff(limit=3)
        
        assert len(result) == 1
        assert result[0].room_name == 'Room Z'
        assert result[0].age_diff == 8.7
        
        mock_query_provider.get_query_text.assert_called_once_with('rooms_with_max_age_diff')
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_lowest_avg_age_query_error(self, repository, mock_connection):
        """Test query execution with error for lowest avg age"""
        mock_query_provider = AsyncMock()
        mock_query_provider.get_query_text.return_value = "SELECT * FROM rooms ORDER BY avg_age ASC limit 5"
        
        mock_cursor = AsyncMock()
        cursor_context = AsyncMock()
        cursor_context.__aenter__ = AsyncMock(return_value=mock_cursor)
        cursor_context.__aexit__ = AsyncMock(return_value=None)
        mock_connection.cursor.return_value = cursor_context
        mock_cursor.execute.side_effect = Exception("Database connection failed")
        
        repository.query_provider = mock_query_provider
        
        with pytest.raises(AnalyticsQueryError) as exc_info:
            await repository.get_rooms_with_lowest_avg_age()
        
        assert "Failed to execute query: Database connection failed" in str(exc_info.value)
        assert exc_info.value.query_name == "get_rooms_with_lowest_avg_age"
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_max_age_diff_query_error(self, repository, mock_connection):
        """Test query execution with error for max age diff"""
        mock_query_provider = AsyncMock()
        mock_query_provider.get_query_text.return_value = "SELECT * FROM rooms ORDER BY age_diff DESC limit 5"
        
        mock_cursor = AsyncMock()
        cursor_context = AsyncMock()
        cursor_context.__aenter__ = AsyncMock(return_value=mock_cursor)
        cursor_context.__aexit__ = AsyncMock(return_value=None)
        mock_connection.cursor.return_value = cursor_context
        mock_cursor.execute.side_effect = Exception("SQL syntax error")
        
        repository.query_provider = mock_query_provider
        
        with pytest.raises(AnalyticsQueryError) as exc_info:
            await repository.get_rooms_with_max_age_diff()
        
        assert "Failed to execute query: SQL syntax error" in str(exc_info.value)
        assert exc_info.value.query_name == "get_rooms_with_max_age_diff"