"""Tests for the Drill REST API client"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from drill_mcp.client import DrillClient, DrillQueryResult


class TestDrillClientInitialization:
    """Test DrillClient initialization"""

    def test_init_with_defaults(self):
        """Test initialization with default parameters"""
        with patch("drill_mcp.client.requests.Session"):
            client = DrillClient()
            assert client.base_url == "http://localhost:8047/api/v1"
            assert client.auth is None

    def test_init_with_custom_host_port(self):
        """Test initialization with custom host and port"""
        with patch("drill_mcp.client.requests.Session"):
            client = DrillClient(host="drill.example.com", port=9999)
            assert client.base_url == "http://drill.example.com:9999/api/v1"

    def test_init_with_credentials(self):
        """Test initialization with username and password"""
        with patch("drill_mcp.client.requests.Session"):
            client = DrillClient(username="user", password="pass")
            assert client.auth is not None


class TestQueryExecution:
    """Test query execution functionality"""

    def test_execute_query_success(self):
        """Test successful query execution"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "queryId": "query_123",
                "state": "COMPLETED",
                "columns": ["id", "name"],
                "rows": [{"id": 1, "name": "test"}],
            }
            mock_session.post.return_value = mock_response

            result = client.execute_query("SELECT * FROM table")

            assert result.query_id == "query_123"
            assert result.state == "COMPLETED"
            assert len(result.rows) == 1
            mock_session.post.assert_called_once()

    def test_execute_query_with_error(self):
        """Test query execution with error response"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "error": "Syntax error in query"
            }
            mock_session.post.return_value = mock_response

            with pytest.raises(ValueError, match="Query execution failed"):
                client.execute_query("SELECT * INVALID")

    def test_execute_query_request_error(self):
        """Test query execution with request error"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_session.post.side_effect = requests.RequestException("Connection failed")

            with pytest.raises(requests.RequestException):
                client.execute_query("SELECT * FROM table")

    def test_execute_query_with_timeout(self):
        """Test query execution with custom timeout"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "queryId": "query_123",
                "state": "COMPLETED",
                "columns": [],
                "rows": [],
            }
            mock_session.post.return_value = mock_response

            client.execute_query("SELECT 1", timeout=30)
            mock_session.post.assert_called_once()
            call_kwargs = mock_session.post.call_args.kwargs
            assert call_kwargs["timeout"] == 30


class TestQueryStatusAndCancellation:
    """Test query status and cancellation functionality"""

    def test_get_query_status(self):
        """Test getting query status"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "queryId": "query_123",
                "state": "RUNNING"
            }
            mock_session.get.return_value = mock_response

            status = client.get_query_status("query_123")

            assert status["queryId"] == "query_123"
            assert status["state"] == "RUNNING"

    def test_cancel_query(self):
        """Test cancelling a query"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_session.delete.return_value = mock_response

            result = client.cancel_query("query_123")

            assert result is True
            mock_session.delete.assert_called_once()


class TestStoragePluginManagement:
    """Test storage plugin management functionality"""

    def test_list_storage_plugins(self):
        """Test listing storage plugins"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "storage": [
                    {"name": "cp", "enabled": True},
                    {"name": "dfs", "enabled": True},
                ]
            }
            mock_session.get.return_value = mock_response

            plugins = client.list_storage_plugins()

            assert len(plugins) == 2
            assert plugins[0]["name"] == "cp"

    def test_get_storage_plugin(self):
        """Test getting a specific storage plugin"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "name": "cp",
                "config": {"type": "file"},
                "enabled": True,
            }
            mock_session.get.return_value = mock_response

            plugin = client.get_storage_plugin("cp")

            assert plugin["name"] == "cp"

    def test_create_storage_plugin(self):
        """Test creating a storage plugin"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "name": "new_plugin",
                "config": {"type": "file"},
                "enabled": True,
            }
            mock_session.put.return_value = mock_response

            result = client.create_storage_plugin("new_plugin", {"type": "file"})

            assert result["name"] == "new_plugin"
            mock_session.put.assert_called_once()

    def test_delete_storage_plugin(self):
        """Test deleting a storage plugin"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_session.delete.return_value = mock_response

            result = client.delete_storage_plugin("old_plugin")

            assert result is True

    def test_enable_storage_plugin(self):
        """Test enabling a storage plugin"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            # Mock get_storage_plugin
            get_response = MagicMock()
            get_response.json.return_value = {
                "name": "plugin",
                "config": {},
                "enabled": False,
            }

            # Mock put for update
            put_response = MagicMock()
            put_response.json.return_value = {
                "name": "plugin",
                "config": {},
                "enabled": True,
            }

            mock_session.get.return_value = get_response
            mock_session.put.return_value = put_response

            result = client.enable_storage_plugin("plugin")

            assert result["enabled"] is True

    def test_disable_storage_plugin(self):
        """Test disabling a storage plugin"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            # Mock get_storage_plugin
            get_response = MagicMock()
            get_response.json.return_value = {
                "name": "plugin",
                "config": {},
                "enabled": True,
            }

            # Mock put for update
            put_response = MagicMock()
            put_response.json.return_value = {
                "name": "plugin",
                "config": {},
                "enabled": False,
            }

            mock_session.get.return_value = get_response
            mock_session.put.return_value = put_response

            result = client.disable_storage_plugin("plugin")

            assert result["enabled"] is False


class TestMetadataQueries:
    """Test metadata query functionality"""

    def test_get_databases(self):
        """Test getting list of databases"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "queryId": "query_123",
                "state": "COMPLETED",
                "columns": ["SCHEMA_NAME"],
                "rows": [
                    {"SCHEMA_NAME": "cp"},
                    {"SCHEMA_NAME": "sys"},
                ],
            }
            mock_session.post.return_value = mock_response

            databases = client.get_databases()

            assert len(databases) == 2
            assert "cp" in databases

    def test_get_tables(self):
        """Test getting tables from a database"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "queryId": "query_123",
                "state": "COMPLETED",
                "columns": ["TABLE_NAME"],
                "rows": [
                    {"TABLE_NAME": "table1"},
                    {"TABLE_NAME": "table2"},
                ],
            }
            mock_session.post.return_value = mock_response

            tables = client.get_tables("mydb")

            assert len(tables) == 2
            assert "table1" in tables

    def test_get_table_schema(self):
        """Test getting table schema"""
        with patch("drill_mcp.client.requests.Session") as mock_session_class:
            mock_session = MagicMock()
            mock_session_class.return_value = mock_session
            client = DrillClient()
            client.session = mock_session

            mock_response = MagicMock()
            mock_response.json.return_value = {
                "queryId": "query_123",
                "state": "COMPLETED",
                "columns": ["COLUMN_NAME", "DATA_TYPE"],
                "rows": [
                    {"COLUMN_NAME": "id", "DATA_TYPE": "BIGINT"},
                    {"COLUMN_NAME": "name", "DATA_TYPE": "VARCHAR"},
                ],
            }
            mock_session.post.return_value = mock_response

            schema = client.get_table_schema("mydb", "mytable")

            assert schema["id"] == "BIGINT"
            assert schema["name"] == "VARCHAR"
