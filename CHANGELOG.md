# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial release of Drill MCP Server
- Complete REST API client wrapper for Apache Drill
- Query execution with status monitoring and cancellation
- Storage plugin management (create, read, update, delete, enable, disable)
- Comprehensive metadata gathering (databases, tables, schemas)
- Table search functionality
- Sample data retrieval
- Health check endpoint
- FastMCP server implementation with 15+ tools
- Full test coverage (90%+)
- Type hints for all public APIs
- Comprehensive documentation (README, CONTRIBUTING, DEVELOPMENT)
- GitHub Actions CI/CD pipeline
- Docker support (planned)

### Planned Features
- Caching layer for metadata queries
- Query result streaming for large datasets
- Integration with Drill's job monitoring
- Advanced security features (OAuth, LDAP)
- Performance optimization and benchmarking
- Docker containerization
- Integration tests with real Drill instance
- Web UI for query execution

## [0.1.0] - 2024-11-10

### Added
- Initial release
- Core functionality for Drill query execution
- Storage plugin management
- Metadata gathering and introspection
- MCP server with FastMCP framework
- Comprehensive test suite
- Complete documentation

### Security
- No known security issues

### Performance
- Optimized connection pooling
- Minimal dependencies for fast startup

[Unreleased]: https://github.com/yourusername/drill-mcp/compare/v0.1.0...master
[0.1.0]: https://github.com/yourusername/drill-mcp/releases/tag/v0.1.0
