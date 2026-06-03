# StealthO Web Research MCP Server

A controlled web research MCP server that gives AI agents the ability to search the web, fetch pages, extract content and links, and save structured research reports — all with built-in rate limiting and no paid API dependencies.

## Tools

| Tool | Description | Inputs |
|---|---|---|
| `search_web` | Search the web (DuckDuckGo) | `query`, `max_results` (default 5) |
| `fetch_url` | Fetch raw page content | `url`, `max_length` (default 10000) |
| `summarize_page` | Extract meaningful text from a page | `url`, `max_sentences` (default 20) |
| `extract_links` | Extract all links from a page | `url`, `filter_domain` (optional) |
| `save_research_report` | Save findings as a JSON report to disk | `title`, `url`, `findings`, `tags` (optional) |

## Rate Limiting

- **20 requests per minute** total across all tools (token-bucket algorithm).
- Exceeding the limit returns a clear error message.
- Rate limit resets continuously — tokens refill over the 60-second window.

## Ethical Use

- All requests include a descriptive `User-Agent` header (`StealthO-MCP-Research/1.0`).
- Only `http` and `https` URLs are accepted; local files and other schemes are rejected.
- Rate limits prevent unintentional flooding of target servers.
- Built for research assistance — not for scraping, crawling, or abusive data collection.

## Architecture

```
Dockerfile          →  Builds a minimal python:3.11-slim image
requirements.txt    →  mcp, httpx, beautifulsoup4, pydantic
src/server.py       →  FastMCP server with all 5 tools
tests/test_server.py →  Pytest suite for validation, rate limiting, and imports
```

The server communicates over **stdio** only (standard MCP transport). No HTTP server is exposed.

## Build & Run

```bash
# Build
docker build -t stealtho-web-research .

# Run with MCP host
docker run -i --rm -v /path/to/workspace:/workspace stealtho-web-research
```

Or without Docker:

```bash
pip install -r requirements.txt
python -m src.server
```

## Test

```bash
pip install pytest pytest-anyio
pytest tests/ -v
```

## Dependencies

- `mcp` — Model Context Protocol Python SDK
- `httpx` — Async HTTP client
- `beautifulsoup4` — HTML parsing and text extraction
- `pydantic` — Data validation (used by MCP SDK)

No paid APIs or third-party search keys are required.
