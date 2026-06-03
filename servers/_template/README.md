# StealthO MCP Server Template

## What is an MCP Server?

The **Model Context Protocol (MCP)** is an open standard that enables AI agents to interact with external tools, data sources, and services through a standardized interface. An MCP server exposes a set of **tools** (functions) that an AI agent can discover and invoke at runtime.

Each tool has:
- A **name** and **description** so the agent understands what it does
- An **input schema** (JSON Schema / Pydantic model) defining the parameters the tool accepts
- An **output** that the agent receives after execution

StealthO MCP servers run inside **Docker containers** for isolation, security, and reproducibility. The host system communicates with each container via **stdio** — the MCP protocol is tunneled over standard input/output streams.

## Template Structure

```
servers/_template/
├── Dockerfile              # Multi-stage build for a Python MCP server
├── requirements.txt        # Python dependencies
├── server-config.yaml      # Gateway registration config
├── health_check.sh         # Quick-start verification script
├── src/
│   └── server.py           # Main MCP server implementation
└── tests/
    └── test_server.py      # Pytest-based test suite
```

## Step-by-Step Creation Guide

### 1. Copy the template

```bash
cp -r servers/_template servers/your-server-name
```

### 2. Define your tools

Edit `src/server.py`. Replace the example `hello_world` tool with your own. Each tool is a Python async function decorated with `@app.tool()`:

```python
@app.tool()
async def my_tool(param1: str, param2: int = 0) -> str:
    """Description the agent sees when choosing this tool."""
    # Your logic here
    return result
```

Use Pydantic models for complex input/output schemas:

```python
from pydantic import BaseModel

class MyInput(BaseModel):
    query: str
    limit: int = 10
```

### 3. Update requirements

Add any additional Python packages to `requirements.txt`. Keep the image small — prefer standard library solutions where possible.

### 4. Write tests

Add tests to `tests/test_server.py`. At minimum:
- Test that the server module imports cleanly
- Test each tool with valid input
- Test each tool with invalid/missing input (error handling)

Run tests with:

```bash
docker build -t stealtho/your-server-mcp:latest -f servers/your-server-name/Dockerfile servers/your-server-name
docker run --rm -i stealtho/your-server-mcp:latest
```

### 5. Register in the catalog

Add your server entry to `catalogs/stealtho-custom.yaml`:

```yaml
your-server-name:
  description: What your server does.
  title: StealthO Your Server Name
  type: server
  image: stealtho/your-server-mcp:latest
  tools:
    - name: tool_one
    - name: tool_two
```

### 6. Enable in the registry

Add an entry to `registry/registry.yaml`:

```yaml
your-server-name:
  enabled: true
  catalog: stealtho-custom
```

### 7. Build and test

```bash
cd servers/your-server-name
docker build -t stealtho/your-server-mcp:latest .
docker run --rm -i stealtho/your-server-mcp:latest
```

Pass a JSON MCP request to verify:

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | docker run --rm -i stealtho/your-server-mcp:latest
```

## Testing

### Unit tests

```bash
cd servers/your-server-name
pip install -r requirements.txt
pip install pytest
pytest tests/
```

### Container health check

```bash
bash servers/your-server-name/health_check.sh
```

### Registry integration

```bash
python scripts/validate-registry.py
```

## Best Practices

- **One tool per responsibility** — keep tools focused and composable
- **Descriptive names and docs** — the agent relies on your tool names and descriptions to decide what to call
- **Validate inputs early** — fail fast with clear error messages
- **Log to stdout** — container logs are collected from stdout
- **Keep images small** — use `python:3.11-slim` and avoid unnecessary packages
- **Pin dependency versions** — avoid surprise breakage from upstream changes

## Registration

After building and testing your server image:

1. Push the image to your registry: `docker push stealtho/your-server-mcp:latest`
2. Update `catalogs/stealtho-custom.yaml` with the tool list
3. Enable in `registry/registry.yaml`
4. Restart the gateway: `docker-compose restart gateway`
5. Verify: `docker-compose logs gateway | grep "your-server-name"`
