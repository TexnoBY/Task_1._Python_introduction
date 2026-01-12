import pytest
from unittest.mock import AsyncMock
from app.analytics.services.age_analytics_service import AgeAnalyticsService
from app.analytics.interfaces.i_age_analytics_repository import IAgeAnalyticsRepository
from app.models.analytics import AnalyticsRoomAvgAge, AnalyticsRoomAgeDiff
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError


class TestAgeAnalyticsService:
    
    @pytest.fixture
    def mock_repository(self):
        return AsyncMock(spec=IAgeAnalyticsRepository)
    
    @pytest.fixture
    def service(self, mock_repository):
        return AgeAnalyticsService(mock_repository)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_lowest_avg_age_default_limit(self, service, mock_repository):
        """Test getting rooms with lowest avg age with default limit"""
        mock_results = [
            AnalyticsRoomAvgAge(room_name='Room A', avg_age=18.5),
            AnalyticsRoomAvgAge(room_name='Room B', avg_age=19.2)
        ]
        mock_repository.get_rooms_with_lowest_avg_age.return_value = mock_results
        
        result = await service.get_rooms_with_lowest_avg_age()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room A'
        assert result[0].avg_age == 18.5
        
        mock_repository.get_rooms_with_lowest_avg_age.assert_called_once_with(5)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_lowest_avg_age_custom_limit(self, service, mock_repository):
        """Test getting rooms with lowest avg age with custom limit"""
        mock_results = [
            AnalyticsRoomAvgAge(room_name='Room X', avg_age=22.0)
        ]
        mock_repository.get_rooms_with_lowest_avg_age.return_value = mock_results
        
        result = await service.get_rooms_with_lowest_avg_age(limit=10)
        
        assert len(result) == 1
        assert result[0].room_name == 'Room X'
        assert result[0].avg_age == 22.0
        
        mock_repository.get_rooms_with_lowest_avg_age.assert_called_once_with(10)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_max_age_diff_default_limit(self, service, mock_repository):
        """Test getting rooms with max age diff with default limit"""
        mock_results = [
            AnalyticsRoomAgeDiff(room_name='Room X', age_diff=15.5),
            AnalyticsRoomAgeDiff(room_name='Room Y', age_diff=12.3)
        ]
        mock_repository.get_rooms_with_max_age_diff.return_value = mock_results
        
        result = await service.get_rooms_with_max_age_diff()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room X'
        assert result[0].age_diff == 15.5
        
        mock_repository.get_rooms_with_max_age_diff.assert_called_once_with(5)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_max_age_diff_custom_limit(self, service, mock_repository):
        """Test getting rooms with max age diff with custom limit"""
        mock_results = [
            AnalyticsRoomAgeDiff(room_name='Room Z', age_diff=8.7)
        ]
        mock_repository.get_rooms_with_max_age_diff.return_value = mock_results
        
        result = await service.get_rooms_with_max_age_diff(limit=3)
        
        assert len(result) == 1
        assert result[0].room_name == 'Room Z'
        assert result[0].age_diff == 8.7
        
        mock_repository.get_rooms_with_max_age_diff.assert_called_once_with(3)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_lowest_avg_age_repository_error(self, service, mock_repository):
        """Test service call when repository raises error"""
        mock_repository.get_rooms_with_lowest_avg_age.side_effect = AnalyticsQueryError(
            message="Query failed",
            query_name="avg_age_query",
            original_error=Exception("DB error")
        )
        
        with pytest.raises(AnalyticsQueryError) as exc_info:
            await service.get_rooms_with_lowest_avg_age()
        
        assert "Query failed" in str(exc_info.value)
        mock_repository.get_rooms_with_lowest_avg_age.assert_called_once_with(5)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_max_age_diff_repository_error(self, service, mock_repository):
        """Test service call when repository raises error"""
        mock_repository.get_rooms_with_max_age_diff.side_effect = Exception("Unexpected error")
        
        with pytest.raises(Exception) as exc_info:
            await service.get_rooms_with_max_age_diff()
        
        assert "Unexpected error" in str(exc_info.value)
        mock_repository.get_rooms_with_max_age_diff.assert_called_once_with(5)