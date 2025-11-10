"""Pytest configuration and fixtures"""

import pytest
from unittest.mock import Mock, MagicMock, patch
from drill_mcp.client import DrillClient
from drill_mcp.metadata import MetadataGatherer


@pytest.fixture
def mock_drill_client():
    """Create a mock DrillClient for testing"""
    client = MagicMock(spec=DrillClient)
    return client


@pytest.fixture
def drill_client():
    """Create a real DrillClient instance (with mocked requests)"""
    with patch("drill_mcp.client.requests.Session"):
        client = DrillClient(
            host="localhost",
            port=8047,
            username=None,
            password=None,
        )
    return client


@pytest.fixture
def metadata_gatherer(mock_drill_client):
    """Create a MetadataGatherer with mocked client"""
    return MetadataGatherer(mock_drill_client)
