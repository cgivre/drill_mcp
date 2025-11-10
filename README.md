# Drill MCP Server

A robust, production-ready Model Context Protocol (MCP) server for Apache Drill. This server enables seamless integration between Claude and Apache Drill, providing comprehensive tools for query execution, storage plugin management, and metadata discovery.

## Features

### Query Execution
- Execute SQL queries against Apache Drill
- Query status monitoring
- Query cancellation
- Configurable timeouts

### Storage Plugin Management
- List all configured storage plugins
- Get storage plugin configuration
- Create/update storage plugins
- Delete storage plugins
- Enable/disable storage plugins

### Metadata Discovery
- List all databases/schemas
- List tables in a database
- Get detailed table schemas with column information
- Retrieve sample data from tables
- Search tables by name pattern
- Get storage plugin information

### Health Monitoring
- Health check endpoint for server status verification

## Installation

### Prerequisites
- Python 3.10 or later
- Apache Drill server running and accessible
- pip or pip3

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/drill-mcp.git
cd drill-mcp
```

2. Install the package in development mode:
```bash
pip install -e ".[dev]"
```

Or for a production installation:
```bash
pip install .
```

## Configuration

### Environment Variables

Configure the Drill connection using environment variables:

```bash
# Drill server connection
export DRILL_HOST=localhost        # Default: localhost
export DRILL_PORT=8047             # Default: 8047
export DRILL_USERNAME=your_user    # Optional: username for authentication
export DRILL_PASSWORD=your_pass    # Optional: password for authentication
```

### Using with Claude Code

To use this MCP server with Claude Code, add it to your Claude Code configuration:

1. Get the absolute path to the drill-mcp directory
2. Add to your Claude Code configuration file:

```json
{
  "mcpServers": {
    "drill": {
      "type": "stdio",
      "command": "python",
      "args": ["-m", "drill_mcp.server"],
      "env": {
        "DRILL_HOST": "localhost",
        "DRILL_PORT": "8047"
      }
    }
  }
}
```

## Usage

### Starting the Server

```bash
python -m drill_mcp.server
```

Or directly:

```bash
drill-mcp-server
```

### Available Tools

All tools return responses in the format:
```json
{
  "success": true/false,
  "result": {...},
  "error": "error message if success is false"
}
```

#### Query Tools

**execute_query**
- Execute a SQL query
- Parameters: `query` (string), `timeout` (int, optional)
- Returns: Query results with row data

**get_query_status**
- Get status of a running query
- Parameters: `query_id` (string)
- Returns: Query status information

**cancel_query**
- Cancel a running query
- Parameters: `query_id` (string)
- Returns: Confirmation of cancellation

#### Storage Plugin Tools

**list_storage_plugins**
- List all storage plugins
- Returns: Array of plugin configurations

**get_storage_plugin**
- Get specific plugin configuration
- Parameters: `name` (string)
- Returns: Plugin configuration

**create_storage_plugin**
- Create or update a plugin
- Parameters: `name` (string), `config` (JSON string)
- Returns: Updated configuration

**delete_storage_plugin**
- Delete a plugin
- Parameters: `name` (string)
- Returns: Confirmation of deletion

**enable_storage_plugin**
- Enable a plugin
- Parameters: `name` (string)
- Returns: Updated configuration

**disable_storage_plugin**
- Disable a plugin
- Parameters: `name` (string)
- Returns: Updated configuration

#### Metadata Tools

**list_databases**
- List all databases/schemas
- Returns: Array of database information with table counts

**list_tables**
- List tables in a database
- Parameters: `database` (string)
- Returns: Array of table names

**get_table_schema**
- Get detailed schema for a table
- Parameters: `database` (string), `table` (string)
- Returns: Column information with types and metadata

**get_table_sample_data**
- Get sample rows from a table
- Parameters: `database` (string), `table` (string), `limit` (int, default: 5)
- Returns: Array of sample rows

**search_tables**
- Search for tables by name pattern
- Parameters: `pattern` (string)
- Returns: Array of matching tables with database info

**get_storage_plugin_info**
- Get information about all storage plugins
- Returns: Array of plugin information

#### System Tools

**health_check**
- Check server health and Drill connectivity
- Returns: Health status and plugin count

## Examples

### Executing a Query

```python
# Using the client directly
from drill_mcp.client import DrillClient

client = DrillClient(host="localhost", port=8047)
result = client.execute_query("SELECT * FROM dfs.`/data/users.json`")
print(f"Rows returned: {len(result.rows)}")
```

### Listing Databases

```python
from drill_mcp.client import DrillClient
from drill_mcp.metadata import MetadataGatherer

client = DrillClient()
metadata = MetadataGatherer(client)
databases = metadata.get_all_databases()
for db in databases:
    print(f"{db.name}: {len(db.tables)} tables")
```

### Managing Storage Plugins

```python
from drill_mcp.client import DrillClient

client = DrillClient()

# List plugins
plugins = client.list_storage_plugins()

# Create a new plugin
config = {
    "type": "file",
    "connection": "file:///data",
    "enabled": True
}
client.create_storage_plugin("my_data", config)

