import pytest
from unittest.mock import AsyncMock
from app.analytics.repositories.student_count_repository import StudentCountRepository
from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.models.analytics import AnalyticsRoomStudentCount
from app.Exceptions.AnalyticsQueryError import AnalyticsQueryError


class TestStudentCountRepository:
    
    @pytest.fixture
    def mock_connection(self):
        return AsyncMock()
    
    @pytest.fixture
    def mock_query_provider(self):
        return AsyncMock(spec=IQueryProvider)
    
    @pytest.fixture
    def repository(self, mock_connection, mock_query_provider):
        return StudentCountRepository(mock_connection, mock_query_provider)
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_student_count_success(self, repository, mock_query_provider):
        mock_results = [
            ('Room A', 5),
            ('Room B', 3),
            ('Room C', 7)
        ]
        mock_query_provider.execute_query.return_value = mock_results
        
        result = await repository.get_rooms_with_student_count()
        
        assert len(result) == 3
        assert result[0].room_name == 'Room A'
        assert result[0].students_count == 5
        assert result[1].room_name == 'Room B'
        assert result[1].students_count == 3
        assert result[2].room_name == 'Room C'
        assert result[2].students_count == 7
        
        mock_query_provider.execute_query.assert_called_once_with(
            'rooms_with_student_count', 
            repository.connection
        )
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_student_count_empty_result(self, repository, mock_query_provider):
        mock_query_provider.execute_query.return_value = []
        
        result = await repository.get_rooms_with_student_count()
        
        assert result == []
        mock_query_provider.execute_query.assert_called_once_with(
            'rooms_with_student_count', 
            repository.connection
        )
    
    @pytest.mark.asyncio
    async def test_get_rooms_with_student_count_query_error(self, repository, mock_query_provider):
        mock_query_provider.execute_query.side_effect = Exception("Database error")
        
        with pytest.raises(AnalyticsQueryError) as exc_info:
            await repository.get_rooms_with_student_count()
        
        assert "Failed to execute query: Database error" in str(exc_info.value)
        assert exc_info.value.query_name == "get_rooms_with_student_count"
        assert isinstance(exc_info.value.original_error, Exception)
        
        mock_query_provider.execute_query.assert_called_once_with(
            'rooms_with_student_count', 
            repository.connection
        )