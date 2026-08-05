"""MCPx client — routes calls to MCP-compatible connectors."""

from __future__ import annotations

import uuid
from typing import Any, Optional

import httpx

from mcpx.models import CallRequest, CallResponse


class MCPClient:
    """HTTP client for the MCPx managed bridge service.

    Routes LLM calls through MCP connectors with usage metering.
    """

    def __init__(self, api_key: str, base_url: str = "https://api.mcpx.dev/v1") -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self._http = httpx.Client(
            base_url=self.base_url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

    def route(self, connector: str, tool: str, params: Optional[dict[str, Any]] = None) -> CallResponse:
        """Route a call through the MCPx bridge to a specific connector/tool."""
        req = CallRequest(connector=connector, tool=tool, params=params or {})

        resp = self._http.post(
            "/route",
            json=req.model_dump(mode="json"),
        )
        resp.raise_for_status()

        data = resp.json()
        # Parse usage headers if present
        usage = {}
        for key in ("llm-tokens-in", "llm-tokens-out", "mcp-bytes-in", "mcp-bytes-out"):
            header_key = f"x-usage-{key.replace('-', '_').upper()}"
            val = resp.headers.get(header_key)
            if val:
                usage[key] = int(val)

        return CallResponse(
            success=resp.status_code == 200,
            data=data.get("data"),
            error=data.get("error"),
            request_id=resp.headers.get("x-request-id", str(uuid.uuid4())[:8]),
        )

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> MCPClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
