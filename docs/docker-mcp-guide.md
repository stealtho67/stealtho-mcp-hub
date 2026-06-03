# Docker MCP Toolkit Guide

## What Is Docker MCP Toolkit?

**Docker MCP Toolkit** is a Docker Desktop extension that lets you run MCP servers as Docker containers. It provides:

1. **`docker mcp` CLI** — a command-line tool for managing MCP servers
2. **Gateway mode** — a single entry point that routes to multiple MCP server containers
3. **Container lifecycle** — automatic container start/stop for MCP servers

Docker MCP Toolkit is available in **Docker Desktop 4.38+**.

## What It Is NOT

- It is **not** a replacement for MCP itself — MCP is the protocol, Docker MCP is a way to run MCP servers
- It is **not** a general Docker management tool — it only handles MCP servers
- It is **not** required to run MCP servers — you can run MCP servers directly with `node server.py` or `python server.py`, but Docker isolation provides security and dependency management benefits

## How to Enable It

1. Open **Docker Desktop**
2. Click the **gear icon** (Settings)
3. Go to **Extensions**
4. Find **MCP Toolkit** (or **Docker MCP**)
5. Toggle to **Enabled**
6. Click **Apply & Restart**
7. Verify: `docker mcp version`

## Available Commands

### Core Commands

```
docker mcp version               # Show version
docker mcp gateway run           # Start the gateway
docker mcp server list           # List running MCP servers
docker mcp server inspect        # Inspect a specific MCP server
docker mcp server logs           # View server logs
docker mcp tool list             # List available tools from gateway
```

### Gateway Run Options

```
docker mcp gateway run \
  --transport <stdio|sse>        # Transport mode (default: stdio)
  --catalog <path>               # Path to catalog YAML
  --registry <path>              # Path to registry YAML
  --port <number>                # Port for SSE mode (default: 8811)
  --log-level <level>            # Log level: debug, info, warn, error
```

### Examples

```powershell
# Start gateway in stdio mode (for local agents)
docker mcp gateway run --transport stdio --catalog .\catalogs\stealtho-custom.yaml --registry .\registry\registry.yaml

# Start gateway in SSE mode (for network agents)
docker mcp gateway run --transport sse --catalog .\catalogs\stealtho-custom.yaml --registry .\registry\registry.yaml --port 8811

# List servers the gateway knows about
docker mcp server list

# List all available tools
docker mcp tool list
```

## How It Works

1. **docker mcp gateway run** reads the catalog and registry YAML files
2. It starts Docker containers for MCP servers that are not running
3. It exposes a single MCP endpoint (stdio or SSE)
4. When an agent calls a tool, the gateway routes to the correct container
5. When the gateway stops, it can optionally stop the server containers

## Gateway Mode vs Direct Mode

### Gateway Mode (Recommended)
- Single endpoint for all tools
- Centralized catalog and registry
- Auto-routing to correct containers
- Used by: StealthO MCP Hub

### Direct Mode
- Each MCP server runs independently
- Each needs its own MCP configuration
- No central routing
- Used by: individual projects, testing

## Why We Use Gateway Mode

The StealthO MCP Hub uses **gateway mode** because:
- Multiple agents share the same tool infrastructure
- A single catalog defines all available tools
- A single registry manages all server connections
- Adding a new server means updating one YAML file, not reconfiguring every agent
- Docker containers provide isolation and clean dependency management

## Limitations

- SSE mode has no built-in authentication
- Gateway mode requires all servers to be Docker containers
- Docker MCP Toolkit is Docker Desktop-specific (not available in Docker Engine only)
- Windows path handling can be tricky (use absolute paths with forward slashes)
