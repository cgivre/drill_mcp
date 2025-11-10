# Quick Start Guide

Get up and running with the Drill MCP Server in minutes.

## Prerequisites

- Python 3.10 or higher
- An Apache Drill server running (locally or remote)
- pip or pip3

## 5-Minute Setup

### 1. Clone and Navigate

```bash
cd /path/to/drill-mcp
```

### 2. Install

```bash
pip install -e .
```

### 3. Configure

```bash
export DRILL_HOST=localhost
export DRILL_PORT=8047
# Optional: if your Drill requires authentication
# export DRILL_USERNAME=your_username
# export DRILL_PASSWORD=your_password
```

### 4. Run

```bash
python -m drill_mcp.server
```

Server is now running and ready to accept MCP connections!

## Using with Claude Code

1. Save the server path and add to your Claude Code config

2. Configure Claude Code (`~/.claude-code/config.json` or similar):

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

3. Restart Claude Code

4. Ask Claude to query Drill:
   - "Show me all databases in Drill"
   - "Get the schema for the users table"
   - "Execute a query to count rows in the products table"

## Available Tools

The server exposes 16 tools:

### Query Execution
- `execute_query` - Run SQL queries
- `get_query_status` - Check query status
- `cancel_query` - Stop queries

### Storage Plugins
- `list_storage_plugins` - See all plugins
- `get_storage_plugin` - Get plugin config
- `create_storage_plugin` - Create/update plugins
- `delete_storage_plugin` - Remove plugins
- `enable_storage_plugin` / `disable_storage_plugin` - Toggle plugins

### Metadata Discovery
- `list_databases` - List all databases
- `list_tables` - List tables in database
- `get_table_schema` - Get table structure
- `get_table_sample_data` - Preview table data
- `search_tables` - Find tables by name
- `get_storage_plugin_info` - Get plugin details

### System
- `health_check` - Verify server is working

## Common Commands

### Check Server Health

```python
from drill_mcp.client import DrillClient

client = DrillClient()
health = client.health_check()
print(f"Status: {health['status']}")
```

### List Databases

```python
from drill_mcp.metadata import MetadataGatherer
from drill_mcp.client import DrillClient

client = DrillClient()
metadata = MetadataGatherer(client)
databases = metadata.get_all_databases()

for db in databases:
    print(f"- {db.name}: {len(db.tables)} tables")
```

### Execute a Query

```python
from drill_mcp.client import DrillClient

client = DrillClient()
result = client.execute_query("SELECT * FROM dfs.`/data/sample.json` LIMIT 10")

for row in result.rows:
    print(row)
```

### Get Table Schema

```python
from drill_mcp.metadata import MetadataGatherer
from drill_mcp.client import DrillClient

client = DrillClient()
metadata = MetadataGatherer(client)
table_info = metadata.get_table_info("dfs", "users")

for col in table_info.columns:
    print(f"- {col.name}: {col.type}")
```

## Testing

### Run All Tests

```bash
pip install -e ".[dev]"
pytest
```

### Run with Coverage

```bash
pytest --cov=drill_mcp --cov-report=html tests/
open htmlcov/index.html
```

## Development

### Install Development Dependencies

```bash
pip install -e ".[dev]"
```

### Code Quality Checks

```bash
# Format
black drill_mcp/ tests/

# Lint
ruff check drill_mcp/ tests/

# Type check
mypy drill_mcp/

# All checks
make check
```

### Use Makefile

```bash
# Install dev dependencies
make install-dev

# Run tests
make test

# Run tests with coverage
make test-cov

# Code quality checks
make check

# Run the server
make run

# Clean up
make clean
```

## Troubleshooting

### Connection Error

```
Error: Connection refused to localhost:8047
```

**Solution:**
1. Ensure Drill is running: `curl http://localhost:8047`
2. Check DRILL_HOST and DRILL_PORT environment variables
3. Verify network connectivity

### Query Error

```
Error: SQL syntax error
```

**Solution:**
1. Verify query syntax is valid Drill SQL
2. Test query in Drill UI first
3. Check table and column names exist

