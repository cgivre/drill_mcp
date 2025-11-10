# Development Guide

This document provides detailed information for developers working on the Drill MCP Server.

## Development Environment Setup

### Prerequisites
- Python 3.10 or later
- Git
- A text editor or IDE (VS Code, PyCharm, etc.)

### Initial Setup

1. Clone and navigate to the repository:
```bash
git clone https://github.com/yourusername/drill-mcp.git
cd drill-mcp
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install in development mode with all dependencies:
```bash
pip install -e ".[dev]"
```

## Running Tests

### Basic Test Execution
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_client.py

# Run specific test class
pytest tests/test_client.py::TestDrillClientInitialization

# Run specific test
pytest tests/test_client.py::TestDrillClientInitialization::test_init_with_defaults
```

### Coverage Analysis
```bash
# Run tests with coverage report
pytest --cov=drill_mcp tests/

# Generate HTML coverage report
pytest --cov=drill_mcp --cov-report=html tests/
# Open htmlcov/index.html to view

# Show coverage for specific module
pytest --cov=drill_mcp.client --cov-report=term-missing tests/
```

## Code Quality Tools

### Formatting with Black
```bash
# Format code
black drill_mcp/ tests/

# Check formatting without changes
black --check drill_mcp/ tests/
```

### Linting with Ruff
```bash
# Check for linting issues
ruff check drill_mcp/ tests/

# Fix auto-fixable issues
ruff check --fix drill_mcp/ tests/
```

### Type Checking with Mypy
```bash
# Check type hints
mypy drill_mcp/

# Generate report
mypy drill_mcp/ --html mypy_report
```

### Run All Quality Checks
```bash
# Format, lint, and type check
black drill_mcp/ tests/
ruff check --fix drill_mcp/ tests/
mypy drill_mcp/
pytest --cov=drill_mcp tests/
```

## Project Architecture

### Module Overview

**drill_mcp/client.py**
- `DrillClient`: Main REST API wrapper class
- `DrillQueryResult`: Pydantic model for query results
- `StoragePlugin`: Pydantic model for plugin configuration
- Handles authentication, connection pooling, and error handling

**drill_mcp/metadata.py**
- `MetadataGatherer`: High-level metadata operations
- `ColumnInfo`, `TableInfo`, `DatabaseInfo`: Data classes for metadata
- Provides convenient methods for schema introspection and searching

**drill_mcp/server.py**
- `create_server()`: FastMCP server factory function
- Implements all MCP tools as decorated functions
- Handles environment-based configuration
- Manages client lifecycle

### Adding New Functionality

#### 1. Add Method to DrillClient (if it's an API call)

```python
# drill_mcp/client.py
def new_api_method(self, param: str) -> Dict[str, Any]:
    """Get some new data from Drill.

    Args:
        param: Parameter description

    Returns:
        Dictionary with results

    Raises:
        requests.RequestException: If API call fails
    """
    try:
        response = self.session.get(
            f"{self.base_url}/endpoint/{param}",
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        raise requests.RequestException(f"API call failed: {str(e)}")
```

#### 2. Add Method to MetadataGatherer (if it's metadata-related)

```python
# drill_mcp/metadata.py
def new_metadata_method(self, param: str) -> List[str]:
    """Get metadata from Drill.

    Args:
        param: Parameter description

    Returns:
        List of results

    Raises:
        Exception: If metadata gathering fails
    """
    try:
        result = self.client.execute_query(f"SHOW SOMETHING WHERE x = {param}")
        return [row.get("column_name", "") for row in result.rows]
    except Exception as e:
        raise Exception(f"Failed to get metadata: {str(e)}")
```

#### 3. Add MCP Tool to Server

```python
# drill_mcp/server.py
@mcp.tool
def new_tool(param: str) -> Dict[str, Any]:
    """Tool description for Claude.

    Args:
        param: Parameter description

    Returns:
        Result dictionary with success status
    """
    try:
        result = client.new_api_method(param)
        # Or: result = metadata.new_metadata_method(param)
        return {
            "success": True,
            "result": result,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }
```

#### 4. Add Comprehensive Tests

