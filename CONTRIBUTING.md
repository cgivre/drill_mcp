# Contributing to Drill MCP Server

Thank you for your interest in contributing to the Drill MCP Server! This document provides guidelines and instructions for contributing.

## Code of Conduct

This project is committed to providing a welcoming and inclusive environment. Please be respectful and constructive in all interactions.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear, descriptive title
- Description of the bug and expected behavior
- Steps to reproduce
- Your environment (OS, Python version, Drill version)
- Any error messages or logs
- If possible, a minimal code example

### Suggesting Enhancements

Enhancement suggestions are welcomed! Please include:
- Clear description of the enhancement
- Motivation and use case
- Possible implementation approach
- Any relevant examples or references

### Pull Requests

1. **Fork and Clone**: Fork the repository and clone your fork
   ```bash
   git clone https://github.com/yourusername/drill-mcp.git
   cd drill-mcp
   ```

   Then set up the upstream remote:
   ```bash
   git remote add upstream https://github.com/originalrepo/drill-mcp.git
   git fetch upstream master
   ```

2. **Create a Branch**: Create a feature branch
   ```bash
   git checkout -b feature/description-of-feature
   ```

3. **Development Setup**:
   ```bash
   pip install -e ".[dev]"
   ```

4. **Make Changes**: Implement your changes with:
   - Clear, meaningful commit messages
   - Comments explaining complex logic
   - Type hints for all functions
   - Docstrings for modules, classes, and functions

5. **Write Tests**: Add tests for your changes
   - Unit tests in `tests/` directory
   - Follow existing test patterns
   - Aim for >90% code coverage
   - Test both success and failure cases

6. **Run Tests and Checks**:
   ```bash
   # Run tests
   pytest

   # Run with coverage
   pytest --cov=drill_mcp tests/

   # Code style checks
   black drill_mcp/ tests/
   ruff check drill_mcp/ tests/

   # Type checking
   mypy drill_mcp/
   ```

7. **Commit and Push**:
   ```bash
   git add .
   git commit -m "Clear description of changes"
   git push origin feature/description-of-feature
   ```

8. **Create Pull Request**: Open a PR with:
   - Clear description of changes
   - Reference any related issues
   - Explanation of testing performed
   - Any breaking changes noted

## Development Guidelines

### Code Style

We follow PEP 8 with additional standards:

- **Line length**: 100 characters
- **Imports**: Organized in groups (stdlib, third-party, local)
- **Naming**: Clear, descriptive names
  - Classes: PascalCase
  - Functions/variables: snake_case
  - Constants: UPPER_SNAKE_CASE
- **Formatting**: Use Black formatter

### Type Hints

All functions must have complete type hints:

```python
def get_tables(self, database: str) -> List[str]:
    """Get list of tables in a database.

    Args:
        database: Database name

    Returns:
        List of table names

    Raises:
        ValueError: If database doesn't exist
    """
```

### Docstrings

Use Google-style docstrings:

```python
def execute_query(query: str, timeout: Optional[int] = None) -> Dict[str, Any]:
    """Execute a SQL query against Drill.

    Longer description of what the function does, if needed.

    Args:
        query: SQL query to execute
        timeout: Optional timeout in seconds

    Returns:
        Dictionary containing query results

    Raises:
        ValueError: If query is invalid
        requests.RequestException: If connection fails
    """
```

### Error Handling

- Use specific exception types
- Include helpful error messages
- Add context to exceptions
- Log errors appropriately

```python
try:
    response = self.session.post(url, json=payload)
    response.raise_for_status()
except requests.RequestException as e:
    raise requests.RequestException(f"Drill API request failed: {str(e)}")
```

### Testing

- Write tests for all public methods
- Test both success and failure cases
- Use mocking for external dependencies
- Aim for >90% code coverage
- Use descriptive test names

```python
def test_execute_query_success(self):
    """Test successful query execution"""
    # Arrange
    with patch("drill_mcp.client.requests.Session") as mock_session:
        # Setup mocks

        # Act
        result = client.execute_query("SELECT 1")

        # Assert
        assert result.query_id == "query_123"
```

## Project Structure

```
drill-mcp/
├── drill_mcp/              # Main package
│   ├── __init__.py
│   ├── client.py           # Drill API client
│   ├── metadata.py         # Metadata utilities
│   └── server.py           # MCP server
├── tests/                  # Test suite
├── docs/                   # Documentation
├── pyproject.toml          # Project config
├── README.md               # Main documentation
├── CONTRIBUTING.md         # This file
└── LICENSE
```

## Adding New Features

When adding new features:

1. **Update Client/Metadata**: Add methods to appropriate module
2. **Create MCP Tool**: Add corresponding tool in `server.py`
3. **Write Tests**: Add comprehensive tests
4. **Update Documentation**: Update README and docstrings
5. **Update Changelog**: Document the change

### Example: Adding a New Tool

```python
# 1. Add method to DrillClient (client.py)
def new_method(self, param: str) -> Dict[str, Any]:
    """Description of what this does."""
    # Implementation

# 2. Add MCP tool (server.py)
@mcp.tool
def new_tool(param: str) -> Dict[str, Any]:
    """Description of the tool."""
    try:
        result = client.new_method(param)
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}

# 3. Add tests (tests/test_client.py or tests/test_server.py)
def test_new_method_success(self):
    """Test successful execution."""
    # Test implementation

# 4. Update README.md with tool documentation
```

## Commit Messages

Write clear, descriptive commit messages:

```
feat: Add new query result caching feature

- Implement in-memory cache for frequently accessed queries
- Add cache invalidation on plugin changes
- Include configuration options for cache TTL

Fixes #123
```

Format: `type: subject`

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding/updating tests
- `chore`: Build process, dependencies

## Review Process

1. **Automated Checks**: Tests, coverage, and linting must pass
2. **Code Review**: At least one approval required
3. **Feedback**: Address requested changes
4. **Merge**: Approved PRs are merged by maintainers

## Running the Full Test Suite

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run all tests with coverage
pytest --cov=drill_mcp --cov-report=html tests/

# Run specific test file
pytest tests/test_client.py -v

# Run with markers
pytest -m integration tests/
```

## Documentation

- Update docstrings when changing functionality
- Update README.md for user-facing changes
- Add inline comments for complex logic
- Keep examples up-to-date

## Licensing

By contributing to this project, you agree that your contributions will be licensed under the Apache License 2.0. Ensure any new dependencies have compatible licenses.

## Questions?

Feel free to:
- Open an issue for questions
- Contact maintainers
- Check existing documentation
- Look at similar implementations in the codebase

Thank you for contributing! 🙏
