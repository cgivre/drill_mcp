"""Tests for the MCP server"""

import pytest
import json
from unittest.mock import MagicMock, patch
from drill_mcp.server import create_server


@pytest.fixture
def mcp_server():
    """Create MCP server with mocked drill client"""
    with patch("drill_mcp.server.DrillClient"), \
         patch("drill_mcp.server.MetadataGatherer"):
        server = create_server()
        # Mock the tools' underlying client/metadata
        server._tools = {}
        yield server


class TestServerCreation:
    """Test MCP server creation"""

    def test_server_created_successfully(self):
        """Test that server is created without errors"""
        with patch("drill_mcp.server.DrillClient"), \
             patch("drill_mcp.server.MetadataGatherer"):
            server = create_server()
            assert server is not None
            assert server.name == "Apache Drill Server"

    def test_server_uses_env_variables(self):
        """Test that server reads environment variables"""
        with patch.dict(
            "os.environ",
            {
                "DRILL_HOST": "drill.example.com",
                "DRILL_PORT": "9999",
                "DRILL_USERNAME": "testuser",
                "DRILL_PASSWORD": "testpass",
            },
        ), patch("drill_mcp.server.DrillClient") as mock_client_class:
            create_server()
            # Verify DrillClient was called with correct arguments
            mock_client_class.assert_called_once()
            call_kwargs = mock_client_class.call_args.kwargs
            assert call_kwargs["host"] == "drill.example.com"
            assert call_kwargs["port"] == 9999
            assert call_kwargs["username"] == "testuser"
            assert call_kwargs["password"] == "testpass"


class TestQueryTools:
    """Test query-related MCP tools"""

    def test_execute_query_tool_success(self):
        """Test execute_query tool with successful query"""
        with patch("drill_mcp.server.DrillClient") as mock_client_class, \
             patch("drill_mcp.server.MetadataGatherer"):
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client

            # Mock successful query result
            mock_result = MagicMock()
            mock_result.query_id = "query_123"
            mock_result.state = "COMPLETED"
            mock_result.columns = ["id", "name"]
            mock_result.rows = [{"id": 1, "name": "test"}]
            mock_client.execute_query.return_value = mock_result

            server = create_server()
            # Get the execute_query tool and call it
            result = None
            for tool in server._mcp_tools:
                if tool.name == "execute_query":
                    result = tool.fn(query="SELECT * FROM table")
                    break

            assert result["success"] is True
            assert result["query_id"] == "query_123"
            assert result["row_count"] == 1

    def test_execute_query_tool_failure(self):
        """Test execute_query tool with query failure"""
        with patch("drill_mcp.server.DrillClient") as mock_client_class, \
             patch("drill_mcp.server.MetadataGatherer"):
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client
            mock_client.execute_query.side_effect = Exception("Query failed")

            server = create_server()
            result = None
            for tool in server._mcp_tools:
                if tool.name == "execute_query":
                    result = tool.fn(query="INVALID QUERY")
                    break

            assert result["success"] is False
            assert "error" in result

    def test_health_check_tool(self):
        """Test health_check tool"""
        with patch("drill_mcp.server.DrillClient") as mock_client_class, \
             patch("drill_mcp.server.MetadataGatherer"):
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client
            mock_client.list_storage_plugins.return_value = [
                {"name": "cp", "enabled": True}
            ]

            server = create_server()
            result = None
            for tool in server._mcp_tools:
                if tool.name == "health_check":
                    result = tool.fn()
                    break

            assert result["success"] is True
            assert result["status"] == "healthy"
            assert result["storage_plugins_count"] == 1