```python
# tests/test_client.py or tests/test_server.py
class TestNewFeature:
    """Test new feature"""

    def test_new_method_success(self):
        """Test successful execution"""
        # Arrange
        with patch("drill_mcp.client.requests.Session") as mock_session:
            mock_response = MagicMock()
            mock_response.json.return_value = {"result": "data"}
            mock_session.return_value.get.return_value = mock_response

            client = DrillClient()

            # Act
            result = client.new_api_method("param")

            # Assert
            assert result["result"] == "data"

    def test_new_method_error(self):
        """Test error handling"""
        # Test implementation for error cases
        pass
```

#### 5. Update Documentation

- Add to README.md under appropriate section
- Update docstrings
- Add usage examples if relevant

## Common Development Tasks

### Testing Against Real Drill Instance

1. Start a local Drill instance (Docker):
```bash
docker run -p 8047:8047 apache/drill:latest
```

2. Set environment variables:
```bash
export DRILL_HOST=localhost
export DRILL_PORT=8047
```

3. Run integration tests (if available):
```bash
pytest tests/integration/ -v
```

### Debugging Tests

```bash
# Run with print statements visible
pytest -s tests/test_client.py::TestDrillClientInitialization

# Drop into debugger on failure
pytest --pdb tests/test_client.py

# Run single test with breakpoint
# Add this to your test: import pdb; pdb.set_trace()
```

### Performance Profiling

```bash
# Install profiling tools
pip install pytest-profiling

# Run tests with profiling
pytest --profile tests/

# Generate flame graph (requires py-spy)
pip install py-spy
py-spy record -o profile.svg -- python -m pytest tests/
```

## Dependency Management

### Adding New Dependencies

1. Add to `pyproject.toml` in appropriate section:
```toml
[project]
dependencies = [
    "existing-package>=1.0.0",
    "new-package>=2.0.0",  # Add here
]
```

2. Install:
```bash
pip install new-package
```

3. Update `pip-compile` (if using):
```bash
pip-compile pyproject.toml
```

### Checking for Security Issues

```bash
# Install safety
pip install safety

# Check dependencies
safety check
```

## Documentation

### Building Documentation

If using Sphinx:
```bash
cd docs
make html
open _build/html/index.html
```

### Writing Good Docstrings

Follow Google style:
```python
def function(param1: str, param2: int) -> Dict[str, Any]:
    """Brief description.

    Longer description explaining what this function does,
    when to use it, and any important details.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Dictionary with keys 'success' and 'result'

    Raises:
        ValueError: If param1 is empty
        TypeError: If param2 is not an integer

    Example:
        >>> function("test", 123)
        {'success': True, 'result': 'data'}
    """
```

## Troubleshooting Development Issues

### Import Errors
```bash
# Reinstall package in development mode
pip install -e ".[dev]"

# Clear Python cache
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

### Test Failures
1. Check error message carefully
2. Run single failing test in verbose mode
3. Check for environment variable requirements
4. Review mock setup in conftest.py

### Dependency Conflicts
```bash
# Create fresh virtual environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

## Release Process

1. Update version in `drill_mcp/__init__.py`
2. Update `pyproject.toml` version
3. Update CHANGELOG.md
4. Create git tag: `git tag v0.1.0`
5. Push: `git push --tags`
6. Build: `python -m build`
7. Upload: `twine upload dist/*`

## Code Review Checklist

When reviewing PRs, check:

- [ ] Tests pass (`pytest`)
- [ ] Code is formatted (`black`)
- [ ] No linting issues (`ruff`)
- [ ] Type hints are complete (`mypy`)
- [ ] Test coverage >90%
- [ ] Docstrings are present and accurate
- [ ] No breaking changes (or documented)
- [ ] Dependencies are minimal and necessary
- [ ] Documentation is updated
- [ ] Commit messages are clear

## Performance Considerations

- Minimize network requests to Drill
- Cache metadata when appropriate
- Use query limits for testing
- Profile before optimizing
- Document performance-critical sections

## Security Considerations

- Never log sensitive data (passwords, tokens)
- Validate all user inputs
- Use HTTPS in production
- Handle authentication securely
- Keep dependencies updated
- Review external library usage

## Resources

- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [Apache Drill API Docs](https://drill.apache.org/docs/)
- [Python Type Hints PEP 484](https://www.python.org/dev/peps/pep-0484/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

## Getting Help

- Check existing issues and PRs
- Review similar implementations
- Consult team members
- Document findings in comments
