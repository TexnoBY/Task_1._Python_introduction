import pytest
from unittest.mock import AsyncMock
from app.analytics.services.analytics_service import AnalyticsService
from app.analytics.services.student_count_service import StudentCountService
from app.analytics.services.age_analytics_service import AgeAnalyticsService
from app.analytics.services.sex_analytics_service import SexAnalyticsService
from app.models.analytics import (
    AnalyticsRoomStudentCount,
    AnalyticsRoomAvgAge,
    AnalyticsRoomAgeDiff,
    AnalyticsRoomNameWithMixedSex
)
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError


class TestAnalyticsService:
    
    @pytest.fixture
    def mock_student_count_service(self):
        return AsyncMock(spec=StudentCountService)
    
    @pytest.fixture
    def mock_age_analytics_service(self):
        return AsyncMock(spec=AgeAnalyticsService)
    
    @pytest.fixture
    def mock_sex_analytics_service(self):
        return AsyncMock(spec=SexAnalyticsService)
    
    @pytest.fixture
    def service(self, mock_student_count_service, mock_age_analytics_service, mock_sex_analytics_service):
        return AnalyticsService(
            student_count_service=mock_student_count_service,
            age_analytics_service=mock_age_analytics_service,
            sex_analytics_service=mock_sex_analytics_service
        )
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_student_count_success(self, service, mock_student_count_service):
        """Test successful student count query"""
        mock_results = [
            AnalyticsRoomStudentCount(room_name='Room A', students_count=5),
            AnalyticsRoomStudentCount(room_name='Room B', students_count=3)
        ]
        mock_student_count_service.get_rooms_with_student_count.return_value = mock_results
        
        result = await service.get_rooms_with_student_count()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room A'
        assert result[0].students_count == 5
        assert result[1].room_name == 'Room B'
        assert result[1].students_count == 3
        
        mock_student_count_service.get_rooms_with_student_count.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_lowest_avg_age_default_limit(self, service, mock_age_analytics_service):
        """Test getting rooms with lowest avg age with default limit"""
        mock_results = [
            AnalyticsRoomAvgAge(room_name='Room X', avg_age=18.5),
            AnalyticsRoomAvgAge(room_name='Room Y', avg_age=19.2)
        ]
        mock_age_analytics_service.get_rooms_with_lowest_avg_age.return_value = mock_results
        
        result = await service.get_rooms_with_lowest_avg_age()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room X'
        assert result[0].avg_age == 18.5
        
        mock_age_analytics_service.get_rooms_with_lowest_avg_age.assert_called_once_with(5)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_lowest_avg_age_custom_limit(self, service, mock_age_analytics_service):
        """Test getting rooms with lowest avg age with custom limit"""
        mock_results = [
            AnalyticsRoomAvgAge(room_name='Room Z', avg_age=22.0)
        ]
        mock_age_analytics_service.get_rooms_with_lowest_avg_age.return_value = mock_results
        
        result = await service.get_rooms_with_lowest_avg_age(limit=10)
        
        assert len(result) == 1
        assert result[0].room_name == 'Room Z'
        assert result[0].avg_age == 22.0
        
        mock_age_analytics_service.get_rooms_with_lowest_avg_age.assert_called_once_with(10)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_max_age_diff_default_limit(self, service, mock_age_analytics_service):
        """Test getting rooms with max age diff with default limit"""
        mock_results = [
            AnalyticsRoomAgeDiff(room_name='Room A', age_diff=15.5),
            AnalyticsRoomAgeDiff(room_name='Room B', age_diff=12.3)
        ]
        mock_age_analytics_service.get_rooms_with_max_age_diff.return_value = mock_results
        
        result = await service.get_rooms_with_max_age_diff()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room A'
        assert result[0].age_diff == 15.5
        
        mock_age_analytics_service.get_rooms_with_max_age_diff.assert_called_once_with(5)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_max_age_diff_custom_limit(self, service, mock_age_analytics_service):
        """Test getting rooms with max age diff with custom limit"""
        mock_results = [
            AnalyticsRoomAgeDiff(room_name='Room C', age_diff=8.7)
        ]
        mock_age_analytics_service.get_rooms_with_max_age_diff.return_value = mock_results
        
        result = await service.get_rooms_with_max_age_diff(limit=3)
        
        assert len(result) == 1
        assert result[0].room_name == 'Room C'
        assert result[0].age_diff == 8.7
        
        mock_age_analytics_service.get_rooms_with_max_age_diff.assert_called_once_with(3)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_mixed_sex_success(self, service, mock_sex_analytics_service):
        """Test successful mixed sex rooms query"""
        mock_results = [
            AnalyticsRoomNameWithMixedSex(room_name='Room M1'),
            AnalyticsRoomNameWithMixedSex(room_name='Room M2')
        ]
        mock_sex_analytics_service.get_rooms_with_mixed_sex.return_value = mock_results
        
        result = await service.get_rooms_with_mixed_sex()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room M1'
        assert result[1].room_name == 'Room M2'
        
        mock_sex_analytics_service.get_rooms_with_mixed_sex.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_service_error_propagation(self, service, mock_student_count_service):
        """Test that errors from services are properly propagated"""
        mock_student_count_service.get_rooms_with_student_count.side_effect = AnalyticsQueryError(
            message="Service error",
            query_name="test_query",
            original_error=Exception("Connection failed")
        )
        
        with pytest.raises(AnalyticsQueryError) as exc_info:
            await service.get_rooms_with_student_count()
        
        assert "Service error" in str(exc_info.value)
        assert exc_info.value.query_name == "test_query"
        
        mock_student_count_service.get_rooms_with_student_count.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_service_general_exception(self, service, mock_age_analytics_service):
        """Test that general exceptions are properly propagated"""
        mock_age_analytics_service.get_rooms_with_lowest_avg_age.side_effect = Exception("Unexpected error")
        
        with pytest.raises(Exception) as exc_info:
            await service.get_rooms_with_lowest_avg_age()
        
        assert "Unexpected error" in str(exc_info.value)
        
        mock_age_analytics_service.get_rooms_with_lowest_avg_age.assert_called_once_with(5)