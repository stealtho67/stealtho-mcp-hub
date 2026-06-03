# Codex Usage Guide — StealthO MCP Server Hub

## Overview

Codex (Anthropic's coding AI) connects to the StealthO MCP Hub as a **secondary agent**. Its primary responsibilities are DM sending and content distribution through the pipeline.

Codex has **limited tool access** compared to OpenCode. It can use:
- **filesystem-safe** — reading/writing files in the workspace
- **game-clipper-tools** — managing game clips for content

## How to Connect

### Option 1: Via OpenCode (Recommended)

OpenCode manages Codex sessions and handles tool routing. Codex does not connect to the gateway directly — it receives tool access through OpenCode's coordination.

### Option 2: Direct Connection

If running Codex independently, configure `~/.codex/mcp.json`:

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

> **Note:** Use absolute paths for catalog and registry when configuring from outside the Hub directory.

## Available Tools

### filesystem-safe

Codex can read and write files in the workspace:

```json
{
  "tools": [
    {
      "name": "read_file",
      "description": "Read file contents from the workspace"
    },
    {
      "name": "write_file",
      "description": "Write content to a file in the workspace"
    },
    {
      "name": "list_directory",
      "description": "List files and directories in the workspace"
    },
    {
      "name": "search_files",
      "description": "Search for files by pattern"
    }
  ]
}
```

### game-clipper-tools

Codex can manage game clips:

```json
{
  "tools": [
    {
      "name": "list_clips",
      "description": "List all recorded game clips"
    },
    {
      "name": "get_clip_info",
      "description": "Get metadata about a specific clip"
    },
    {
      "name": "export_clip",
      "description": "Export a clip to a specified format"
    }
  ]
}
```

## Workflow Examples

### Reading Content for DM Campaigns

```
1. Use list_directory to find campaign files
2. Use read_file to review campaign content
3. Process and prepare content for distribution
```

### Managing Game Clips

```
1. Use list_clips to find available clips
2. Use get_clip_info to review clip metadata
3. Use export_clip to prepare clips for content
```

## Configuration Tips

- Codex works best with **stdio mode** (gateway spawned as subprocess)
- Absolute paths with forward slashes work best on Windows: `C:/AI-Agent-Workspace/...`
- Set `LOG_LEVEL=error` in `.env` to reduce noise from gateway
- Logs are available in the `logs/` directory
