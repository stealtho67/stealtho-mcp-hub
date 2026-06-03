# Agent Connection Guide — StealthO MCP Server Hub

This guide explains how to connect various AI agents to the StealthO MCP Gateway.

---

## How OpenCode Connects

OpenCode connects to MCP servers via its `opencode.json` configuration file. It supports **stdio mode** (default) which spawns the gateway as a subprocess.

### Configuration

Create or edit `opencode.json` in your project root:

```json
{
  "mcpServers": {
    "stealtho-mcp-gateway": {
      "command": "docker",
      "args": [
        "mcp",
        "gateway",
        "run",
        "--transport",
        "stdio",
        "--catalog",
        "./catalogs/stealtho-custom.yaml",
        "--registry",
        "./registry/registry.yaml"
      ]
    }
  }
}
```

### How It Works

1. OpenCode starts → reads `opencode.json`
2. OpenCode spawns: `docker mcp gateway run --transport stdio --catalog ... --registry ...`
3. The gateway connects to Docker, starts MCP server containers
4. Gateway advertises available tools to OpenCode
5. OpenCode calls tools → gateway routes to the right container
6. When OpenCode exits, the gateway process ends

### Verify Connection

Inside OpenCode, run:
```
<mcp>list_tools</mcp>
```

You should see all tools from registered servers. If tools are missing, check the gateway logs.

---

## How Codex Connects

Codex (Anthropic's coding agent) supports MCP through its Codex MCP configuration.

### Configuration

Create or edit `~/.codex/mcp.json`:

```json
{
  "servers": {
    "stealtho-mcp-gateway": {
      "type": "command",
      "command": "docker",
      "args": [
        "mcp",
        "gateway",
        "run",
        "--transport",
        "stdio",
        "--catalog",
        "C:\\AI-Agent-Workspace\\StealthO-MCP-Hub\\catalogs\\stealtho-custom.yaml",
        "--registry",
        "C:\\AI-Agent-Workspace\\StealthO-MCP-Hub\\registry\\registry.yaml"
      ]
    }
  }
}
```

> **Note:** Codex requires absolute paths for catalog and registry.

### Using with Codex

When running Codex from the `StealthO-MCP-Hub` directory, Codex will automatically find and load the MCP server configuration.

---

## How Claude Desktop Connects

Claude Desktop supports MCP natively through its `claude_desktop_config.json`.

### Configuration

```json
{
  "mcpServers": {
    "stealtho-mcp-gateway": {
      "command": "docker",
      "args": [
        "mcp",
        "gateway",
        "run",
        "--transport",
        "stdio",
        "--catalog",
        "C:\\AI-Agent-Workspace\\StealthO-MCP-Hub\\catalogs\\stealtho-custom.yaml",
        "--registry",
        "C:\\AI-Agent-Workspace\\StealthO-MCP-Hub\\registry\\registry.yaml"
      ]
    }
  }
}
```

### Location
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Linux: `~/.config/Claude/claude_desktop_config.json`

---

## How SSE Clients Connect

If multiple agents need to share the same gateway instance, use SSE mode.

### Start the Gateway in SSE Mode

```powershell
.\scripts\start-sse.ps1
```

This starts the gateway on `http://localhost:8811`.

### Client Configuration (SSE)

```json
{
  "mcpServers": {
    "stealtho-mcp-gateway": {
      "type": "sse",
      "url": "http://localhost:8811/sse"
    }
  }
}
```

### Security Warning

SSE mode exposes the gateway on your network. Only use on trusted, local networks. Do not expose to the public internet.

---

## How to Confirm Tools Are Visible

After connecting, verify tools are available:

**OpenCode:**
```
<mcp>list_tools</mcp>
```

**Claude Desktop:**
Look for the hammer icon in the bottom right — it should show a numbered badge indicating available tools.

**Any MCP client:**
Use the `list_tools` or `tools/list` call to see available tools.

---

## How to Restart After Changes

Whenever you modify catalogs, registry, or server code:

```powershell
.\scripts\restart.ps1
```

This stops and restarts the gateway. Your agent will need to reconnect.

For server code changes:
```powershell
.\scripts\rebuild.ps1
```

---

## How to Diagnose Missing Tools

If tools are not showing up:

1. **Check the gateway is running:**
   ```powershell
   docker ps | findstr gateway
   ```

2. **Check gateway logs for errors:**
   ```powershell
   docker logs stealtho-mcp-gateway
   ```

3. **Run full diagnostics:**
   ```powershell
   .\scripts\diagnose.ps1
   ```

4. **Validate catalog and registry:**
   ```powershell
   .\scripts\test-all.ps1
   ```

5. **Rebuild and restart:**
   ```powershell
   .\scripts\rebuild.ps1
   .\scripts\restart.ps1
   ```