class TestStoragePluginTools:
    """Test storage plugin-related MCP tools"""

    def test_list_storage_plugins_tool(self):
        """Test list_storage_plugins tool"""
        with patch("drill_mcp.server.DrillClient") as mock_client_class, \
             patch("drill_mcp.server.MetadataGatherer"):
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client
            mock_client.list_storage_plugins.return_value = [
                {"name": "cp", "enabled": True},
                {"name": "dfs", "enabled": True},
            ]

            server = create_server()
            result = None
            for tool in server._mcp_tools:
                if tool.name == "list_storage_plugins":
                    result = tool.fn()
                    break

            assert result["success"] is True
            assert result["count"] == 2

    def test_create_storage_plugin_tool_success(self):
        """Test create_storage_plugin tool with valid JSON"""
        with patch("drill_mcp.server.DrillClient") as mock_client_class, \
             patch("drill_mcp.server.MetadataGatherer"):
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client
            config_dict = {"type": "file", "location": "/data"}
            mock_client.create_storage_plugin.return_value = config_dict

            server = create_server()
            result = None
            config_json = json.dumps(config_dict)
            for tool in server._mcp_tools:
                if tool.name == "create_storage_plugin":
                    result = tool.fn(name="newplugin", config=config_json)
                    break

            assert result["success"] is True
            assert "created/updated successfully" in result["message"]

    def test_create_storage_plugin_tool_invalid_json(self):
        """Test create_storage_plugin tool with invalid JSON"""
        with patch("drill_mcp.server.DrillClient") as mock_client_class, \
             patch("drill_mcp.server.MetadataGatherer"):
            mock_client_class.return_value = MagicMock()

            server = create_server()
            result = None
            for tool in server._mcp_tools:
                if tool.name == "create_storage_plugin":
                    result = tool.fn(name="plugin", config="invalid json")
                    break

            assert result["success"] is False
            assert "Invalid JSON" in result["error"]

    def test_enable_disable_plugin_tools(self):
        """Test enable and disable storage plugin tools"""
        with patch("drill_mcp.server.DrillClient") as mock_client_class, \
             patch("drill_mcp.server.MetadataGatherer"):
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client

            # Mock enable response
            mock_client.enable_storage_plugin.return_value = {
                "name": "plugin",
                "enabled": True,
            }
            mock_client.disable_storage_plugin.return_value = {
                "name": "plugin",
                "enabled": False,
            }

            server = create_server()

            # Test enable
            enable_result = None
            for tool in server._mcp_tools:
                if tool.name == "enable_storage_plugin":
                    enable_result = tool.fn(name="plugin")
                    break
            assert enable_result["success"] is True

            # Test disable
            disable_result = None
            for tool in server._mcp_tools:
                if tool.name == "disable_storage_plugin":
                    disable_result = tool.fn(name="plugin")
                    break
            assert disable_result["success"] is True


class TestMetadataTools:
    """Test metadata-related MCP tools"""

    def test_list_databases_tool(self):
        """Test list_databases tool"""
        with patch("drill_mcp.server.DrillClient") as mock_client_class, \
             patch("drill_mcp.server.MetadataGatherer") as mock_metadata_class:
            mock_metadata = MagicMock()
            mock_metadata_class.return_value = mock_metadata

            from drill_mcp.metadata import DatabaseInfo
            mock_metadata.get_all_databases.return_value = [
                DatabaseInfo(name="db1", tables=["table1"]),
                DatabaseInfo(name="db2", tables=["table2", "table3"]),
            ]

            server = create_server()
            result = None
            for tool in server._mcp_tools:
                if tool.name == "list_databases":
                    result = tool.fn()
                    break

            assert result["success"] is True
            assert result["count"] == 2
            assert result["databases"][0]["name"] == "db1"

    def test_get_table_schema_tool(self):
        """Test get_table_schema tool"""
        with patch("drill_mcp.server.DrillClient"), \
             patch("drill_mcp.server.MetadataGatherer") as mock_metadata_class:
            mock_metadata = MagicMock()
            mock_metadata_class.return_value = mock_metadata

            from drill_mcp.metadata import TableInfo, ColumnInfo
            mock_metadata.get_table_info.return_value = TableInfo(
                name="users",
                database="mydb",
                columns=[
                    ColumnInfo(name="id", type="BIGINT"),
                    ColumnInfo(name="name", type="VARCHAR"),
                ],
                row_count=100,
            )

            server = create_server()
            result = None
            for tool in server._mcp_tools:
                if tool.name == "get_table_schema":
                    result = tool.fn(database="mydb", table="users")
                    break

            assert result["success"] is True
            assert result["column_count"] == 2
            assert result["row_count"] == 100

    def test_search_tables_tool(self):
        """Test search_tables tool"""
        with patch("drill_mcp.server.DrillClient"), \
             patch("drill_mcp.server.MetadataGatherer") as mock_metadata_class:
            mock_metadata = MagicMock()
            mock_metadata_class.return_value = mock_metadata
            mock_metadata.search_tables.return_value = [
                {"database": "db1", "table": "user_table"},
                {"database": "db1", "table": "user_profile"},
            ]

            server = create_server()
            result = None
            for tool in server._mcp_tools:
                if tool.name == "search_tables":
                    result = tool.fn(pattern="user")
                    break

            assert result["success"] is True
            assert result["count"] == 2

    def test_get_table_sample_data_tool(self):
        """Test get_table_sample_data tool"""
        with patch("drill_mcp.server.DrillClient"), \
             patch("drill_mcp.server.MetadataGatherer") as mock_metadata_class:
            mock_metadata = MagicMock()
            mock_metadata_class.return_value = mock_metadata
            mock_metadata.get_column_sample_data.return_value = [
                {"id": 1, "name": "Alice"},
                {"id": 2, "name": "Bob"},
            ]

            server = create_server()
            result = None
            for tool in server._mcp_tools:
                if tool.name == "get_table_sample_data":
                    result = tool.fn(database="mydb", table="users", limit=5)
                    break

            assert result["success"] is True
            assert result["row_count"] == 2
