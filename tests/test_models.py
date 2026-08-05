"""Tests for MCPx core models."""

from mcpx.models import CallRequest, CallResponse, UsageMetrics


class TestCallRequest:
    def test_defaults(self):
        req = CallRequest(connector="notion", tool="search_pages")
        assert req.connector == "notion"
        assert req.tool == "search_pages"
        assert req.params == {}
        assert req.model is None

    def test_with_params(self):
        req = CallRequest(
            connector="google",
            tool="drive_search",
            params={"q": "type:pdf"},
            model="gpt-4o",
            max_tokens=1024,
        )
        assert req.params == {"q": "type:pdf"}
        assert req.model == "gpt-4o"
        assert req.max_tokens == 1024

    def test_serialization(self):
        req = CallRequest(connector="notion", tool="get_page", params={"page_id": "abc"})
        data = req.model_dump(mode="json")
        assert data["connector"] == "notion"
        assert data["tool"] == "get_page"


class TestUsageMetrics:
    def test_defaults(self):
        u = UsageMetrics()
        assert u.llm_tokens_in == 0
        assert u.mcp_bytes_out == 0

    def test_with_values(self):
        u = UsageMetrics(llm_tokens_in=150, llm_tokens_out=320, mcp_bytes_in=4096, connector="notion")
        assert u.llm_tokens_in == 150
        assert u.llm_tokens_out == 320


class TestCallResponse:
    def test_success(self):
        r = CallResponse(success=True, data={"key": "val"})
        assert r.success is True
        assert r.data == {"key": "val"}
        assert r.error is None

    def test_failure(self):
        r = CallResponse(success=False, error="connection refused")
        assert r.success is False
        assert r.error == "connection refused"
