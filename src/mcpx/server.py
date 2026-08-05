"""MCPx managed bridge — FastAPI server exposing /v1/llm endpoint."""

from __future__ import annotations

import os
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field


app = FastAPI(title="MCPx Bridge", version="0.1.0")


class LLMCallRequest(BaseModel):
    """Incoming /v1/llm request."""

    model: str = Field(..., description="LLM model to route to (e.g. 'gpt-4o', 'claude-3-opus')")
    connector: str = Field(..., description="Target MCP connector")
    tool: str = Field(..., description="Tool/method name within the connector")
    params: dict[str, Any] = Field(default_factory=dict)
    system_prompt: str | None = None
    max_tokens: int | None = None


class LLMCallResponse(BaseModel):
    """Outgoing /v1/llm response."""

    success: bool
    data: dict[str, Any] | None = None
    error: str | None = None
    usage: dict[str, int] = Field(default_factory=dict)
    request_id: str = ""
    timestamp: str = ""


@app.post("/v1/llm", response_model=LLMCallResponse)
async def route_llm_call(
    req: LLMCallRequest,
    x_api_key: str | None = Header(None),
    x_request_id: str | None = Header(None),
):
    """Route an LLM call through the MCPx bridge to a connector.

    Returns usage headers: X-Usage-Llm-Tokens-In, X-Usage-Llm-Tokens-Out, X-Usage-Mcp-Bytes-In, X-Usage-Mcp-Bytes-Out
    """
    request_id = x_request_id or str(uuid.uuid4())[:8]

    # Auth check (placeholder — integrate with 1Password CLI / secret store later)
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header")

    # Validate connector exists
    valid_connectors = {"notion", "google"}
    if req.connector not in valid_connectors:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown connector '{req.connector}'. Valid: {valid_connectors}",
        )

    # TODO: Route to actual connector implementation
    # For now, return a stub response with usage tracking
    usage = {
        "llm_tokens_in": 0,
        "llm_tokens_out": 0,
        "mcp_bytes_in": 0,
        "mcp_bytes_out": 0,
    }

    return LLMCallResponse(
        success=True,
        data={"connector": req.connector, "tool": req.tool, "status": "routed"},
        usage=usage,
        request_id=request_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.get("/health")
async def health():
    return {"status": "ok", "service": "mcpx-bridge"}
