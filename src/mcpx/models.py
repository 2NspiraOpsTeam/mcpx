"""Core data models for MCPx."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class CallRequest(BaseModel):
    """Outbound call to an MCP-compatible tool."""

    connector: str = Field(..., description="Connector name (e.g. 'notion', 'google')")
    tool: str = Field(..., description="Tool/method name within the connector")
    params: dict[str, Any] = Field(default_factory=dict, description="Tool parameters")
    model: Optional[str] = Field(None, description="LLM model to use for this call")
    max_tokens: Optional[int] = Field(None, description="Max output tokens")


class UsageMetrics(BaseModel):
    """Usage tracking for a single call."""

    llm_tokens_in: int = 0
    llm_tokens_out: int = 0
    mcp_bytes_in: int = 0
    mcp_bytes_out: int = 0
    connector: str = ""
    tool: str = ""


class CallResponse(BaseModel):
    """Result from an MCP route call."""

    success: bool
    data: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    usage: UsageMetrics = Field(default_factory=UsageMetrics)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: str = ""
