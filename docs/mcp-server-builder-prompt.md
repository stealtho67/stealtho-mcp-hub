# MCP Server Builder Prompt

Use this prompt when Kendall says: **"Build me an MCP server for X"**

## The Builder Process

Follow this structured process to design, implement, and deploy a new MCP server.

---

## Step 1: Clarify Requirements

Ask these questions before writing any code:

### What external service or API does this server wrap?
- What is the service name and URL?
- Does it have a REST API? GraphQL? SDK?
- What version of the API is available?

### What specific tools should this server expose?
List each tool with:
- Name (snake_case)
- What it does (one sentence)
- Parameters (name, type, description, required/optional)
- What it returns

### What authentication / secrets are needed?
- API keys? OAuth tokens? Basic auth?
- Where do these secrets live (.env, file, vault)?
- Are there rate limits or usage quotas?

### What are the safe actions?
- Read-only operations (data fetching, searching)
- Idempotent operations
- Operations with no side effects

### What are the dangerous actions?
- Write operations (creating, updating, deleting)
- Operations that cost money
- Operations that affect other users
- Operations with irreversible consequences

### What data does this server access?
- User data? Public data? Internal data?
- Does it read from the filesystem?
- Does it need network access?

### What are the rate limits?
- Requests per minute/hour/day
- Concurrent connection limits
- Payload size limits

### How should testing work?
- Unit tests?
- Integration tests with real API?
- Mock responses for offline testing?

---

## Step 2: Design the Server

After getting answers, design the server:

### Create These Files

| File | Content |
|------|---------|
| `servers/<name>/server.py` | MCP server implementation |
| `servers/<name>/requirements.txt` | Python dependencies |
| `servers/<name>/Dockerfile` | Container build |
| `servers/<name>/README.md` | Server docs |

### Server Implementation Template

```python
"""
MCP Server: {name}
Description: {description}
Secrets: {list of env vars}
"""

import os
import json
from typing import Any
import httpx
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.types import Tool, TextContent
import mcp.server.stdio

server = Server("{name}")

# ── Configuration ──────────────────────────────────
API_BASE_URL = os.getenv("API_BASE_URL", "https://api.example.com/v1")
API_KEY = os.getenv("API_KEY", "")
LOG_LEVEL = os.getenv("LOG_LEVEL", "info")

# ── Tool Definitions ──────────────────────────────

@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    return [
        Tool(
            name="tool_one",
            description="Does something useful",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    }
                },
                "required": ["query"]
            }
        ),
    ]

# ── Tool Implementations ──────────────────────────

@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict
) -> list[TextContent]:
    if name == "tool_one":
        result = await tool_one_impl(arguments)
        return [TextContent(type="text", text=json.dumps(result))]
    raise ValueError(f"Unknown tool: {name}")

async def tool_one_impl(params: dict) -> dict:
    """Implement tool_one logic."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{API_BASE_URL}/endpoint",
                params={"q": params["query"]},
                headers={"Authorization": f"Bearer {API_KEY}"}
            )
            response.raise_for_status()
            return response.json()
    except Exception as e:
        return {"error": str(e)}

# ── Main ───────────────────────────────────────────

async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="{name}",
                server_version="0.1.0"
            )
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

---

## Step 3: Implement and Test

1. Write the server code
2. Add dependencies to `requirements.txt`
3. Test locally: `python servers/{name}/server.py`
4. Build: `docker build -t stealtho/{name}-mcp:latest servers/{name}`
5. Test container: `docker run --rm stealtho/{name}-mcp:latest`

---

## Step 4: Register the Server

1. Add to `catalogs/stealtho-custom.yaml`:
```yaml
- name: {name}
  description: {description}
  tools:
    - tool_one
```

2. Add to `registry/registry.yaml`:
```yaml
{name}:
  type: docker
  image: stealtho/{name}-mcp:latest
  command: ["python", "server.py"]
  env:
    - API_KEY
```

3. Add secrets to `.env.example`:
```
API_KEY=replace_me
```

---

## Step 5: Update Scripts

1. Add to `scripts/check-secrets.ps1` if new secrets
2. Add service to `docker-compose.yml` if needed
3. Update docs: `docs/opencode-usage.md` if it adds major new tools

---

## Step 6: Final Checks

- [ ] Server starts without errors
- [ ] All tools work with real API
- [ ] Errors are handled gracefully
- [ ] Secrets are read from environment
- [ ] No secrets in output
- [ ] Docker image builds
- [ ] Gateway can route to server
- [ ] Tools appear in agent's tool list

---

## Quick Reference

```powershell
# Copy template
Copy-Item -Recurse .\servers\_template .\servers\my-server

# Build image
docker build -t stealtho/my-server-mcp:latest .\servers\my-server

# Test container
docker run --rm stealtho/my-server-mcp:latest

# Restart gateway
.\scripts\restart.ps1

# Test everything
.\scripts\test-all.ps1
```
