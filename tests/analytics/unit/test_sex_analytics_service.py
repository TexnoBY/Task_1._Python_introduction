import pytest
from unittest.mock import AsyncMock
from app.analytics.services.sex_analytics_service import SexAnalyticsService
from app.analytics.interfaces.i_sex_analytics_repository import ISexAnalyticsRepository
from app.models.analytics import AnalyticsRoomNameWithMixedSex
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError


class TestSexAnalyticsService:
    
    @pytest.fixture
    def mock_repository(self):
        return AsyncMock(spec=ISexAnalyticsRepository)
    
    @pytest.fixture
    def service(self, mock_repository):
        return SexAnalyticsService(mock_repository)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_success(self, service, mock_repository):
        mock_results = [
            AnalyticsRoomNameWithMixedSex(room_name='Room A'),
            AnalyticsRoomNameWithMixedSex(room_name='Room B')
        ]
        mock_repository.get_rooms_with_mixed_sex.return_value = mock_results
        
        result = await service.get_rooms_with_mixed_sex()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room A'
        assert result[1].room_name == 'Room B'
        
        mock_repository.get_rooms_with_mixed_sex.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_empty_result(self, service, mock_repository):
        mock_repository.get_rooms_with_mixed_sex.return_value = []
        
        result = await service.get_rooms_with_mixed_sex()
        
        assert result == []
        mock_repository.get_rooms_with_mixed_sex.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_single_result(self, service, mock_repository):
        mock_results = [
            AnalyticsRoomNameWithMixedSex(room_name='Only Mixed Room')
        ]
        mock_repository.get_rooms_with_mixed_sex.return_value = mock_results
        
        result = await service.get_rooms_with_mixed_sex()
        
        assert len(result) == 1
        assert result[0].room_name == 'Only Mixed Room'
        
        mock_repository.get_rooms_with_mixed_sex.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_repository_error(self, service, mock_repository):
        mock_repository.get_rooms_with_mixed_sex.side_effect = AnalyticsQueryError(
            message="Database connection failed",
            query_name="mixed_sex_query",
            original_error=Exception("Connection timeout")
        )
        
        with pytest.raises(AnalyticsQueryError) as exc_info:
            await service.get_rooms_with_mixed_sex()
        
        assert "Database connection failed" in str(exc_info.value)
        assert exc_info.value.query_name == "mixed_sex_query"
        
        mock_repository.get_rooms_with_mixed_sex.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_general_exception(self, service, mock_repository):
        mock_repository.get_rooms_with_mixed_sex.side_effect = Exception("Unexpected error")
        
        with pytest.raises(Exception) as exc_info:
            await service.get_rooms_with_mixed_sex()
        
        assert "Unexpected error" in str(exc_info.value)
        
        mock_repository.get_rooms_with_mixed_sex.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_empty_values(self, service, mock_repository):
        mock_results = [
            AnalyticsRoomNameWithMixedSex(room_name='Room A'),
            AnalyticsRoomNameWithMixedSex(room_name=''),
            AnalyticsRoomNameWithMixedSex(room_name='Room C')
        ]
        mock_repository.get_rooms_with_mixed_sex.return_value = mock_results
        
        result = await service.get_rooms_with_mixed_sex()
        
        assert len(result) == 3
        assert result[0].room_name == 'Room A'
        assert result[1].room_name == ''
        assert result[2].room_name == 'Room C'
        
        mock_repository.get_rooms_with_mixed_sex.assert_called_once()