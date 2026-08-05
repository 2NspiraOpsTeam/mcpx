"""Notion connector for MCPx."""

from __future__ import annotations

import os
from typing import Any

from mcpx.connectors.base import BaseConnector
from mcpx.models import CallResponse


class NotionConnector(BaseConnector):
    """MCP-compatible Notion API connector.

    Supports: search_pages, get_page, list_databases, create_page, update_page
    """

    name = "notion"

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.environ.get("NOTION_API_KEY", "")
        if not self.api_key:
            raise ValueError("Notion API key required. Set NOTION_API_KEY env var.")

    async def call(self, tool: str, params: dict[str, Any]) -> CallResponse:
        """Execute a Notion tool call."""
        from notion_client import Client as NotionClient

        client = NotionClient(auth=self.api_key)

        try:
            if tool == "search_pages":
                result = await client.search(**params)
            elif tool == "get_page":
                page_id = params.pop("page_id", "")
                result = await client.pages.retrieve(page_id=page_id, **params)
            elif tool == "list_databases":
                result = await client.databases.list(**params)
            elif tool == "create_page":
                result = await client.pages.create(**params)
            elif tool == "update_page":
                page_id = params.pop("page_id", "")
                result = await client.pages.update(page_id=page_id, **params)
            else:
                return CallResponse(success=False, error=f"Unknown Notion tool: {tool}")

            return CallResponse(
                success=True,
                data=result,
            )
        except Exception as e:
            return CallResponse(success=False, error=str(e))

    async def list_tools(self) -> list[dict[str, Any]]:
        """Return MCP-formatted tool definitions for Notion."""
        return [
            {
                "name": "notion_search_pages",
                "description": "Search Notion pages and databases by query",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search text"},
                        "sort": {"type": "object", "description": "Sort criteria"},
                    },
                    "required": ["query"],
                },
            },
            {
                "name": "notion_get_page",
                "description": "Retrieve a Notion page by ID",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "page_id": {"type": "string"},
                    },
                    "required": ["page_id"],
                },
            },
            {
                "name": "notion_list_databases",
                "description": "List all accessible Notion databases",
                "input_schema": {"type": "object", "properties": {}},
            },
            {
                "name": "notion_create_page",
                "description": "Create a new Notion page",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "parent": {"type": "object"},
                        "properties": {"type": "object"},
                    },
                    "required": ["parent", "properties"],
                },
            },
        ]
