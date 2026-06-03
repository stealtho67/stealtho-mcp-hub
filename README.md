# StealthO MCP Hub

<div align="center">

**Docker-Isolated MCP Server Infrastructure for AI Agents**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![MCP](https://img.shields.io/badge/MCP-Protocol-7B2FF7)](https://modelcontextprotocol.io/)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-Ready-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

**Centralized, secure, and shared tool infrastructure for any MCP-compatible AI agent.**

</div>

---

## Overview

The **StealthO MCP Hub** is a Docker-isolated infrastructure layer that provides **MCP servers** (Model Context Protocol tools) to AI coding agents. Instead of each agent needing its own ad-hoc tool setup, the Hub provides a consistent, secure, and shared tool layer that any compatible agent can use.

### Key Features

- **One Gateway** -- Single point of access for all tools via stdio or SSE transport
- **Docker Isolation** -- Every server runs in its own container for security and reproducibility
- **Shared Infrastructure** -- Works with OpenCode, Codex, Claude Code, Claude Desktop, Cursor, Windsurf, VS Code Copilot, Hermes, Agent Zero, and any MCP-compatible client
- **Centralized Config** -- Catalogs, registries, secrets, and logs managed in one place
- **Hot-Reloadable Servers** -- Add or remove servers without restarting your agent
- **Command Center** -- Web dashboard for monitoring, management, and approvals
- **Extensible Architecture** -- Easy template for adding new MCP servers

---

## Architecture

```
                    +-------------------------+
                    |    Your AI Agent         |
                    |  (OpenCode / Codex /     |
                    |   Claude Code / Hermes / |
                    |   Agent Zero / VS Code)  |
                    +------------+------------+
                                 | MCP Protocol (stdio or SSE)
                                 v
                    +-------------------------+
                    |    Docker MCP Gateway   |
                    |    (port 8811)          |
                    +--+--+--+--+--+--+--+---+
                       |  |  |  |  |  |  |
          +------------+  |  |  |  |  |  +------------+
          v               v  v  v  v  v               v
   +------------+  +--------------+  +--------------+
   |Filesystem  |  |Web Research  |  |GitHub Tools  |
   |(Docker)    |  |(Docker)      |  |(Docker)      |
   +------------+  +--------------+  +--------------+
   +------------+  +--------------+  +--------------+
   |YouTube     |  |Agent Worksp. |  |Docker Control|
   |Transcript |  |(Docker)      |  |(Docker)      |
   +------------+  +--------------+  +--------------+
   +------------+  +--------------+
   |Game Clipper|  |Host Bridge   |
   |Tools       |  |(Docker)      |
   +------------+  +--------------+
```

### How It Works

1. **Gateway** reads a catalog (YAML file listing available MCP servers) and a registry (YAML file with server connection details)
2. **Gateway** starts a single process that listens for MCP requests
3. **Agent** connects to the gateway via stdio or SSE
4. **Gateway routes** tool calls to the appropriate Docker container
5. **Each server** runs in its own isolated container with minimal privileges

---

## Quick Start

### Prerequisites

- **Windows 11** with WSL2 enabled (or Linux / macOS with Docker)
- **Docker Desktop 4.38+** with MCP Toolkit enabled
- **PowerShell 5.1+** (Windows) or **bash** (Linux/macOS)
- **Git** for version control

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/stealtho67/stealtho-mcp-hub.git
cd stealtho-mcp-hub

# 2. Configure environment
cp .env.example .env
# Edit .env with your API keys

# 3. Run setup
.\scripts\setup.ps1

# 4. Start the gateway
.\scripts\start-gateway.ps1
```

### Connecting an Agent

Configure your AI agent to connect to the MCP gateway. For detailed agent-specific configuration, see the [docs](./docs/) directory.

---

## Project Structure

```
stealtho-mcp-hub/
+-- README.md                       # This file
+-- LICENSE                         # MIT License
+-- .env.example                    # Environment variable template
+-- .gitignore                      # Git ignore rules
+-- docker-compose.yml              # Docker Compose for all services
+-- docs/                           # Documentation
+-- catalogs/                       # MCP server catalogs (YAML)
+-- registry/                       # MCP server registry (YAML)
+-- servers/                        # MCP server implementations
|   +-- _template/                  # Template for creating new servers
|   +-- _gateway/                   # Custom gateway implementation
|   +-- filesystem-safe/            # Sandboxed file operations
|   +-- web-research/               # Web search and scraping
|   +-- github-tools/               # GitHub repository management
|   +-- ...                         # More servers
+-- command-center/                 # Web dashboard (optional)
+-- scripts/                        # Management and automation scripts
```

---

## Server Catalog

### Default Servers

| Server | Description | Tools |
|--------|------------|-------|
| **Filesystem Safe** | Sandboxed file read/write within workspace | list_files, read_file, write_file, search_files |
| **Web Research** | Web search and page fetching with rate limits | search_web, fetch_url, summarize_page |
| **GitHub Tools** | Repository inspection and management | list_repos, read_file, search_code, create_issue |
| **YouTube Transcript** | Extract and analyze video transcripts | get_transcript, get_video_metadata, summarize_video |
| **Agent Workspace** | Shared workspace for task handoffs and notes | create_task_file, update_task_status, write_handoff |
| **Docker Control** | Inspect and manage Docker infrastructure | list_containers, build_image, view_logs |
| **Game Clipper Tools** | Video clip inspection and pipeline management | inspect_video, run_release_check |
| **StealthO Project Tools** | Project management and release workflows | create_project_plan, create_release_checklist |
| **Host Bridge** | Proxy shell/git/filesystem commands to host | host_shell, git_run, host_read_file, docker_ps |

### Enabling/Disabling Servers

Edit `registry/registry.yaml` to control which servers are active.

---

## Adding a New Server

1. **Copy the template:**
   ```bash
   cp -r servers/_template/ servers/my-new-server/
   ```

2. **Implement your tools:** Edit `src/server.py` -- follow the MCP protocol using the Python SDK.

3. **Add a catalog entry:** Add your server definition to `catalogs/stealtho-custom.yaml`.

4. **Register the server:** Add it to `registry/registry.yaml`.

5. **Build and run:**
   ```bash
   ./scripts/rebuild.ps1 my-new-server
   ```

For detailed instructions, see [docs/server-creation-guide.md](docs/server-creation-guide.md) and the [server template](./servers/_template/).

---

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Description | Required |
|----------|-------------|----------|
| GITHUB_TOKEN | GitHub personal access token | For GitHub Tools |
| YOUTUBE_API_KEY | YouTube Data API v3 key | For YouTube Transcript |
| SEARCH_API_KEY | Search API key (Brave, SerpAPI) | For Web Research |
| OPENAI_API_KEY | OpenAI API key | For AI-powered tools |
| LOG_LEVEL | Logging level: debug, info, warn, error | Optional |
| MCP_GATEWAY_PORT | Port for gateway SSE mode | Optional (8811) |

### Docker Compose

For full-stack deployment with all servers:

```bash
docker-compose up -d
```

---

## Security Model

The MCP Hub uses defense-in-depth with multiple layers of security:

- **Docker Isolation** -- Every server runs in its own container with minimal capabilities
- **No Full-Disk Mounts** -- Only the `workspace/` directory is shared, and it is read-only where possible
- **Secrets Management** -- API keys live in `.env` (gitignored), never committed to the repository
- **SSE Mode Caution** -- Gateway exposed on local network only; never expose to the public internet without authentication
- **Rate Limiting** -- Web research servers include built-in rate limiting
- **Filesystem Sandboxing** -- File operations restricted to allowed workspace paths

For a full discussion, see [docs/security-model.md](docs/security-model.md).

---

## Command Center

The optional **Command Center** provides a web dashboard for:

- Monitoring server health and status
- Viewing real-time logs
- Managing approval workflows
- Tracking agent activities and tasks

### Starting the Command Center

```bash
.\command-center\scripts\start-command-center.ps1
```

Then open http://localhost:8812 in your browser.

---

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture](docs/architecture.md) | System architecture and design decisions |
| [Security Model](docs/security-model.md) | Security architecture and best practices |
| [Server Creation Guide](docs/server-creation-guide.md) | Step-by-step guide for creating new servers |
| [Agent Connection Guide](docs/agent-connection-guide.md) | Configure various agents to use the Hub |
| [Docker MCP Guide](docs/docker-mcp-guide.md) | Docker MCP Toolkit deep dive |
| [Troubleshooting](docs/troubleshooting.md) | Common issues and solutions |

---

## Contributing

Contributions are welcome! Whether it is adding a new MCP server, improving documentation, fixing bugs, or suggesting features -- every contribution helps.

### Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Run tests: `./scripts/test-all.ps1`
5. Submit a pull request

### Guidelines

- Follow the existing code style and project structure
- Use the `_template/` directory when adding new servers
- Include tests with new server implementations
- Update documentation when adding features
- Keep secrets out of the repository (use `.env` files)

---

## License

This project is licensed under the **MIT License** -- see the [LICENSE](LICENSE) file for details.

---

<div align="center">
Built for the AI agent ecosystem.
<br>
<a href="https://modelcontextprotocol.io/">MCP Protocol</a>
</div>