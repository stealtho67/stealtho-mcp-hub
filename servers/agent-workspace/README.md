# Agent Workspace MCP Server

MCP server providing shared workspace tools for AI agent coordination. Enables agents to create task files, write notes, hand off work, track projects, store research, and save build/debug reports.

## Tools

| Tool | Description |
|------|-------------|
| `create_task_file` | Create a markdown task file in `workspace/agent-outputs/{agent_id}/tasks/` |
| `update_task_status` | Append a status update to an existing task file |
| `create_agent_note` | Write a timestamped note to `workspace/agent-outputs/{agent_id}/notes/` |
| `read_agent_notes` | List all notes for a given agent |
| `write_handoff` | Write a standardized handoff file to `workspace/handoffs/` |
| `list_active_projects` | List project directories under `workspace/projects/` |
| `save_research` | Save a timestamped research file to `workspace/research/` |
| `save_build_report` | Save a build report to `workspace/reports/` |
| `save_debug_report` | Save a debug report to `workspace/reports/` |

## Workspace Structure

```
workspace/
├── agent-outputs/
│   └── {agent_id}/
│       ├── tasks/          # Task files (markdown)
│       └── notes/          # Agent notes (markdown)
├── handoffs/               # Agent handoff files
├── projects/               # Project directories (auto-detected)
├── research/               # Research documents
└── reports/                # Build and debug reports
```

## Configuration

Set the `WORKSPACE_PATH` environment variable to point to the workspace root (default: `/workspace`).

## Agent Coordination Workflow

1. **Create tasks** with `create_task_file` to assign work to an agent.
2. **Update tasks** with `update_task_status` as work progresses.
3. **Write notes** with `create_agent_note` for observations or context.
4. **Hand off** between agents with `write_handoff` to pass context.
5. **Save research** with `save_research` for shared knowledge.
6. **Track builds** with `save_build_report` and `save_debug_report`.

## Build & Test

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pip install pytest
pytest tests/
```

## Docker

```bash
docker build -t agent-workspace-mcp .
docker run -v /path/to/workspace:/workspace agent-workspace-mcp
```
