import pytest
from unittest.mock import AsyncMock
from app.analytics.services.student_count_service import StudentCountService
from app.analytics.interfaces.i_student_count_repository import IStudentCountRepository
from app.models.analytics import AnalyticsRoomStudentCount
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError


class TestStudentCountService:
    
    @pytest.fixture
    def mock_repository(self):
        return AsyncMock(spec=IStudentCountRepository)
    
    @pytest.fixture
    def service(self, mock_repository):
        return StudentCountService(mock_repository)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_student_count_success(self, service, mock_repository):
        mock_results = [
            AnalyticsRoomStudentCount(room_name='Room A', students_count=5),
            AnalyticsRoomStudentCount(room_name='Room B', students_count=3)
        ]
        mock_repository.get_rooms_with_student_count.return_value = mock_results
        
        result = await service.get_rooms_with_student_count()
        
        assert len(result) == 2
        assert result[0].room_name == 'Room A'
        assert result[0].students_count == 5
        assert result[1].room_name == 'Room B'
        assert result[1].students_count == 3
        
        mock_repository.get_rooms_with_student_count.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_student_count_empty_result(self, service, mock_repository):
        mock_repository.get_rooms_with_student_count.return_value = []
        
        result = await service.get_rooms_with_student_count()
        
        assert result == []
        mock_repository.get_rooms_with_student_count.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_student_count_repository_error(self, service, mock_repository):
        mock_repository.get_rooms_with_student_count.side_effect = AnalyticsQueryError(
            message="Database error",
            query_name="test_query",
            original_error=Exception("DB connection failed")
        )
        
        with pytest.raises(AnalyticsQueryError) as exc_info:
            await service.get_rooms_with_student_count()
        
        assert "Database error" in str(exc_info.value)
        assert exc_info.value.query_name == "test_query"
        
        mock_repository.get_rooms_with_student_count.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_student_count_general_exception(self, service, mock_repository):
        mock_repository.get_rooms_with_student_count.side_effect = Exception("Unexpected error")
        
        with pytest.raises(Exception) as exc_info:
            await service.get_rooms_with_student_count()
        
        assert "Unexpected error" in str(exc_info.value)
        
        mock_repository.get_rooms_with_student_count.assert_called_once()