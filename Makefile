.PHONY: help install install-dev test test-cov lint format type-check clean run

help:
	@echo "Drill MCP Server - Available targets:"
	@echo ""
	@echo "  install         Install the package"
	@echo "  install-dev     Install with development dependencies"
	@echo "  test            Run tests"
	@echo "  test-cov        Run tests with coverage report"
	@echo "  lint            Run linting checks (ruff)"
	@echo "  format          Format code with black"
	@echo "  format-check    Check formatting without making changes"
	@echo "  type-check      Run type checking with mypy"
	@echo "  check           Run all checks (lint, format-check, type-check)"
	@echo "  clean           Remove build artifacts and cache files"
	@echo "  run             Run the MCP server"
	@echo ""

install:
	pip install .

install-dev:
	pip install -e ".[dev]"

test:
	pytest tests/ -v

test-cov:
	pytest tests/ --cov=drill_mcp --cov-report=html --cov-report=term-missing
	@echo "Coverage report generated in htmlcov/index.html"

lint:
	ruff check drill_mcp/ tests/

lint-fix:
	ruff check --fix drill_mcp/ tests/

format:
	black drill_mcp/ tests/

format-check:
	black --check drill_mcp/ tests/

type-check:
	mypy drill_mcp/

check: lint format-check type-check
	@echo "All checks passed!"

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name htmlcov -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ 2>/dev/null || true
	rm -f .coverage 2>/dev/null || true

run:
	python -m drill_mcp.server

all: clean install-dev check test-cov
	@echo "All tasks completed successfully!"

.DEFAULT_GOAL := help