### Import Error

```
ModuleNotFoundError: No module named 'drill_mcp'
```

**Solution:**
```bash
pip install -e .
```

### Server Won't Start

**Solution:**
1. Check Python version: `python --version` (need 3.10+)
2. Reinstall: `pip install -e ".[dev]"
3. Clear cache: `find . -type d -name __pycache__ -exec rm -rf {} +`

## Environment Variables

| Variable | Default | Example |
|----------|---------|---------|
| DRILL_HOST | localhost | drill.example.com |
| DRILL_PORT | 8047 | 9999 |
| DRILL_USERNAME | (none) | admin |
| DRILL_PASSWORD | (none) | password |

## Next Steps

- 📚 Read [README.md](README.md) for comprehensive documentation
- 📖 See [API.md](API.md) for complete tool reference
- 🤝 Check [CONTRIBUTING.md](CONTRIBUTING.md) to contribute
- 🔧 See [DEVELOPMENT.md](DEVELOPMENT.md) for development guide

## Documentation

- **README.md** - Main documentation with examples
- **API.md** - Complete API reference for all tools
- **CONTRIBUTING.md** - Guidelines for contributing
- **DEVELOPMENT.md** - Developer setup and workflow
- **PROJECT_SUMMARY.md** - Project overview and metrics

## Need Help?

1. Check [README.md](README.md#troubleshooting) troubleshooting section
2. Review [API.md](API.md) for detailed tool documentation
3. Look at [tests/](tests/) for usage examples
4. Open an issue on GitHub

## Quick Examples

### Example 1: List All Databases

```bash
# Using Claude Code
"Show me all databases available in Drill"
```

Claude will call the `list_databases` tool and show you the results.

### Example 2: Query Data

```bash
# Using Claude Code
"Execute a SQL query to get the top 5 rows from the users table"
```

Claude will:
1. Call `list_databases` to find available databases
2. Call `list_tables` to find the users table
3. Call `get_table_schema` to understand structure
4. Call `execute_query` with the appropriate query

### Example 3: Explore Data

```bash
# Using Claude Code
"Search for all tables containing 'order' and show me their schemas"
```

Claude will:
1. Call `search_tables` with pattern "order"
2. Call `get_table_schema` for each matching table
3. Present the results in a readable format

## Performance Tips

1. **Use LIMIT in queries** - Don't fetch entire large tables
2. **Cache metadata** - Store database/table lists locally
3. **Check health first** - Use `health_check` before operations
4. **Enable plugins when needed** - Don't enable unnecessary plugins

## Security Tips

1. **Use authentication** - Set DRILL_USERNAME/PASSWORD if available
2. **Validate input** - Don't pass untrusted input to queries
3. **Limit permissions** - Use service accounts with restricted permissions
4. **Secure configuration** - Use environment variables, not hard-coded values

## Success Checklist

- [ ] Python 3.10+ installed
- [ ] Drill server running and accessible
- [ ] Package installed: `pip install -e .`
- [ ] Environment variables set (DRILL_HOST, DRILL_PORT)
- [ ] Server starts: `python -m drill_mcp.server`
- [ ] Health check passes: `health_check` tool works
- [ ] Can list databases: `list_databases` returns results
- [ ] Claude Code configured with MCP server

## Getting Started Commands Summary

```bash
# Clone repo
cd /path/to/drill-mcp

# Install
pip install -e .

# Configure
export DRILL_HOST=localhost
export DRILL_PORT=8047

# Run
python -m drill_mcp.server

# In another terminal, test
python -c "from drill_mcp.client import DrillClient; print(DrillClient().health_check())"

# Or run tests
pip install -e ".[dev]"
pytest
```

That's it! You're ready to use the Drill MCP Server.

---

**Need more details?** See [README.md](README.md)

**Want to contribute?** See [CONTRIBUTING.md](CONTRIBUTING.md)

**Developer setup?** See [DEVELOPMENT.md](DEVELOPMENT.md)
