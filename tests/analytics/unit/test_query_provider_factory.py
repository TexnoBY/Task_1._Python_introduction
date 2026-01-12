import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
from app.analytics.factories.query_provider_factory import QueryProviderFactory
from app.analytics.query_providers.file_based_query_provider import FileBasedQueryProvider


class TestQueryProviderFactory:
    
    @patch('app.analytics.factories.query_provider_factory.FileBasedQueryProvider')
    def test_create_file_based_success(self, mock_provider_class):
        """Test successful creation of file-based query provider"""
        mock_provider = MagicMock()
        mock_provider_class.return_value = mock_provider
        sql_directory = "test_sql_dir"
        
        result = QueryProviderFactory.create_file_based(sql_directory)
        
        assert result == mock_provider
        mock_provider_class.assert_called_once_with(sql_directory)
    
    @patch('app.analytics.factories.query_provider_factory.FileBasedQueryProvider')
    def test_create_default_success(self, mock_provider_class):
        """Test successful creation of default query provider"""
        mock_provider = MagicMock()
        mock_provider_class.return_value = mock_provider
        sql_directory = "default_sql_dir"
        
        result = QueryProviderFactory.create(sql_directory)
        
        assert result == mock_provider
        mock_provider_class.assert_called_once_with(sql_directory)
    
    @patch('app.analytics.factories.query_provider_factory.FileBasedQueryProvider')
    def test_create_different_directories(self, mock_provider_class):
        """Test creation with different SQL directories"""
        mock_provider = MagicMock()
        mock_provider_class.return_value = mock_provider
        
        result1 = QueryProviderFactory.create("dir1")
        result2 = QueryProviderFactory.create("dir2")
        
        mock_provider_class.assert_any_call("dir1")
        mock_provider_class.assert_any_call("dir2")
        assert mock_provider_class.call_count == 2
    
    @patch('app.analytics.factories.query_provider_factory.FileBasedQueryProvider')
    def test_create_with_path_object(self, mock_provider_class):
        """Test creation with Path object"""
        mock_provider = MagicMock()
        mock_provider_class.return_value = mock_provider
        sql_path = "/test/sql"
        
        result = QueryProviderFactory.create(sql_path)
        
        assert result == mock_provider
        mock_provider_class.assert_called_once_with(sql_path)