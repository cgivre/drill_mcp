# Drill MCP Server - Complete API Reference

This document provides comprehensive documentation for all tools available in the Drill MCP Server.

## Table of Contents

- [Query Tools](#query-tools)
- [Storage Plugin Tools](#storage-plugin-tools)
- [Metadata Tools](#metadata-tools)
- [Health & Status Tools](#health--status-tools)
- [Data Models](#data-models)
- [Error Handling](#error-handling)

---

## Query Tools

### execute_query

Execute a SQL query against Apache Drill.

**Parameters:**
- `query` (string, required): SQL query to execute
- `timeout` (integer, optional): Query timeout in seconds

**Returns:**
```json
{
  "success": true,
  "query_id": "query_123abc",
  "state": "COMPLETED",
  "columns": ["id", "name", "email"],
  "row_count": 100,
  "rows": [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"}
  ]
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "SQL syntax error near 'SELEC'"
}
```

**Example:**
```python
# Claude can call this tool:
# "Execute a query to get all users"

result = execute_query(
    query="SELECT * FROM dfs.`/data/users.json` LIMIT 100",
    timeout=30
)
```

**Use Cases:**
- Querying data from various sources (files, Hive, MongoDB, etc.)
- Data analysis and exploration
- Running aggregate queries
- Validating data quality

---

### get_query_status

Get the status of a running or completed query.

**Parameters:**
- `query_id` (string, required): The query ID to check

**Returns:**
```json
{
  "success": true,
  "status": {
    "queryId": "query_123abc",
    "state": "RUNNING",
    "rowsScanned": 5000,
    "rowsReturned": 100,
    "totalMemoryUsed": "52428800"
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Query query_invalid not found"
}
```

**Example:**
```python
status = get_query_status(query_id="query_123abc")
print(f"Query state: {status['status']['state']}")
print(f"Rows returned: {status['status']['rowsReturned']}")
```

---

### cancel_query

Cancel a running query.

**Parameters:**
- `query_id` (string, required): The query ID to cancel

**Returns:**
```json
{
  "success": true,
  "message": "Query query_123abc cancelled successfully"
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Unable to cancel query in final state"
}
```

**Example:**
```python
result = cancel_query(query_id="query_123abc")
if result["success"]:
    print("Query cancelled")
```

---

## Storage Plugin Tools

### list_storage_plugins

List all configured storage plugins.

**Parameters:** None

**Returns:**
```json
{
  "success": true,
  "count": 3,
  "plugins": [
    {
      "name": "cp",
      "type": "file",
      "enabled": true,
      "config": {
        "location": "classpath://"
      }
    },
    {
      "name": "dfs",
      "type": "file",
      "enabled": true,
      "config": {
        "location": "file:///"
      }
    },
    {
      "name": "mongo",
      "type": "mongo",
      "enabled": true,
      "config": {
        "connection": "mongodb://localhost:27017"
      }
    }
  ]
}
```

**Example:**
```python
plugins = list_storage_plugins()
for plugin in plugins["plugins"]:
    print(f"{plugin['name']}: {plugin['type']} (enabled={plugin['enabled']})")
```

---

### get_storage_plugin

Get configuration for a specific storage plugin.

**Parameters:**
- `name` (string, required): Name of the storage plugin

**Returns:**
```json
{
  "success": true,
  "name": "dfs",
  "config": {
    "type": "file",
    "connection": "file:///",
    "workspaces": {
      "root": {
        "location": "/",
        "writable": false
      },
      "tmp": {
        "location": "/tmp",
        "writable": true
      }
    },
    "formats": {
      "json": {
        "type": "json"
      },
      "csv": {
        "type": "text",
        "extensions": ["csv"]
      }
    }
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Storage plugin 'unknown' not found"
}
```

**Example:**
```python
plugin = get_storage_plugin(name="dfs")
print(f"Plugin type: {plugin['config']['type']}")
print(f"Workspaces: {list(plugin['config']['workspaces'].keys())}")
```

---

### create_storage_plugin

Create a new storage plugin or update an existing one.

**Parameters:**
- `name` (string, required): Name of the storage plugin
- `config` (string, required): JSON string containing the plugin configuration

**Returns:**
```json
{
  "success": true,
  "message": "Storage plugin 'my_mongo' created/updated successfully",
  "config": {
    "type": "mongo",
    "connection": "mongodb://localhost:27017",
    "enabled": true
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Invalid JSON in config: Expecting value: line 1 column 1"
}
```

**Example:**
```python
config = json.dumps({
    "type": "mongo",
    "connection": "mongodb://localhost:27017",
    "enabled": True
})

result = create_storage_plugin(
    name="my_mongo",
    config=config
)
```

---

### delete_storage_plugin

Delete a storage plugin.

**Parameters:**
- `name` (string, required): Name of the storage plugin to delete

**Returns:**
```json
{
  "success": true,
  "message": "Storage plugin 'old_plugin' deleted successfully"
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Cannot delete built-in plugin 'cp'"
}
```

**Example:**
```python
result = delete_storage_plugin(name="old_plugin")
if result["success"]:
    print("Plugin deleted")
```

---

### enable_storage_plugin

Enable a storage plugin.

**Parameters:**
- `name` (string, required): Name of the storage plugin to enable

**Returns:**
```json
{
  "success": true,
  "message": "Storage plugin 'my_plugin' enabled successfully",
  "config": {
    "type": "mongo",
    "enabled": true,
    "connection": "mongodb://localhost:27017"
  }
}
```

**Example:**
```python
result = enable_storage_plugin(name="my_plugin")
```

---

### disable_storage_plugin

Disable a storage plugin.

**Parameters:**
- `name` (string, required): Name of the storage plugin to disable

**Returns:**
```json
{
  "success": true,
  "message": "Storage plugin 'my_plugin' disabled successfully",
  "config": {
    "type": "mongo",
    "enabled": false,
    "connection": "mongodb://localhost:27017"
  }
}
```

**Example:**
```python
result = disable_storage_plugin(name="my_plugin")
```

---

## Metadata Tools

### list_databases

List all available databases/schemas in Drill.

**Parameters:** None

**Returns:**
```json
{
  "success": true,
  "count": 3,
  "databases": [
    {
      "name": "cp",
      "table_count": 5,
      "tables": ["table1", "table2", "table3", "table4", "table5"]
    },
    {
      "name": "sys",
      "table_count": 2,
      "tables": ["information_schema", "options"]
    },
    {
      "name": "dfs",
      "table_count": 10,
      "tables": ["users", "orders", "products", ...]
    }
  ]
}
```

**Example:**
```python
databases = list_databases()
for db in databases["databases"]:
    print(f"{db['name']}: {db['table_count']} tables")
```

---

### list_tables

List all tables in a specific database.

**Parameters:**
- `database` (string, required): Database/schema name

**Returns:**
```json
{
  "success": true,
  "database": "dfs",
  "count": 5,
  "tables": ["users", "orders", "products", "categories", "inventory"]
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Database 'unknown' not found"
}
```

**Example:**
```python
tables = list_tables(database="dfs")
print(f"Tables in {tables['database']}: {tables['tables']}")
```

---

### get_table_schema

Get detailed schema information for a table.

**Parameters:**
- `database` (string, required): Database/schema name
- `table` (string, required): Table name

**Returns:**
```json
{
  "success": true,
  "database": "dfs",
  "table": "users",
  "column_count": 5,
  "row_count": 1000,
  "columns": [
    {
      "name": "user_id",
      "type": "BIGINT",
      "nullable": false
    },
    {
      "name": "email",
      "type": "VARCHAR",
      "nullable": false
    },
    {
      "name": "created_at",
      "type": "TIMESTAMP",
      "nullable": true
    },
    {
      "name": "status",
      "type": "VARCHAR",
      "nullable": true
    },
    {
      "name": "balance",
      "type": "DECIMAL(10, 2)",
      "nullable": true
    }
  ]
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Table 'dfs.unknown_table' not found"
}
```

**Example:**
```python
schema = get_table_schema(database="dfs", table="users")
print(f"Table: {schema['table']}")
print(f"Columns: {len(schema['columns'])}")
print(f"Rows: {schema['row_count']}")

for col in schema["columns"]:
    print(f"  - {col['name']}: {col['type']} (nullable={col['nullable']})")
```

---

### get_table_sample_data

Get sample data from a table.

**Parameters:**
- `database` (string, required): Database/schema name
- `table` (string, required): Table name
- `limit` (integer, optional, default: 5): Number of rows to return

**Returns:**
```json
{
  "success": true,
  "database": "dfs",
  "table": "users",
  "row_count": 5,
  "rows": [
    {
      "user_id": 1,
      "email": "alice@example.com",
      "created_at": "2024-01-01T10:00:00Z",
      "status": "active",
      "balance": 1500.00
    },
    {
      "user_id": 2,
      "email": "bob@example.com",
      "created_at": "2024-01-02T10:00:00Z",
      "status": "active",
      "balance": 2500.50
    }
  ]
}
```

**Example:**
```python
sample = get_table_sample_data(
    database="dfs",
    table="users",
    limit=10
)

for row in sample["rows"]:
    print(row)
```

---

### search_tables

Search for tables matching a name pattern.

**Parameters:**
- `pattern` (string, required): Table name pattern to search for (case-insensitive substring match)

**Returns:**
```json
{
  "success": true,
  "pattern": "user",
  "count": 3,
  "matches": [
    {
      "database": "dfs",
      "table": "users"
    },
    {
      "database": "dfs",
      "table": "user_sessions"
    },
    {
      "database": "cp",
      "table": "user_profiles"
    }
  ]
}
```

**Example:**
```python
results = search_tables(pattern="user")
print(f"Found {results['count']} tables matching 'user'")
for match in results["matches"]:
    print(f"  - {match['database']}.{match['table']}")
```

---

### get_storage_plugin_info

Get detailed information about all storage plugins.

**Parameters:** None

**Returns:**
```json
{
  "success": true,
  "count": 3,
  "plugins": [
    {
      "name": "cp",
      "type": "file",
      "enabled": true,
      "config": {
        "location": "classpath://",
        "writable": false
      }
    },
    {
      "name": "dfs",
      "type": "file",
      "enabled": true,
      "config": {
        "location": "file:///",
        "writable": true
      }
    },
    {
      "name": "mongo",
      "type": "mongo",
      "enabled": true,
      "config": {
        "connection": "mongodb://localhost:27017"
      }
    }
  ]
}
```

**Example:**
```python
plugins = get_storage_plugin_info()
for plugin in plugins["plugins"]:
    print(f"{plugin['name']}: {plugin['type']}")
```

---

## Health & Status Tools

### health_check

Check the health status of the Drill server.

**Parameters:** None

**Returns:**
```json
{
  "success": true,
  "status": "healthy",
  "message": "Drill server is responding",
  "storage_plugins_count": 3
}
```

**Error Response:**
```json
{
  "success": false,
  "status": "unhealthy",
  "error": "Connection refused to localhost:8047"
}
```

**Example:**
```python
health = health_check()
if health["success"]:
    print(f"Status: {health['status']}")
    print(f"Plugins: {health['storage_plugins_count']}")
else:
    print(f"Health check failed: {health['error']}")
```

---

## Data Models

### DrillQueryResult

Result object from query execution.

```python
@dataclass
class DrillQueryResult:
    query_id: str
    state: str  # RUNNING, COMPLETED, FAILED, CANCELED
    columns: List[str]
    rows: List[Dict[str, Any]]
    error: Optional[str] = None
```

### ColumnInfo

Information about a table column.

```python
@dataclass
class ColumnInfo:
    name: str
    type: str
    nullable: bool = True
    precision: Optional[int] = None
    scale: Optional[int] = None
```

### TableInfo

Information about a table.

```python
@dataclass
class TableInfo:
    name: str
    database: str
    columns: List[ColumnInfo]
    row_count: Optional[int] = None
```

### DatabaseInfo

Information about a database/schema.

```python
@dataclass
class DatabaseInfo:
    name: str
    tables: List[str]
    plugin_name: Optional[str] = None
```

---

## Error Handling

All tools return responses in a consistent format:

### Success Response Format
```json
{
  "success": true,
  "result": {...},
  "message": "Optional success message"
}
```

### Error Response Format
```json
{
  "success": false,
  "error": "Description of what went wrong"
}
```

### Common Error Scenarios

**Connection Errors:**
```json
{
  "success": false,
  "error": "Drill API request failed: Connection refused to localhost:8047"
}
```

**Query Errors:**
```json
{
  "success": false,
  "error": "Query execution failed: SQL syntax error near 'SELEC'"
}
```

**Invalid Parameters:**
```json
{
  "success": false,
  "error": "Invalid JSON in config: Expecting value: line 1 column 1"
}
```

**Not Found:**
```json
{
  "success": false,
  "error": "Storage plugin 'unknown' not found"
}
```

---

## Best Practices

### Query Execution
1. Always check `success` field before using results
2. Handle queries that may take time with appropriate timeouts
3. Use `LIMIT` clauses for exploratory queries
4. Cancel long-running queries if no longer needed

### Storage Plugin Management
1. Backup plugin configurations before making changes
2. Test configurations on non-critical plugins first
3. Monitor enabled/disabled state to avoid accidental disabling
4. Use descriptive names for custom plugins

### Metadata Operations
1. Use `search_tables()` to explore available tables
2. Call `get_table_schema()` before querying unfamiliar tables
3. Use `get_table_sample_data()` to understand data structure
4. Cache metadata results when possible

### Error Handling
1. Always check response `success` field
2. Log error messages for debugging
3. Implement retry logic for transient failures
4. Validate inputs before sending to server

---

## Performance Tips

- **Metadata caching**: Cache database/table lists for frequently accessed schemas
- **Query optimization**: Use WHERE clauses and LIMIT for large tables
- **Connection pooling**: Server automatically manages connection pools
- **Timeout handling**: Set appropriate timeouts for long-running queries
- **Batch operations**: Combine related metadata queries when possible

---

## Examples

### Complete Workflow Example

```python
from drill_mcp.client import DrillClient
from drill_mcp.metadata import MetadataGatherer

# Initialize client
client = DrillClient(host="localhost", port=8047)
metadata = MetadataGatherer(client)

# Check health
health = client.health_check()
print(f"Drill status: {health['status']}")

# List databases
databases = metadata.get_all_databases()
for db in databases:
    print(f"Database: {db.name} ({len(db.tables)} tables)")

# Get table schema
table_info = metadata.get_table_info("dfs", "users")
print(f"Table: {table_info.name}")
for col in table_info.columns:
    print(f"  - {col.name}: {col.type}")

# Get sample data
sample = metadata.get_column_sample_data("dfs", "users", limit=5)
for row in sample:
    print(row)

# Execute query
result = client.execute_query(
    "SELECT COUNT(*) as total FROM dfs.users WHERE status='active'"
)
print(f"Active users: {result.rows[0]['total']}")
```

---

## Versioning

This API reference corresponds to **Drill MCP Server v0.1.0**.

For updates and changes, see [CHANGELOG.md](CHANGELOG.md).
