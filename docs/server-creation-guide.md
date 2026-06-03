# Server Creation Guide — StealthO MCP Server Hub

This guide explains how to create a new MCP server for the StealthO Hub.

## Prerequisites

- Docker Desktop with MCP Toolkit
- Understanding of MCP protocol basics
- Python 3.12+ or Node.js 20+ (for local testing)
- Familiarity with the tool you're wrapping (API, library, etc.)

## Step-by-Step Process

### Step 1: Copy the Template

```powershell
Copy-Item -Recurse .\servers\_template .\servers\your-server-name
```

### Step 2: Name Your Server

Use kebab-case: `your-server-name`

### Step 3: Edit Server Source

Inside `servers/your-server-name/`, you'll find:

```
servers/your-server-name/
├── server.py           # MCP server implementation
├── requirements.txt    # Python dependencies
├── Dockerfile          # Container build instructions
└── README.md          # Server-specific docs
```

**Edit `server.py`** to implement your tools:

```python
from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio

# Create the server
server = Server("your-server-name")

# Define a tool
@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    return [
        Tool(
            name="your_tool_name",
            description="What your tool does",
            inputSchema={
                "type": "object",
                "properties": {
                    "param1": {
                        "type": "string",
                        "description": "Description of param1"
                    }
                },
                "required": ["param1"]
            }
        )
    ]

# Implement the tool
@server.call_tool()
async def handle_call_tool(
    name: str, arguments: dict
) -> list[TextContent]:
    if name == "your_tool_name":
        result = await your_implementation(arguments)
        return [TextContent(type="text", text=json.dumps(result))]
    raise ValueError(f"Unknown tool: {name}")

async def main():
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="your-server-name",
                server_version="0.1.0"
            )
        )

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

### Step 4: Update Requirements

Add your dependencies to `requirements.txt`:

```
mcp>=1.0.0
httpx>=0.28.0
<your-dependencies>
```

### Step 5: Update Dockerfile (If Needed)

The template Dockerfile is:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py .

CMD ["python", "server.py"]
```

Modify only if you need additional system dependencies.

### Step 6: Add Catalog Entry

Edit `catalogs/stealtho-custom.yaml`:

```yaml
version: "1"
catalogs:
  - name: stealtho-custom
    description: StealthO custom MCP servers
    servers:
      - name: filesystem-safe
        ...existing entries...

      - name: your-server-name
        description: What your server does
        tools:
          - your_tool_name
          - another_tool
```

### Step 7: Update Registry

Edit `registry/registry.yaml`:

```yaml
version: "1"
servers:
  filesystem-safe:
    ...existing entries...

  your-server-name:
    type: docker
    image: stealtho/your-server-name-mcp:latest
    command: ["python", "server.py"]
    env:
      - YOUR_API_KEY
```

### Step 8: Build the Docker Image

```powershell
docker build -t stealtho/your-server-name-mcp:latest ./servers/your-server-name
```

### Step 9: Test the Server

```powershell
# Test individually
docker run --rm stealtho/your-server-name-mcp:latest

# Run full test suite
.\scripts\test-all.ps1
```

### Step 10: Add Health Check (Recommended)

Add to your `server.py`:

```python
# Health check endpoint (called by gateway)
@server.list_tools()
async def handle_list_tools() -> list[Tool]:
    ...
```

Or add an HTTP health endpoint if using SSE transport:

```python
@server.route("/health")
async def health():
    return {"status": "ok"}
```

### Step 11: Document Secrets Needed

Add the required secrets to:
1. `.env.example` — with `replace_me` value
2. `check-secrets.ps1` — add to the secret list
3. This server's `README.md` — describe each secret

## Tool Design Guidelines

### Naming
- Use snake_case: `search_web`, `get_transcript`
- Prefix with domain if ambiguous: `github_create_repo`
- Be consistent with existing server naming

### Parameters
- Use descriptive parameter names
- Provide clear descriptions
- Mark required parameters
- Set sensible defaults where possible

### Responses
- Return structured JSON
- Include error messages in results
- Keep responses concise (agents have limited context)
- Never expose secrets in responses

### Error Handling
- Catch all exceptions
- Return meaningful error messages
- Log errors server-side
- Never crash the server process

## Testing Checklist

- [ ] Server starts without errors
- [ ] All tools are listed in catalog
- [ ] Registry entry is correct
- [ ] Docker image builds
- [ ] Docker container runs
- [ ] Tools return expected results
- [ ] Error cases are handled
- [ ] Secrets are read from environment
- [ ] No secrets in output
- [ ] Works with gateway (stdio mode)

## Server Template Reference

See `servers/_template/` for the starting point.

Includes:
- `server.py` — skeleton with tool registration pattern
- `requirements.txt` — with `mcp` and `httpx`
- `Dockerfile` — Python 3.12 slim
- `README.md` — server-specific documentation template