# Enable/Disable
client.enable_storage_plugin("my_data")
client.disable_storage_plugin("my_data")
```

## Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=drill_mcp tests/

# Run specific test file
pytest tests/test_client.py

# Run specific test
pytest tests/test_client.py::TestDrillClientInitialization::test_init_with_defaults
```

### Test Coverage

The project includes comprehensive unit tests covering:
- Client initialization and configuration
- Query execution and status monitoring
- Storage plugin management
- Metadata gathering and searching
- MCP server tool execution
- Error handling and edge cases

Current test coverage: **90%+**

## Project Structure

```
drill-mcp/
├── drill_mcp/
│   ├── __init__.py           # Package initialization
│   ├── client.py             # Drill REST API client
│   ├── metadata.py           # Metadata gathering utilities
│   └── server.py             # MCP server implementation
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Pytest configuration
│   ├── test_client.py        # Client tests
│   ├── test_metadata.py      # Metadata tests
│   └── test_server.py        # Server tests
├── pyproject.toml            # Project configuration
├── README.md                 # This file
├── CONTRIBUTING.md           # Contributing guidelines
├── LICENSE                   # Apache 2.0 License
└── .gitignore               # Git ignore file
```

## Architecture

### Components

1. **DrillClient** (`client.py`)
   - REST API wrapper for Apache Drill
   - Handles query execution and plugin management
   - Manages HTTP sessions and authentication

2. **MetadataGatherer** (`metadata.py`)
   - High-level interface for metadata operations
   - Database and table discovery
   - Schema introspection
   - Table searching

3. **MCP Server** (`server.py`)
   - FastMCP-based server implementation
   - Exposes all functionality as MCP tools
   - Environment-based configuration
   - Error handling and response formatting

## API Reference

### DrillClient

```python
class DrillClient:
    def __init__(
        self,
        host: str = "localhost",
        port: int = 8047,
        username: Optional[str] = None,
        password: Optional[str] = None,
    ) -> None:
        """Initialize Drill client"""

    # Query Methods
    def execute_query(query: str, timeout: Optional[int] = None) -> DrillQueryResult:
        """Execute a SQL query"""

    def get_query_status(query_id: str) -> Dict[str, Any]:
        """Get query status"""

    def cancel_query(query_id: str) -> bool:
        """Cancel a query"""

    # Storage Plugin Methods
    def list_storage_plugins() -> List[Dict[str, Any]]:
        """List all plugins"""

    def get_storage_plugin(name: str) -> Dict[str, Any]:
        """Get plugin config"""

    def create_storage_plugin(name: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create/update plugin"""

    def delete_storage_plugin(name: str) -> bool:
        """Delete plugin"""

    def enable_storage_plugin(name: str) -> Dict[str, Any]:
        """Enable plugin"""

    def disable_storage_plugin(name: str) -> Dict[str, Any]:
        """Disable plugin"""

    # Metadata Methods
    def get_databases() -> List[str]:
        """Get list of databases"""

    def get_tables(database: str) -> List[str]:
        """Get tables in database"""

    def get_table_schema(database: str, table: str) -> Dict[str, str]:
        """Get table schema"""
```

### MetadataGatherer

```python
class MetadataGatherer:
    def get_all_databases() -> List[DatabaseInfo]:
        """Get all databases with tables"""

    def get_database_info(database: str) -> DatabaseInfo:
        """Get database info"""

    def get_table_info(database: str, table: str) -> TableInfo:
        """Get detailed table info"""

    def search_tables(pattern: str) -> List[Dict[str, Any]]:
        """Search for tables"""

    def get_storage_plugin_info() -> List[Dict[str, Any]]:
        """Get plugin information"""

    def get_column_sample_data(
        database: str,
        table: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """Get sample data from table"""
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute to this project.

## License

This project is licensed under the Apache License 2.0. See [LICENSE](LICENSE) file for details.

## Troubleshooting

### Connection Refused
- Verify Drill server is running: `curl http://localhost:8047/api/v1/storage`
- Check DRILL_HOST and DRILL_PORT environment variables
- Ensure network connectivity to Drill server

### Authentication Errors
- Verify DRILL_USERNAME and DRILL_PASSWORD are correct
- Check if Drill server has authentication enabled
- Consult Drill documentation on authentication configuration

### Query Execution Failures
- Check query syntax is valid Drill SQL
- Verify storage plugins are enabled
- Check data source accessibility

### Metadata Discovery Issues
- Ensure SHOW DATABASES and SHOW TABLES queries work in Drill UI
- Check for permission issues on the Drill account
- Verify storage plugin configurations

## Support

For issues, questions, or suggestions:
1. Check existing [GitHub Issues](https://github.com/yourusername/drill-mcp/issues)
2. Create a new issue with detailed information
3. Include error messages, query examples, and environment details

## Roadmap

- [ ] Support for Drill's advanced security features
- [ ] Caching layer for metadata queries
- [ ] Query result streaming for large datasets
- [ ] Integration with Drill's job monitoring
- [ ] Performance optimization and benchmarking
- [ ] Docker support and deployment guides
- [ ] Integration tests with real Drill instance
