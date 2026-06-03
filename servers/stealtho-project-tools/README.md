# stealtho-project-tools MCP Server

Shared product management tools for StealthO projects via the **Model Context Protocol (MCP)**.

AI agents can create project plans, release checklists, debug reports, product context documentation, and inspect project structures — all within a controlled workspace.

---

## Tools

| Tool | Description | Key Inputs |
|---|---|---|
| `create_project_plan` | Create a project plan markdown file | `project_name`, `title`, `goals`, `milestones`, `risks` |
| `create_release_checklist` | Create a versioned release checklist | `project_name`, `version`, `items` (task/owner/required) |
| `inspect_project_structure` | List project directory tree | `project_name` |
| `generate_debug_report` | Generate a structured debug report | `project_name`, `issue_title`, `description`, `steps_to_reproduce`, `environment_info`, `logs` |
| `save_product_context` | Save architecture/decisions/roadmap docs | `project_name`, `context_type`, `content` |
| `list_stealtho_projects` | List all projects with basic metadata | *(none)* |

---

## Workspace Structure

```
/workspace/
├── projects/
│   ├── <project_name>/
│   │   ├── plan.md
│   │   ├── release-checklist-v<version>.md
│   │   ├── context/
│   │   │   ├── architecture-<timestamp>.md
│   │   │   ├── decisions-<timestamp>.md
│   │   │   └── roadmap-<timestamp>.md
│   │   └── ...
│   └── ...
└── reports/
    └── debug-<project_name>-<timestamp>.md
```

---

## Security Model

- **Path traversal blocked**: `..` in project names is rejected.
- **Workspace-bound**: all paths are validated against the workspace root.
- **Single-directory project names**: slashes in project names are not allowed.
- **stdio only**: no HTTP ports are exposed.

---

## Build & Run

### Using Python directly

```bash
pip install -r requirements.txt

# run (stdio transport)
python -m mcp run src.server:mcp
```

### Using Docker

```bash
docker build -t stealtho-project-tools .
docker run --rm -i \
  -v /path/to/workspace:/workspace \
  stealtho-project-tools
```

### Testing

```bash
pip install pytest
pytest tests/ -v
```

---

## Transport

The server communicates over **stdio** only (the standard MCP transport for CLI-based and IDE-based agents).
