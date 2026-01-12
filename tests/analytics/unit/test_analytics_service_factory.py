import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from app.analytics.factories.analytics_service_factory import AnalyticsServiceFactory
from app.analytics.interfaces.i_query_provider import IQueryProvider
from app.database.interfaces.database_connection import IDatabaseConnection


class TestAnalyticsServiceFactory:
    
    @pytest.fixture
    def mock_connection(self):
        return AsyncMock(spec=IDatabaseConnection)
    
    @pytest.fixture
    def mock_query_provider(self):
        return AsyncMock(spec=IQueryProvider)
    
    @patch('app.analytics.factories.analytics_service_factory.QueryProviderFactory')
    @patch('app.analytics.factories.analytics_service_factory.StudentCountRepository')
    @patch('app.analytics.factories.analytics_service_factory.AgeAnalyticsRepository')
    @patch('app.analytics.factories.analytics_service_factory.SexAnalyticsRepository')
    @patch('app.analytics.factories.analytics_service_factory.StudentCountService')
    @patch('app.analytics.factories.analytics_service_factory.AgeAnalyticsService')
    @patch('app.analytics.factories.analytics_service_factory.SexAnalyticsService')
    @patch('app.analytics.factories.analytics_service_factory.AnalyticsService')
    def test_create_with_default_provider(
        self, 
        mock_analytics_service_class,
        mock_sex_service_class,
        mock_age_service_class,
        mock_student_service_class,
        mock_sex_repo_class,
        mock_age_repo_class,
        mock_student_repo_class,
        mock_query_provider_factory,
        mock_connection
    ):
        """Test creating analytics service with default query provider"""
        mock_query_provider = MagicMock()
        mock_query_provider_factory.create.return_value = mock_query_provider
        
        mock_student_repo = MagicMock()
        mock_age_repo = MagicMock()
        mock_sex_repo = MagicMock()
        mock_student_repo_class.return_value = mock_student_repo
        mock_age_repo_class.return_value = mock_age_repo
        mock_sex_repo_class.return_value = mock_sex_repo
        
        mock_student_service = MagicMock()
        mock_age_service = MagicMock()
        mock_sex_service = MagicMock()
        mock_student_service_class.return_value = mock_student_service
        mock_age_service_class.return_value = mock_age_service
        mock_sex_service_class.return_value = mock_sex_service
        
        mock_analytics_service = MagicMock()
        mock_analytics_service_class.return_value = mock_analytics_service

        result = AnalyticsServiceFactory.create(mock_connection)

        assert result == mock_analytics_service
        mock_query_provider_factory.create.assert_called_once_with("sql")
        mock_student_repo_class.assert_called_once_with(mock_connection, mock_query_provider)
        mock_age_repo_class.assert_called_once_with(mock_connection, mock_query_provider)
        mock_sex_repo_class.assert_called_once_with(mock_connection, mock_query_provider)
        mock_student_service_class.assert_called_once_with(mock_student_repo)
        mock_age_service_class.assert_called_once_with(mock_age_repo)
        mock_sex_service_class.assert_called_once_with(mock_sex_repo)
        mock_analytics_service_class.assert_called_once_with(
            student_count_service=mock_student_service,
            age_analytics_service=mock_age_service,
            sex_analytics_service=mock_sex_service
        )
    
    @patch('app.analytics.factories.analytics_service_factory.QueryProviderFactory')
    @patch('app.analytics.factories.analytics_service_factory.StudentCountRepository')
    @patch('app.analytics.factories.analytics_service_factory.AgeAnalyticsRepository')
    @patch('app.analytics.factories.analytics_service_factory.SexAnalyticsRepository')
    @patch('app.analytics.factories.analytics_service_factory.StudentCountService')
    @patch('app.analytics.factories.analytics_service_factory.AgeAnalyticsService')
    @patch('app.analytics.factories.analytics_service_factory.SexAnalyticsService')
    @patch('app.analytics.factories.analytics_service_factory.AnalyticsService')
    def test_create_with_custom_provider(
        self, 
        mock_analytics_service_class,
        mock_sex_service_class,
        mock_age_service_class,
        mock_student_service_class,
        mock_sex_repo_class,
        mock_age_repo_class,
        mock_student_repo_class,
        mock_query_provider_factory,
        mock_connection,
        mock_query_provider
    ):
        """Test creating analytics service with custom query provider"""
        mock_student_repo = MagicMock()
        mock_age_repo = MagicMock()
        mock_sex_repo = MagicMock()
        mock_student_repo_class.return_value = mock_student_repo
        mock_age_repo_class.return_value = mock_age_repo
        mock_sex_repo_class.return_value = mock_sex_repo
        
        mock_student_service = MagicMock()
        mock_age_service = MagicMock()
        mock_sex_service = MagicMock()
        mock_student_service_class.return_value = mock_student_service
        mock_age_service_class.return_value = mock_age_service
        mock_sex_service_class.return_value = mock_sex_service
        
        mock_analytics_service = MagicMock()
        mock_analytics_service_class.return_value = mock_analytics_service
        
        result = AnalyticsServiceFactory.create(
            connection=mock_connection,
            query_provider=mock_query_provider
        )
        
        assert result == mock_analytics_service
        mock_query_provider_factory.create.assert_not_called()
        mock_student_repo_class.assert_called_once_with(mock_connection, mock_query_provider)
        mock_age_repo_class.assert_called_once_with(mock_connection, mock_query_provider)
        mock_sex_repo_class.assert_called_once_with(mock_connection, mock_query_provider)
    
    @patch('app.analytics.factories.analytics_service_factory.QueryProviderFactory')
    def test_create_with_custom_sql_directory(
        self,
        mock_query_provider_factory,
        mock_connection
    ):
        """Test creating analytics service with custom SQL directory"""
        mock_query_provider = MagicMock()
        mock_query_provider_factory.create.return_value = mock_query_provider
        
        AnalyticsServiceFactory.create(
            connection=mock_connection,
            sql_directory="custom_sql"
        )
        
        mock_query_provider_factory.create.assert_called_once_with("custom_sql")
    
    @patch('app.analytics.factories.analytics_service_factory.QueryProviderFactory')
    def test_create_dependency_chain(
        self,
        mock_query_provider_factory,
        mock_connection
    ):
        """Test that all dependencies are created in correct order"""
        mock_query_provider = MagicMock()
        mock_query_provider_factory.create.return_value = mock_query_provider
        
        with patch('app.analytics.factories.analytics_service_factory.StudentCountRepository') as mock_student_repo_class, \
             patch('app.analytics.factories.analytics_service_factory.AgeAnalyticsRepository') as mock_age_repo_class, \
             patch('app.analytics.factories.analytics_service_factory.SexAnalyticsRepository') as mock_sex_repo_class, \
             patch('app.analytics.factories.analytics_service_factory.StudentCountService') as mock_student_service_class, \
             patch('app.analytics.factories.analytics_service_factory.AgeAnalyticsService') as mock_age_service_class, \
             patch('app.analytics.factories.analytics_service_factory.SexAnalyticsService') as mock_sex_service_class, \
             patch('app.analytics.factories.analytics_service_factory.AnalyticsService') as mock_analytics_service_class:
            
            mock_student_repo = MagicMock()
            mock_age_repo = MagicMock()
            mock_sex_repo = MagicMock()
            mock_student_repo_class.return_value = mock_student_repo
            mock_age_repo_class.return_value = mock_age_repo
            mock_sex_repo_class.return_value = mock_sex_repo
            
            mock_student_service = MagicMock()
            mock_age_service = MagicMock()
            mock_sex_service = MagicMock()
            mock_student_service_class.return_value = mock_student_service
            mock_age_service_class.return_value = mock_age_service
            mock_sex_service_class.return_value = mock_sex_service
            
            mock_analytics_service = MagicMock()
            mock_analytics_service_class.return_value = mock_analytics_service
            
            result = AnalyticsServiceFactory.create(mock_connection)
            
            assert result == mock_analytics_service
            
            assert mock_query_provider_factory.create.called
            assert mock_student_repo_class.called
            assert mock_age_repo_class.called
            assert mock_sex_repo_class.called
            assert mock_student_service_class.called
            assert mock_age_service_class.called
            assert mock_sex_service_class.called
            assert mock_analytics_service_class.called