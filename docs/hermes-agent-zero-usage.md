# Hermes & Agent Zero Usage Guide — StealthO MCP Server Hub

## Overview

**Hermes** and **Agent Zero** are strategic and autonomous agents in the StealthO pipeline. They use the **agent-workspace** server for task management, note sharing, and handoffs.

### Hermes (Primary Operator)
- Role: Strategy, research, lead generation, content planning
- Uses: agent-workspace, web-research, youtube-transcript
- Connection: Via OpenCode coordination, not directly to gateway

### Agent Zero (Autonomous Executor)
- Role: Task-specific autonomous execution
- Uses: agent-workspace, stealtho-project-tools
- Connection: Via OpenCode coordination, reads task files from workspace

## How to Use the Agent Workspace Server

The `agent-workspace` MCP server provides a shared workspace where agents can create tasks, leave notes, and hand off work to each other.

### Task Management

**Creating a Task:**
```json
{
  "tool": "create_task",
  "params": {
    "task_id": "RESEARCH-2026-05-22-001",
    "description": "Research top 10 gaming clips from this week",
    "assignee": "agent-zero",
    "priority": "high",
    "deadline": "2026-05-23"
  }
}
```

**Reading a Task:**
```json
{
  "tool": "read_task",
  "params": {
    "task_id": "RESEARCH-2026-05-22-001"
  }
}
```

**Listing Tasks:**
```json
{
  "tool": "list_tasks",
  "params": {
    "status": "pending"
  }
}
```

### Notes and Handoffs

**Writing a Note:**
```json
{
  "tool": "write_note",
  "params": {
    "path": "handoffs/hermes-to-zero-001.md",
    "content": "## Handoff: Game Clip Research\n\nPlease analyze the top clips from today..."
  }
}
```

**Reading a Note:**
```json
{
  "tool": "read_note",
  "params": {
    "path": "handoffs/hermes-to-zero-001.md"
  }
}
```

**Agent Handoff:**
```json
{
  "tool": "handoff_to_agent",
  "params": {
    "agent": "agent-zero",
    "task_id": "RESEARCH-2026-05-22-001",
    "message": "Research complete. Proceeding to clip selection."
  }
}
```

## Shared Workspace

All agents share the `workspace/` directory. Files written by one agent are visible to all others.

### Workspace Structure
```
workspace/
├── tasks/              # Task definition files
├── notes/              # Agent notes and documentation
├── handoffs/           # Agent-to-agent handoff files
├── research/           # Research output
├── content/            # Generated content
├── clips/              # Game clips
└── projects/           # Pipeline project files
```

### Naming Conventions
- Task IDs: `{TYPE}-{DATE}-{SEQ}` (e.g., `RESEARCH-2026-05-22-001`)
- Handoff files: `{from}-to-{to}-{purpose}.md`
- Note files: `{category}/{topic}-{date}.md`
- Research files: `research/{topic}-{date}.md`

## Workflow Examples

### Hermes → Agent Zero Handoff

1. **Hermes** researches a topic (uses web-research)
2. **Hermes** writes a handoff note with findings and instructions
3. **Hermes** creates a task assigned to Agent Zero
4. **Hermes** calls `handoff_to_agent` with task details
5. **Agent Zero** reads the task and handoff note
6. **Agent Zero** executes the task
7. **Agent Zero** writes results back to workspace
8. **Hermes** picks up results and continues

### Multi-Agent Pipeline

```
─► Hermes: Research & Strategy
   │  Uses: web-research, youtube-transcript
   │  Output: handoff/task to Agent Zero
   ▼
─► Agent Zero: Execution
   │  Uses: agent-workspace, stealtho-project-tools
   │  Output: files in workspace/ or project updates
   ▼
─► Codex: Content Distribution
   │  Uses: filesystem-safe (read-only)
   │  Output: DM campaigns, social posts
   ▼
─► Hermes: Review & Next Steps
```

## Tips

- Use **clear task descriptions** so agents understand what to do
- Use **structured file names** to keep the workspace organized
- Always **write a handoff note** before calling `handoff_to_agent`
- Check task status with `list_tasks` before starting work
- Review `workspace/` structure with `list_directory` to find existing work
