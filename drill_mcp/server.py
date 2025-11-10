"""FastMCP Server for Apache Drill

This module implements the main MCP server that exposes Drill functionality
through MCP tools and resources.
"""

import json
import os
from typing import Any, Dict, Optional
from fastmcp import FastMCP
from drill_mcp.client import DrillClient
from drill_mcp.metadata import MetadataGatherer


def create_server() -> FastMCP:
    """Create and configure the Drill MCP server

    Returns:
        Configured FastMCP server instance
    """
    mcp = FastMCP("Apache Drill Server")

    # Get connection parameters from environment or use defaults
    drill_host = os.getenv("DRILL_HOST", "localhost")
    drill_port = int(os.getenv("DRILL_PORT", "8047"))
    drill_username = os.getenv("DRILL_USERNAME")
    drill_password = os.getenv("DRILL_PASSWORD")

    # Initialize client
    client = DrillClient(
        host=drill_host,
        port=drill_port,
        username=drill_username,
        password=drill_password,
    )
    metadata = MetadataGatherer(client)

    # ============== Query Tools ==============

    @mcp.tool
    def execute_query(query: str, timeout: Optional[int] = None) -> Dict[str, Any]:
        """Execute a SQL query against Apache Drill

        Args:
            query: SQL query to execute
            timeout: Optional query timeout in seconds

        Returns:
            Dictionary containing query results and metadata
        """
        try:
            result = client.execute_query(query, timeout=timeout)
            return {
                "success": True,
                "query_id": result.query_id,
                "state": result.state,
                "columns": result.columns,
                "row_count": len(result.rows),
                "rows": result.rows,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def get_query_status(query_id: str) -> Dict[str, Any]:
        """Get the status of a running query

        Args:
            query_id: The ID of the query to check

        Returns:
            Query status information
        """
        try:
            status = client.get_query_status(query_id)
            return {
                "success": True,
                "status": status,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def cancel_query(query_id: str) -> Dict[str, Any]:
        """Cancel a running query

        Args:
            query_id: The ID of the query to cancel

        Returns:
            Result of cancel operation
        """
        try:
            success = client.cancel_query(query_id)
            return {
                "success": success,
                "message": f"Query {query_id} cancelled successfully",
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    # ============== Storage Plugin Tools ==============

    @mcp.tool
    def list_storage_plugins() -> Dict[str, Any]:
        """List all storage plugins configured in Drill

        Returns:
            Dictionary containing list of storage plugins
        """
        try:
            plugins = client.list_storage_plugins()
            return {
                "success": True,
                "count": len(plugins),
                "plugins": plugins,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def get_storage_plugin(name: str) -> Dict[str, Any]:
        """Get configuration for a specific storage plugin

        Args:
            name: Name of the storage plugin

        Returns:
            Storage plugin configuration
        """
        try:
            config = client.get_storage_plugin(name)
            return {
                "success": True,
                "name": name,
                "config": config,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def create_storage_plugin(name: str, config: str) -> Dict[str, Any]:
        """Create or update a storage plugin

        Args:
            name: Name of the storage plugin
            config: JSON string containing the plugin configuration

        Returns:
            Updated storage plugin configuration
        """
        try:
            config_dict = json.loads(config)
            result = client.create_storage_plugin(name, config_dict)
            return {
                "success": True,
                "message": f"Storage plugin '{name}' created/updated successfully",
                "config": result,
            }
        except json.JSONDecodeError as e:
            return {
                "success": False,
                "error": f"Invalid JSON in config: {str(e)}",
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def delete_storage_plugin(name: str) -> Dict[str, Any]:
        """Delete a storage plugin

        Args:
            name: Name of the storage plugin to delete

        Returns:
            Result of delete operation
        """
        try:
            success = client.delete_storage_plugin(name)
            return {
                "success": success,
                "message": f"Storage plugin '{name}' deleted successfully",
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def enable_storage_plugin(name: str) -> Dict[str, Any]:
        """Enable a storage plugin

        Args:
            name: Name of the storage plugin to enable

        Returns:
            Updated storage plugin configuration
        """
        try:
            config = client.enable_storage_plugin(name)
            return {
                "success": True,
                "message": f"Storage plugin '{name}' enabled successfully",
                "config": config,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def disable_storage_plugin(name: str) -> Dict[str, Any]:
        """Disable a storage plugin

        Args:
            name: Name of the storage plugin to disable

        Returns:
            Updated storage plugin configuration
        """
        try:
            config = client.disable_storage_plugin(name)
            return {
                "success": True,
                "message": f"Storage plugin '{name}' disabled successfully",
                "config": config,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    # ============== Metadata Tools ==============

    @mcp.tool
    def list_databases() -> Dict[str, Any]:
        """List all available databases/schemas in Drill

        Returns:
            Dictionary containing list of databases
        """
        try:
            db_infos = metadata.get_all_databases()
            databases = [
                {
                    "name": db.name,
                    "table_count": len(db.tables),
                    "tables": db.tables,
                }
                for db in db_infos
            ]
            return {
                "success": True,
                "count": len(databases),
                "databases": databases,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def list_tables(database: str) -> Dict[str, Any]:
        """List all tables in a database

        Args:
            database: Database/schema name

        Returns:
            Dictionary containing list of tables
        """
        try:
            db_info = metadata.get_database_info(database)
            return {
                "success": True,
                "database": database,
                "count": len(db_info.tables),
                "tables": db_info.tables,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def get_table_schema(database: str, table: str) -> Dict[str, Any]:
        """Get the schema (columns and types) for a table

        Args:
            database: Database/schema name
            table: Table name

        Returns:
            Dictionary containing table schema information
        """
        try:
            table_info = metadata.get_table_info(database, table)
            columns = [
                {
                    "name": col.name,
                    "type": col.type,
                    "nullable": col.nullable,
                }
                for col in table_info.columns
            ]
            return {
                "success": True,
                "database": database,
                "table": table,
                "column_count": len(columns),
                "row_count": table_info.row_count,
                "columns": columns,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def get_table_sample_data(
        database: str, table: str, limit: int = 5
    ) -> Dict[str, Any]:
        """Get sample data from a table

        Args:
            database: Database/schema name
            table: Table name
            limit: Number of rows to return (default: 5)

        Returns:
            Dictionary containing sample data
        """
        try:
            rows = metadata.get_column_sample_data(database, table, limit)
            return {
                "success": True,
                "database": database,
                "table": table,
                "row_count": len(rows),
                "rows": rows,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def search_tables(pattern: str) -> Dict[str, Any]:
        """Search for tables matching a name pattern

        Args:
            pattern: Table name pattern to search for

        Returns:
            Dictionary containing matching tables
        """
        try:
            matches = metadata.search_tables(pattern)
            return {
                "success": True,
                "pattern": pattern,
                "count": len(matches),
                "matches": matches,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    @mcp.tool
    def get_storage_plugin_info() -> Dict[str, Any]:
        """Get detailed information about all storage plugins

        Returns:
            Dictionary containing storage plugin information
        """
        try:
            plugins = metadata.get_storage_plugin_info()
            return {
                "success": True,
                "count": len(plugins),
                "plugins": plugins,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    # ============== Health Check ==============

    @mcp.tool
    def health_check() -> Dict[str, Any]:
        """Check the health status of the Drill server

        Returns:
            Dictionary containing health status
        """
        try:
            # Try to list storage plugins as a simple health check
            plugins = client.list_storage_plugins()
            return {
                "success": True,
                "status": "healthy",
                "message": "Drill server is responding",
                "storage_plugins_count": len(plugins),
            }
        except Exception as e:
            return {
                "success": False,
                "status": "unhealthy",
                "error": str(e),
            }

    return mcp


def main() -> None:
    """Main entry point for the MCP server"""
    mcp = create_server()
    mcp.run()


if __name__ == "__main__":
    main()
