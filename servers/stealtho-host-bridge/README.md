# StealthO Host Bridge — MCP Server

> **The main StealthO MCP** — a Docker-isolated MCP server that executes **real commands on your Windows machine** via a lightweight host agent. Replaces unreliable agent handoffs with standard MCP protocol.

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│  Docker Container (stealtho/host-bridge-mcp)             │
│                                                          │
│  ┌──────────────────────────────────────────────────┐    │
│  │  MCP Server (FastMCP)                            │    │
│  │  • 29+ tools with proper JSON Schema             │    │
│  │  • Dynamic plugin loader (drop .py into tools/)  │    │
│  │  • stdio mode (CLI agents)                       │    │
│  │  • SSE mode (port 8910, network agents)          │    │
│  └──────────┬───────────────────────────────────────┘    │
│             │                                             │
│  ┌──────────▼──────────┐   ┌──────────────────────────┐  │
│  │ Docker socket        │   │ HTTP → host.docker.int.  │  │
│  │ (in-container tools) │   │ (host agent proxy)       │  │
│  └─────────────────────┘   └───────────┬──────────────┘  │
└──────────────────────────────────────────┼───────────────┘
                                           │
                              ┌────────────▼──────────────┐
                              │  Host Agent (Windows)      │
                              │  • Executes real commands  │
                              │  • Git on Windows          │
                              │  • Filesystem operations   │
                              │  • PowerShell/cmd          │
                              │  • Process management      │
                              └───────────────────────────┘
```

## Quick Start

### 1. Start the Host Agent (Windows)

```batch
cd StealthO-MCP-Hub\servers\stealtho-host-bridge
start-host-agent.bat
```
Or: `python host-agent\host_agent.py --port 8912`

### 2. Start the MCP Server (Docker)

```bash
docker run -i --rm \
  -e HOST_AGENT_URL=http://host.docker.internal:8912 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  stealtho/host-bridge-mcp:latest
```

### 3. Connect any MCP-compatible agent

Any agent supporting MCP (Hermes, Claude Code, OpenCode, Codex, Cursor, etc.) connects via:
- **stdio**: Pipe subprocess to `docker run -i --rm stealtho/host-bridge-mcp:latest`
- **SSE**: `http://localhost:8910/sse`

## Available Tools (29 total)

### Host Shell (executes on YOUR Windows machine)
| Tool | Description |
|------|-------------|
| `host_shell` | Execute any shell command on Windows |
| `host_shell_powershell` | Execute PowerShell script on Windows |

### Host Git (runs git on YOUR machine)
| Tool | Description |
|------|-------------|
| `git_run` | Arbitrary git command |
| `git_status` | Working tree status |
| `git_log` | Commit log |
| `git_diff` | Show diff |
| `git_commit` | Stage + commit |
| `git_push` | Push to remote |
| `git_branch` | List branches |
| `git_clone` | Clone repo |

### Host Filesystem (reads/writes YOUR files)
| Tool | Description |
|------|-------------|
| `host_read_file` | Read file with pagination |
| `host_write_file` | Write/overwrite file |
| `host_search_files` | Grep or find files |
| `host_list_dir` | List directory |
| `host_mkdir` | Create directory |
| `host_delete` | Delete file/dir |
| `host_copy` | Copy file/dir |
| `host_move` | Move file/dir |
| `host_stat` | File metadata |

### Docker (in-container, via mounted socket)
| Tool | Description |
|------|-------------|
| `docker_ps` | List containers |
| `docker_images` | List images |
| `docker_logs` | Container logs |
| `docker_start/stop/restart` | Container lifecycle |
| `docker_exec` | Exec in container |
| `docker_inspect` | Full metadata |
| `docker_run` | One-shot container |

## Extending with New Tools

1. Create a file in `src/tools/your_tools.py`
2. Export a `register_tools()` function
3. Call `register_tool(name, description, input_schema, handler)` from the registry

**Example:**
```python
from src.registry import register_tool

async def my_handler(url: str) -> str:
    import httpx
    async with httpx.AsyncClient() as client:
        r = await client.get(url)
        return r.text

def register_tools():
    register_tool(
        name="fetch_url",
        description="Fetch a URL and return its content",
        input_schema={
            "type": "object",
            "properties": {
                "url": {"type": "string", "description": "URL to fetch"},
            },
            "required": ["url"],
        },
        handler=my_handler,
    )
```

That's it! The tool is automatically discoverable and registered on next container start.

## Connecting to StealthO-MCP-Hub Gateway

The server is already registered in:
- `docker-compose.yml` as `stealtho-host-bridge`
- `catalogs/stealtho-custom.yaml` as `stealtho-host-bridge`
- `registry/registry.yaml` as `stealtho-host-bridge`

Run: `docker compose up -d stealtho-host-bridge`

## Security Model

- **MCP Server**: Runs in isolated Docker container
- **Host Agent**: Runs on Windows, listens on `localhost:8912` only
- **No network exposure**: Host agent binds to 0.0.0.0 by default (change to 127.0.0.1 for tighter security)
- **No secrets in container**: All auth goes through environment variables
- **Tool access control**: Host agent executes whatever command it receives — secure your network

## Host Agent API

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/info` | GET | System information |
| `/execute` | POST | Run shell command |
| `/execute/powershell` | POST | Run PowerShell script |
| `/git` | POST | Run git command |
| `/fs/read` | POST | Read file |
| `/fs/write` | POST | Write file |
| `/fs/search` | POST | Search files |
| `/fs/list` | POST | List directory |
| `/fs/mkdir` | POST | Create directory |
| `/fs/delete` | POST | Delete file/dir |
| `/fs/copy` | POST | Copy file/dir |
| `/fs/move` | POST | Move file/dir |
| `/fs/stat` | POST | File metadata |
| `/process/list` | POST | List processes |
| `/process/start` | POST | Start background process |