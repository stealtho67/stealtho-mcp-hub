# OpenCode Usage Guide — StealthO MCP Server Hub

## Overview

OpenCode is the **primary operator** for the StealthO MCP Hub. It connects to the gateway in stdio mode, giving it access to all MCP servers and tools.

## How to Connect

OpenCode connects automatically when you run it from the `StealthO-MCP-Hub` directory with the correct `opencode.json` configuration.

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
        "./catalogs/stealtho-custom.yaml",
        "--registry",
        "./registry/registry.yaml"
      ]
    }
  }
}
```

### Starting OpenCode

```powershell
cd C:\AI-Agent-Workspace\StealthO-MCP-Hub
opencode
```

OpenCode will automatically start the gateway and connect to it.

## Available MCP Servers

| Server | Purpose | Tools |
|--------|---------|-------|
| **filesystem-safe** | Sandboxed file operations | read_file, write_file, list_directory, search_files, get_file_info |
| **agent-workspace** | Shared workspace management | create_task, read_task, list_tasks, write_note, read_note, handoff_to_agent |
| **youtube-transcript** | YouTube video transcripts | get_transcript, search_videos, get_video_info |
| **github-tools** | GitHub repository operations | create_repo, list_repos, create_issue, list_issues, get_file_contents, search_code |
| **web-research** | Web search and scraping | search_web, scrape_url, extract_content, summarize_page |
| **docker-control** | Docker management | list_containers, list_images, start_container, stop_container, get_logs |
| **game-clipper-tools** | Game clip recording | record_clip, list_clips, get_clip_info, export_clip, trim_clip |
| **stealtho-project-tools** | Pipeline project management | create_project, list_projects, update_status, get_pipeline_info, run_workflow |

## Available Tools

### filesystem-safe Tools

- `read_file(path)` — Read file contents (workspace only)
- `write_file(path, content)` — Write content to file
- `list_directory(path)` — List files in directory
- `search_files(pattern, path)` — Search for files by glob pattern
- `get_file_info(path)` — Get file metadata

### agent-workspace Tools

- `create_task(task_id, description, assignee)` — Create a new task
- `read_task(task_id)` — Read task details
- `list_tasks(status)` — List all tasks
- `write_note(path, content)` — Write a note to workspace
- `read_note(path)` — Read a note from workspace
- `handoff_to_agent(agent, task_id, message)` — Hand off to another agent

### youtube-transcript Tools

- `get_transcript(video_id, language)` — Fetch transcript
- `search_videos(query, max_results)` — Search YouTube
- `get_video_info(video_id)` — Get video metadata

### github-tools Tools

- `create_repo(name, description, private)` — Create repo
- `list_repos(owner, type)` — List repositories
- `create_issue(repo, title, body)` — Create issue
- `list_issues(repo, state)` — List issues
- `get_file_contents(repo, path, ref)` — Get file from repo
- `search_code(query, repo)` — Search code

### web-research Tools

- `search_web(query, num_results)` — Search the web
- `scrape_url(url)` — Scrape a URL
- `extract_content(url, selector)` — Extract specific content
- `summarize_page(url)` — Summarize a web page

### docker-control Tools (Requires Approval)

- `list_containers(all)` — List Docker containers
- `list_images()` — List Docker images
- `start_container(name)` — Start a container
- `stop_container(name)` — Stop a container
- `get_logs(container, tail)` — View container logs

### game-clipper-tools Tools

- `record_clip(game, duration, output)` — Record a clip
- `list_clips()` — List recorded clips
- `get_clip_info(clip_id)` — Get clip metadata
- `export_clip(clip_id, format)` — Export clip
- `trim_clip(clip_id, start, end)` — Trim clip

### stealtho-project-tools Tools

- `create_project(name, description, template)` — Create project
- `list_projects(status)` — List pipeline projects
- `update_status(project, status)` — Update project status
- `get_pipeline_info(project)` — Get pipeline info
- `run_workflow(project, workflow)` — Run a pipeline workflow

## How to Inspect Logs

```powershell
# View gateway logs
docker logs stealtho-mcp-gateway

# View specific server logs
docker logs stealtho-filesystem-safe
docker logs stealtho-web-research

# View all logs from the logs directory
Get-ChildItem .\logs -Recurse
```

## How to Rebuild Servers

```powershell
# Rebuild all servers
.\scripts\rebuild.ps1

# Rebuild a specific server
docker build -t stealtho/filesystem-safe-mcp:latest ./servers/filesystem-safe
```

## How to Add New Servers

```powershell
# Interactive script
.\scripts\add-server.ps1

# Manual process (see docs/server-creation-guide.md)
# 1. Copy _template to servers/your-server
# 2. Implement the server
# 3. Update catalog
# 4. Update registry
# 5. Build image
# 6. Test
```
