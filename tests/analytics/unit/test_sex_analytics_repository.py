import pytest
from unittest.mock import AsyncMock
from app.analytics.repositories.sex_analytics_repository import SexAnalyticsRepository
from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.models.analytics import AnalyticsRoomNameWithMixedSex
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError


class TestSexAnalyticsRepository:
    
    @pytest.fixture
    def mock_connection(self):
        return AsyncMock()
    
    @pytest.fixture
    def mock_query_provider(self):
        return AsyncMock(spec=IQueryProvider)
    
    @pytest.fixture
    def repository(self, mock_connection, mock_query_provider):
        return SexAnalyticsRepository(mock_connection, mock_query_provider)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_success(self, repository, mock_query_provider):
        mock_results = [
            ('Room A',),
            ('Room B',),
            ('Room C',)
        ]
        mock_query_provider.execute_query.return_value = mock_results
        
        result = await repository.get_rooms_with_mixed_sex()
        
        assert len(result) == 3
        assert result[0].room_name == 'Room A'
        assert result[1].room_name == 'Room B'
        assert result[2].room_name == 'Room C'
        
        mock_query_provider.execute_query.assert_called_once_with(
            'rooms_with_mixed_sex', 
            repository.connection
        )
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_empty_result(self, repository, mock_query_provider):
        mock_query_provider.execute_query.return_value = []
        
        result = await repository.get_rooms_with_mixed_sex()
        
        assert result == []
        mock_query_provider.execute_query.assert_called_once_with(
            'rooms_with_mixed_sex', 
            repository.connection
        )
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_single_result(self, repository, mock_query_provider):
        mock_results = [('Only Mixed Room',)]
        mock_query_provider.execute_query.return_value = mock_results
        
        result = await repository.get_rooms_with_mixed_sex()
        
        assert len(result) == 1
        assert result[0].room_name == 'Only Mixed Room'
        
        mock_query_provider.execute_query.assert_called_once_with(
            'rooms_with_mixed_sex', 
            repository.connection
        )
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_query_error(self, repository, mock_query_provider):
        mock_query_provider.execute_query.side_effect = Exception("Connection timeout")
        
        with pytest.raises(AnalyticsQueryError) as exc_info:
            await repository.get_rooms_with_mixed_sex()
        
        assert "Failed to execute query: Connection timeout" in str(exc_info.value)
        assert exc_info.value.query_name == "get_rooms_with_mixed_sex"
        assert isinstance(exc_info.value.original_error, Exception)
        
        mock_query_provider.execute_query.assert_called_once_with(
            'rooms_with_mixed_sex', 
            repository.connection
        )
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_null_values(self, repository, mock_query_provider):
        mock_results = [
            ('Room A',),
            ('',),
            ('Room C',)
        ]
        mock_query_provider.execute_query.return_value = mock_results
        
        result = await repository.get_rooms_with_mixed_sex()
        
        assert len(result) == 3
        assert result[0].room_name == 'Room A'
        assert result[1].room_name == ''
        assert result[2].room_name == 'Room C'
        
        mock_query_provider.execute_query.assert_called_once_with(
            'rooms_with_mixed_sex', 
            repository.connection
        )