"""MCPx connectors — local MCP server implementations."""

from mcpx.connectors.notion import NotionConnector
from mcpx.connectors.google import GoogleConnector

__all__ = ["NotionConnector", "GoogleConnector"]
