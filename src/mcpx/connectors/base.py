"""Base connector interface for MCPx."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from mcpx.models import CallResponse


class BaseConnector(ABC):
    """Abstract base for all MCPx connectors."""

    name: str = ""

    @abstractmethod
    async def call(self, tool: str, params: dict[str, Any]) -> CallResponse:
        """Execute a tool call on this connector."""
        ...

    @abstractmethod
    async def list_tools(self) -> list[dict[str, Any]]:
        """Return available tools for this connector (MCP tools/list format)."""
        ...
