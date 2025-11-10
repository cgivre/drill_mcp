"""Tests for metadata gathering utilities"""

import pytest
from unittest.mock import MagicMock
from drill_mcp.metadata import (
    MetadataGatherer,
    ColumnInfo,
    TableInfo,
    DatabaseInfo,
)


class TestMetadataGatherer:
    """Test MetadataGatherer class"""

    def test_get_all_databases(self, metadata_gatherer):
        """Test getting all databases"""
        mock_client = metadata_gatherer.client

        # Setup mock responses
        mock_client.get_databases.return_value = ["db1", "db2"]
        mock_client.get_tables.side_effect = [
            ["table1", "table2"],
            ["table3"],
        ]

        databases = metadata_gatherer.get_all_databases()

        assert len(databases) == 2
        assert databases[0].name == "db1"
        assert len(databases[0].tables) == 2

    def test_get_all_databases_skip_unavailable(self, metadata_gatherer):
        """Test that unavailable databases are skipped"""
        mock_client = metadata_gatherer.client

        # Setup mock responses
        mock_client.get_databases.return_value = ["db1", "db2"]
        mock_client.get_tables.side_effect = [
            ["table1"],
            Exception("Database not accessible"),
        ]

        databases = metadata_gatherer.get_all_databases()

        # Should only return successful database
        assert len(databases) == 1
        assert databases[0].name == "db1"

    def test_get_database_info(self, metadata_gatherer):
        """Test getting database info"""
        mock_client = metadata_gatherer.client
        mock_client.get_tables.return_value = ["table1", "table2"]

        db_info = metadata_gatherer.get_database_info("mydb")

        assert db_info.name == "mydb"
        assert len(db_info.tables) == 2

    def test_get_table_info(self, metadata_gatherer):
        """Test getting table info"""
        mock_client = metadata_gatherer.client
        mock_client.get_table_schema.return_value = {
            "id": "BIGINT",
            "name": "VARCHAR",
        }
        mock_client.execute_query.return_value = MagicMock(
            rows=[{"row_count": 100}]
        )

        table_info = metadata_gatherer.get_table_info("mydb", "mytable")

        assert table_info.name == "mytable"
        assert table_info.database == "mydb"
        assert len(table_info.columns) == 2
        assert table_info.row_count == 100

    def test_get_table_info_no_row_count(self, metadata_gatherer):
        """Test getting table info when row count fails"""
        mock_client = metadata_gatherer.client
        mock_client.get_table_schema.return_value = {"id": "BIGINT"}
        mock_client.execute_query.side_effect = Exception("Query failed")

        table_info = metadata_gatherer.get_table_info("mydb", "mytable")

        assert table_info.row_count is None

    def test_search_tables(self, metadata_gatherer):
        """Test searching for tables"""
        mock_client = metadata_gatherer.client
        mock_client.get_databases.return_value = ["db1", "db2"]
        mock_client.get_tables.side_effect = [
            ["user_table", "user_profile"],
            ["other_table"],
        ]

        matches = metadata_gatherer.search_tables("user")

        assert len(matches) == 2
        assert matches[0]["table"] == "user_table"
        assert matches[1]["table"] == "user_profile"

    def test_search_tables_case_insensitive(self, metadata_gatherer):
        """Test that table search is case insensitive"""
        mock_client = metadata_gatherer.client
        mock_client.get_databases.return_value = ["db1"]
        mock_client.get_tables.return_value = ["UserTable", "OrderTable"]

        matches = metadata_gatherer.search_tables("USER")

        assert len(matches) == 1
        assert matches[0]["table"] == "UserTable"

    def test_search_tables_skip_unavailable(self, metadata_gatherer):
        """Test that search skips unavailable databases"""
        mock_client = metadata_gatherer.client
        mock_client.get_databases.return_value = ["db1", "db2"]
        mock_client.get_tables.side_effect = [
            ["user_table"],
            Exception("Database unavailable"),
        ]

        matches = metadata_gatherer.search_tables("user")

        # Should only search available databases
        assert len(matches) == 1

    def test_get_storage_plugin_info(self, metadata_gatherer):
        """Test getting storage plugin info"""
        mock_client = metadata_gatherer.client
        mock_client.list_storage_plugins.return_value = [
            {"name": "cp", "enabled": True},
            {"name": "dfs", "enabled": True},
        ]

        plugins = metadata_gatherer.get_storage_plugin_info()

        assert len(plugins) == 2
        assert plugins[0]["name"] == "cp"

    def test_get_column_sample_data(self, metadata_gatherer):
        """Test getting sample data from a table"""
        mock_client = metadata_gatherer.client
        sample_rows = [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"},
        ]
        mock_client.execute_query.return_value = MagicMock(rows=sample_rows)

        data = metadata_gatherer.get_column_sample_data("mydb", "mytable", limit=2)

        assert len(data) == 2
        assert data[0]["name"] == "Alice"
        # Verify query was called with correct limit
        call_args = mock_client.execute_query.call_args
        assert "LIMIT 2" in call_args[0][0]

    def test_get_column_sample_data_default_limit(self, metadata_gatherer):
        """Test that default limit is 5"""
        mock_client = metadata_gatherer.client
        mock_client.execute_query.return_value = MagicMock(rows=[])

        metadata_gatherer.get_column_sample_data("mydb", "mytable")

        # Verify query includes LIMIT 5
        call_args = mock_client.execute_query.call_args
        assert "LIMIT 5" in call_args[0][0]


class TestColumnInfo:
    """Test ColumnInfo dataclass"""

    def test_column_info_creation(self):
        """Test creating ColumnInfo"""
        col = ColumnInfo(name="id", type="BIGINT", nullable=False)
        assert col.name == "id"
        assert col.type == "BIGINT"
        assert col.nullable is False

    def test_column_info_defaults(self):
        """Test ColumnInfo default values"""
        col = ColumnInfo(name="name", type="VARCHAR")
        assert col.nullable is True
        assert col.precision is None
        assert col.scale is None


class TestTableInfo:
    """Test TableInfo dataclass"""

    def test_table_info_creation(self):
        """Test creating TableInfo"""
        cols = [
            ColumnInfo(name="id", type="BIGINT"),
            ColumnInfo(name="name", type="VARCHAR"),
        ]
        table = TableInfo(
            name="users",
            database="mydb",
            columns=cols,
            row_count=100,
        )
        assert table.name == "users"
        assert table.database == "mydb"
        assert len(table.columns) == 2

    def test_table_info_without_row_count(self):
        """Test TableInfo without row count"""
        table = TableInfo(
            name="users",
            database="mydb",
            columns=[],
        )
        assert table.row_count is None


class TestDatabaseInfo:
    """Test DatabaseInfo dataclass"""

    def test_database_info_creation(self):
        """Test creating DatabaseInfo"""
        db = DatabaseInfo(
            name="mydb",
            tables=["table1", "table2"],
            plugin_name="dfs",
        )
        assert db.name == "mydb"
        assert len(db.tables) == 2
        assert db.plugin_name == "dfs"

    def test_database_info_without_plugin(self):
        """Test DatabaseInfo without plugin name"""
        db = DatabaseInfo(
            name="mydb",
            tables=["table1"],
        )
        assert db.plugin_name is None
