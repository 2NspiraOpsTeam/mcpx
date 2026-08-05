"""Tests for MCPx client."""

from unittest.mock import MagicMock, patch

import pytest

from mcpx.client import MCPClient
from mcpx.models import CallResponse


class TestMCPClient:
    @pytest.fixture
    def client(self):
        return MCPClient(api_key="test-key", base_url="http://localhost:9000")

    def test_init(self, client):
        assert client.api_key == "test-key"
        assert client.base_url == "http://localhost:9000"

    @patch("mcpx.client.httpx.Client.post")
    def test_route_success(self, mock_post, client):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"data": {"result": "ok"}}
        mock_resp.headers = {
            "x-request-id": "req-123",
            "x-usage-llm_tokens_in": "500",
            "x-usage-llm_tokens_out": "1200",
        }
        mock_post.return_value = mock_resp

        result = client.route(connector="notion", tool="search_pages", params={"query": "test"})

        assert result.success is True
        assert result.data == {"result": "ok"}
        assert result.request_id == "req-123"

    @patch("mcpx.client.httpx.Client.post")
    def test_route_failure(self, mock_post, client):
        mock_resp = MagicMock()
        mock_resp.status_code = 400
        mock_resp.json.return_value = {"error": "invalid connector"}
        mock_post.return_value = mock_resp

        with pytest.raises(Exception):
            client.route(connector="bad", tool="x")

    def test_context_manager(self, client):
        with MCPClient(api_key="k") as c:
            assert c is not None
        # close() should have been called — no error means success
