"""Apache Drill REST API Client

This module provides a wrapper around the Apache Drill REST API for executing
queries, managing storage plugins, and gathering metadata.
"""

from typing import Any, Dict, List, Optional
import requests
from requests.auth import HTTPBasicAuth
from pydantic import BaseModel, Field


class DrillQueryResult(BaseModel):
    """Model for Drill query results"""
    query_id: str = Field(..., alias="queryId")
    state: str
    columns: List[str] = Field(default_factory=list)
    rows: List[Dict[str, Any]] = Field(default_factory=list)
    error: Optional[str] = None

    class Config:
        populate_by_name = True


class StoragePlugin(BaseModel):
    """Model for a Drill storage plugin"""
    name: str
    config: Dict[str, Any]
    enabled: bool = True


class DrillClient:
    """Client for interacting with Apache Drill REST API"""

    def __init__(
        self,
        host: str = "localhost",
        port: int = 8047,
        username: Optional[str] = None,
        password: Optional[str] = None,
    ) -> None:
        """Initialize Drill client

        Args:
            host: Drill server hostname (default: localhost)
            port: Drill server port (default: 8047)
            username: Optional username for basic auth
            password: Optional password for basic auth
        """
        self.base_url = f"http://{host}:{port}/api/v1"
        self.auth = (
            HTTPBasicAuth(username, password) if username and password else None
        )
        self.session = requests.Session()
        if self.auth:
            self.session.auth = self.auth

    def execute_query(
        self,
        query: str,
        timeout: Optional[int] = None,
    ) -> DrillQueryResult:
        """Execute a SQL query against Drill

        Args:
            query: SQL query to execute
            timeout: Optional timeout in seconds

        Returns:
            DrillQueryResult containing query results

        Raises:
            requests.RequestException: If the request fails
            ValueError: If the query execution fails
        """
        payload = {
            "queryType": "SQL",
            "query": query,
        }

        try:
            response = self.session.post(
                f"{self.base_url}/query",
                json=payload,
                timeout=timeout,
            )
            response.raise_for_status()
            data = response.json()

            if "error" in data:
                raise ValueError(f"Query execution failed: {data['error']}")

            return DrillQueryResult(**data)
        except requests.RequestException as e:
            raise requests.RequestException(f"Drill API request failed: {str(e)}")

    def get_query_status(self, query_id: str) -> Dict[str, Any]:
        """Get the status of a running query

        Args:
            query_id: The query ID to check

        Returns:
            Dictionary containing query status information

        Raises:
            requests.RequestException: If the request fails
        """
        try:
            response = self.session.get(
                f"{self.base_url}/query/{query_id}",
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise requests.RequestException(
                f"Failed to get query status: {str(e)}"
            )

    def cancel_query(self, query_id: str) -> bool:
        """Cancel a running query

        Args:
            query_id: The query ID to cancel

        Returns:
            True if cancellation was successful

        Raises:
            requests.RequestException: If the request fails
        """
        try:
            response = self.session.delete(
                f"{self.base_url}/query/{query_id}",
            )
            response.raise_for_status()
            return True
        except requests.RequestException as e:
            raise requests.RequestException(f"Failed to cancel query: {str(e)}")

    def list_storage_plugins(self) -> List[Dict[str, Any]]:
        """List all storage plugins

        Returns:
            List of storage plugin configurations

        Raises:
            requests.RequestException: If the request fails
        """
        try:
            response = self.session.get(
                f"{self.base_url}/storage",
            )
            response.raise_for_status()
            data = response.json()
            return data.get("storage", [])
        except requests.RequestException as e:
            raise requests.RequestException(
                f"Failed to list storage plugins: {str(e)}"
            )

    def get_storage_plugin(self, name: str) -> Dict[str, Any]:
        """Get configuration for a specific storage plugin

        Args:
            name: Name of the storage plugin

        Returns:
            Storage plugin configuration

        Raises:
            requests.RequestException: If the request fails
        """
        try:
            response = self.session.get(
                f"{self.base_url}/storage/{name}",
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise requests.RequestException(
                f"Failed to get storage plugin {name}: {str(e)}"
            )

    def create_storage_plugin(
        self,
        name: str,
        config: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Create or update a storage plugin

        Args:
            name: Name of the storage plugin
            config: Storage plugin configuration

        Returns:
            Updated storage plugin configuration

        Raises:
            requests.RequestException: If the request fails
        """
        try:
            response = self.session.put(
                f"{self.base_url}/storage/{name}",
                json=config,
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise requests.RequestException(
                f"Failed to create/update storage plugin {name}: {str(e)}"
            )

    def delete_storage_plugin(self, name: str) -> bool:
        """Delete a storage plugin

        Args:
            name: Name of the storage plugin to delete

        Returns:
            True if deletion was successful

        Raises:
            requests.RequestException: If the request fails
        """
        try:
            response = self.session.delete(
                f"{self.base_url}/storage/{name}",
            )
            response.raise_for_status()
            return True
        except requests.RequestException as e:
            raise requests.RequestException(
                f"Failed to delete storage plugin {name}: {str(e)}"
            )

    def enable_storage_plugin(self, name: str) -> Dict[str, Any]:
        """Enable a storage plugin

        Args:
            name: Name of the storage plugin to enable

        Returns:
            Updated storage plugin configuration

        Raises:
            requests.RequestException: If the request fails
        """
        try:
            plugin_config = self.get_storage_plugin(name)
            plugin_config["enabled"] = True
            response = self.session.put(
                f"{self.base_url}/storage/{name}",
                json=plugin_config,
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise requests.RequestException(
                f"Failed to enable storage plugin {name}: {str(e)}"
            )

    def disable_storage_plugin(self, name: str) -> Dict[str, Any]:
        """Disable a storage plugin

        Args:
            name: Name of the storage plugin to disable

        Returns:
            Updated storage plugin configuration

        Raises:
            requests.RequestException: If the request fails
        """
        try:
            plugin_config = self.get_storage_plugin(name)
            plugin_config["enabled"] = False
            response = self.session.put(
                f"{self.base_url}/storage/{name}",
                json=plugin_config,
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise requests.RequestException(
                f"Failed to disable storage plugin {name}: {str(e)}"
            )

    def get_databases(self) -> List[str]:
        """Get list of available databases/schemas

        Returns:
            List of database names

        Raises:
            requests.RequestException: If the query fails
        """
        try:
            result = self.execute_query("SHOW DATABASES")
            return [row.get("SCHEMA_NAME", "") for row in result.rows]
        except (requests.RequestException, ValueError) as e:
            raise requests.RequestException(
                f"Failed to get databases: {str(e)}"
            )

    def get_tables(self, database: str) -> List[str]:
        """Get list of tables in a database

        Args:
            database: Database/schema name

        Returns:
            List of table names

        Raises:
            requests.RequestException: If the query fails
        """
        try:
            result = self.execute_query(f"SHOW TABLES IN {database}")
            return [row.get("TABLE_NAME", "") for row in result.rows]
        except (requests.RequestException, ValueError) as e:
            raise requests.RequestException(
                f"Failed to get tables for {database}: {str(e)}"
            )

    def get_table_schema(self, database: str, table: str) -> Dict[str, str]:
        """Get schema information for a table

        Args:
            database: Database/schema name
            table: Table name

        Returns:
            Dictionary mapping column names to column types

        Raises:
            requests.RequestException: If the query fails
        """
        try:
            result = self.execute_query(f"DESCRIBE {database}.{table}")
            schema = {}
            for row in result.rows:
                col_name = row.get("COLUMN_NAME", "")
                col_type = row.get("DATA_TYPE", "")
                schema[col_name] = col_type
            return schema
        except (requests.RequestException, ValueError) as e:
            raise requests.RequestException(
                f"Failed to get schema for {database}.{table}: {str(e)}"
            )

    def close(self) -> None:
        """Close the client session"""
        self.session.close()
