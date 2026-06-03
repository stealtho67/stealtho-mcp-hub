# Architecture — StealthO MCP Server Hub

## Overview

The StealthO MCP Server Hub follows a **hub-and-spoke** architecture with **Docker isolation** at its core. A single **MCP Gateway** routes tool calls from AI agents to purpose-built **MCP servers**, each running in its own Docker container.

## One Gateway, Many Isolated Servers

```
┌─────────────────────────────────────────────────────────┐
│                    AI Agent Layer                        │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │ OpenCode │ │  Codex   │ │  Claude  │ │  Hermes  │  │
│  │(Primary) │ │ (DM)     │ │ (Coding) │ │(Strat)   │  │
│  └─────┬────┘ └─────┬────┘ └─────┬────┘ └─────┬────┘  │
│        │            │            │            │        │
└────────┼────────────┼────────────┼────────────┼────────┘
         │            │            │            │
         └────────────┼────────────┼────────────┘
                      │ MCP Protocol (stdio or SSE)
                      ▼
         ┌─────────────────────────┐
         │    Docker MCP Gateway   │
         │    (mcp-gateway:8811)    │
         └────────┬────┬────┬──────┘
                  │    │    │
    ┌─────────────┘    │    └─────────────┐
    ▼                  ▼                  ▼
┌──────────┐    ┌────────────┐    ┌──────────────┐
│Container │    │ Container  │    │  Container   │
│ Filesys  │    │ WebSearch  │    │  GitHub API  │
│ Safe     │    │            │    │              │
└──────────┘    └────────────┘    └──────────────┘
```

### Core Principle

**Every MCP server runs in its own Docker container.** This provides:
- **Security** — a compromised server cannot access other servers or the host
- **Dependency isolation** — each server has its own runtime, libraries, Python/node versions
- **Resource limits** — per-container CPU/memory restrictions
- **Clean teardown** — containers are ephemeral; restarting is a `docker compose up` away

## Hub-and-Spoke Model

### The Hub: OpenCode (Center / Coordinator)

OpenCode serves as the **primary orchestrator** in the StealthO pipeline:
- Connects to the MCP Gateway directly (stdio mode)
- Has access to all MCP servers through the gateway
- Coordinates multi-agent workflows
- Manages infrastructure (Docker, filesystem, secrets)
- Acts as the system engineer

### The Spokes: Task-Specific Agents

| Agent | Role | Tool Access |
|-------|------|-------------|
| **Codex** | DM sending, content distribution | filesystem-safe, game-clipper-tools |
| **Claude Code** | Coding and software engineering | filesystem-safe, github-tools, web-research |
| **Hermes** | Strategy, research, lead gen | agent-workspace, web-research, youtube-transcript |
| **Agent Zero** | Autonomous task execution | agent-workspace, stealtho-project-tools |

All agents connect through the gateway. They do not manage containers directly — OpenCode handles infrastructure.

## MCP Transport Modes

### stdio (Local — Default)

- Agent spawns the gateway as a subprocess
- Communication via stdin/stdout pipes
- No network exposure
- Lower latency
- **Recommended for all local development**

```
Agent Process ──stdin──► Gateway Process
              ◄──stdout──
```

### SSE (Network — Optional)

- Gateway runs as an HTTP server on localhost:8811
- Agents connect via HTTP POST/GET to SSE endpoints
- Enables multiple agents to share one gateway
- Higher latency
- **Use only on trusted, local networks**

```
Agent A ──HTTP──► Gateway (:8811)
Agent B ──HTTP──► Gateway (:8811)
```

## Catalog + Registry System

### Catalog (`catalogs/stealtho-custom.yaml`)

The catalog is a YAML file that **defines what servers are available** and what tools they expose. It acts as the manifest for the gateway.

```yaml
version: "1"
catalogs:
  - name: stealtho-custom
    description: StealthO custom MCP servers
    servers:
      - name: filesystem-safe
        description: Safe sandboxed filesystem access
        tools:
          - read_file
          - write_file
          - list_directory
```

The gateway reads the catalog to know which tools to advertise to connected agents.

### Registry (`registry/registry.yaml`)

The registry is a YAML file that **maps server names to their runtime configuration** — Docker images, environment variables, ports, etc.

```yaml
version: "1"
servers:
  filesystem-safe:
    type: docker
    image: stealtho/filesystem-safe-mcp:latest
    command: ["python", "server.py"]
```

The gateway uses the registry to know how to start and connect to each server container.

### How They Work Together

1. Agent connects to gateway
2. Gateway reads catalog → knows what tools exist
3. Gateway reads registry → knows how to reach each server
4. Agent calls a tool (e.g., `read_file`)
5. Gateway routes the call to the correct Docker container
6. Container processes the request and returns the result
7. Gateway passes the result back to the agent

## Secrets Management

Secrets are managed through a layered approach:

| Layer | Method | Example |
|-------|--------|---------|
| **Environment** | `.env` file (gitignored) | `GITHUB_TOKEN=ghp_xxx` |
| **Docker** | Environment variables passed to containers | `- GITHUB_TOKEN=${GITHUB_TOKEN}` |
| **Files** | `secrets/` directory (gitignored) | `secrets/github-token.txt` |
| **Git** | Never committed, checked by `check-secrets.ps1` | `.gitignore` blocks `.env` |

The gateway does **not** handle secrets itself — they are passed through to the relevant MCP server containers.

## Workspace Mount Strategy

The `workspace/` directory is the shared filesystem for all agents:

| Server | Mount | Mode |
|--------|-------|------|
| filesystem-safe | `/workspace` | **Read-only** |
| agent-workspace | `/workspace` | Read-write |
| game-clipper-tools | `/workspace` | Read-write |
| stealtho-project-tools | `/workspace` | Read-write |

- **No full-disk mounts** — never mount `C:\` or `/` into containers
- **Read-only by default** — filesystem-safe is mounted `:ro` to prevent accidental writes
- **Workspace is the boundary** — all agent file operations must stay within `/workspace`

## Safety Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Safety Layers                             │
├─────────────────────────────────────────────────────────────┤
│ 1. Docker Isolation — each server in its own container      │
│ 2. Read-Only Mounts — filesystem-safe is :ro by default     │
│ 3. No Full-Disk Mounts — never mount host root              │
│ 4. No Credential Files — secrets via env vars only          │
│ 5. Local-Only Transport — stdio default, SSE localhost      │
│ 6. Catalog Control — only registered servers are started    │
│ 7. Audit Logging — all tool calls logged to logs/           │
│ 8. Approval Gates — dangerous tools flagged for review      │
└─────────────────────────────────────────────────────────────┘
```

## Diagram Description

High-level text diagram showing:
- Top: AI Agent Layer (OpenCode, Codex, Claude, Hermes, Agent Zero)
- Middle: MCP Gateway (single router, port 8811)
- Bottom: Docker containers (filesystem-safe, agent-workspace, youtube-transcript, github-tools, web-research, docker-control, game-clipper-tools, stealtho-project-tools)
- Left-to-right: data flow from agent through gateway to containers and back
- Each container labeled with its image name and isolation boundary
