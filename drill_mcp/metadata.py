"""Metadata gathering utilities for Apache Drill

This module provides functions for gathering metadata from Drill data sources
including database information, table structures, and column details.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from drill_mcp.client import DrillClient


@dataclass
class ColumnInfo:
    """Information about a table column"""
    name: str
    type: str
    nullable: bool = True
    precision: Optional[int] = None
    scale: Optional[int] = None


@dataclass
class TableInfo:
    """Information about a table"""
    name: str
    database: str
    columns: List[ColumnInfo]
    row_count: Optional[int] = None


@dataclass
class DatabaseInfo:
    """Information about a database/schema"""
    name: str
    tables: List[str]
    plugin_name: Optional[str] = None


class MetadataGatherer:
    """Utility class for gathering metadata from Drill"""

    def __init__(self, client: DrillClient) -> None:
        """Initialize metadata gatherer

        Args:
            client: DrillClient instance to use for queries
        """
        self.client = client

    def get_all_databases(self) -> List[DatabaseInfo]:
        """Get information about all databases

        Returns:
            List of DatabaseInfo objects

        Raises:
            Exception: If metadata gathering fails
        """
        try:
            databases = self.client.get_databases()
            db_infos = []
            for db_name in databases:
                try:
                    tables = self.client.get_tables(db_name)
                    db_infos.append(
                        DatabaseInfo(
                            name=db_name,
                            tables=tables,
                        )
                    )
                except Exception:
                    # Skip databases that can't be queried
                    pass
            return db_infos
        except Exception as e:
            raise Exception(f"Failed to get databases: {str(e)}")

    def get_database_info(self, database: str) -> DatabaseInfo:
        """Get information about a specific database

        Args:
            database: Database name

        Returns:
            DatabaseInfo object

        Raises:
            Exception: If metadata gathering fails
        """
        try:
            tables = self.client.get_tables(database)
            return DatabaseInfo(
                name=database,
                tables=tables,
            )
        except Exception as e:
            raise Exception(
                f"Failed to get info for database {database}: {str(e)}"
            )

    def get_table_info(self, database: str, table: str) -> TableInfo:
        """Get detailed information about a table

        Args:
            database: Database name
            table: Table name

        Returns:
            TableInfo object

        Raises:
            Exception: If metadata gathering fails
        """
        try:
            schema = self.client.get_table_schema(database, table)
            columns = [
                ColumnInfo(name=col_name, type=col_type)
                for col_name, col_type in schema.items()
            ]
            row_count = self._get_row_count(database, table)
            return TableInfo(
                name=table,
                database=database,
                columns=columns,
                row_count=row_count,
            )
        except Exception as e:
            raise Exception(
                f"Failed to get info for table {database}.{table}: {str(e)}"
            )

    def _get_row_count(self, database: str, table: str) -> Optional[int]:
        """Get row count for a table

        Args:
            database: Database name
            table: Table name

        Returns:
            Row count or None if unable to determine

        Raises:
            Exception: If row count query fails
        """
        try:
            result = self.client.execute_query(
                f"SELECT COUNT(*) as row_count FROM {database}.{table}"
            )
            if result.rows:
                return int(result.rows[0].get("row_count", 0))
            return None
        except Exception:
            # Return None if we can't get row count
            return None

    def search_tables(self, pattern: str) -> List[Dict[str, Any]]:
        """Search for tables matching a pattern

        Args:
            pattern: Table name pattern (SQL LIKE format)

        Returns:
            List of matching tables with their databases

        Raises:
            Exception: If search fails
        """
        try:
            databases = self.client.get_databases()
            matching_tables = []
            for db_name in databases:
                try:
                    tables = self.client.get_tables(db_name)
                    for table in tables:
                        if pattern.lower() in table.lower():
                            matching_tables.append(
                                {
                                    "database": db_name,
                                    "table": table,
                                }
                            )
                except Exception:
                    # Skip databases that can't be queried
                    pass
            return matching_tables
        except Exception as e:
            raise Exception(f"Failed to search tables: {str(e)}")

    def get_storage_plugin_info(self) -> List[Dict[str, Any]]:
        """Get information about all storage plugins

        Returns:
            List of storage plugin information

        Raises:
            Exception: If gathering fails
        """
        try:
            plugins = self.client.list_storage_plugins()
            return plugins
        except Exception as e:
            raise Exception(f"Failed to get storage plugin info: {str(e)}")

    def get_column_sample_data(
        self, database: str, table: str, limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get sample data from a table

        Args:
            database: Database name
            table: Table name
            limit: Number of rows to return

        Returns:
            List of sample rows

        Raises:
            Exception: If query fails
        """
        try:
            result = self.client.execute_query(
                f"SELECT * FROM {database}.{table} LIMIT {limit}"
            )
            return result.rows
        except Exception as e:
            raise Exception(
                f"Failed to get sample data from {database}.{table}: {str(e)}"
            )
