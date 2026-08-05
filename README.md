# MCPx — Model Context Protocol Integration Service

Python SDK for the MCPx managed bridge service. Provides a unified interface to route LLM calls through MCP-compatible connectors with usage metering, authentication, and context stitching.

## Quick Start

```bash
pip install mcpx[notion,google]
```

```python
from mcpx import MCPClient

client = MCPClient(api_key="your-key")

# Route a call through the Notion connector
result = client.route(
    connector="notion",
    tool="search_pages",
    params={"query": "quarterly report"},
)
```

## Connectors

- `notion` — Notion API integration (pages, databases, search)
- `google` — Google Workspace integration (Drive, Docs, Sheets, Calendar)

## License

MIT
