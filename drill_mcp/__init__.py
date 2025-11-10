"""Apache Drill MCP Server

A robust Model Context Protocol (MCP) server for Apache Drill that provides
tools for managing storage plugins, executing queries, and gathering metadata.
"""

__version__ = "0.1.0"
__author__ = "Contributors"

from drill_mcp.server import create_server

__all__ = ["create_server"]
