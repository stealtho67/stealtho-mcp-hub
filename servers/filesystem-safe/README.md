# filesystem-safe MCP Server

Controlled filesystem access for AI agents via the **Model Context Protocol (MCP)**.

Agents can read, write, and manage files — but **only inside explicitly approved workspace directories**. No full disk access, no path traversal, no accidental deletions outside the sandbox.

---

## Tools

| Tool | Description | Inputs |
|---|---|---|
| `list_files` | List entries in a directory | `path` (string) |
| `read_file` | Read a text file (max 1 MB) | `path` (string) |
| `write_file` | Write / append / create a file | `path`, `content`, `mode` |
| `create_folder` | Create a directory (creates parents) | `path` (string) |
| `search_files` | Glob search for files | `pattern`, `root_path` |
| `move_file` | Move or rename a file | `source`, `destination` |
| `copy_file` | Copy a file | `source`, `destination` |
| `get_file_info` | File/directory metadata | `path` (string) |

---

## Approved Paths

Configured via the `ALLOWED_PATHS` environment variable (colon-separated on Linux/macOS, semicolon-separated on Windows). If unset, these defaults apply:

- `/workspace/shared`
- `/workspace/incoming`
- `/workspace/exports`
- `/workspace/agent-outputs`
- `/workspace/projects`

---

## Security Model

- **Path traversal blocked**: any path containing `..` is rejected immediately.
- **Absolute paths blocked**: only relative paths are accepted; they are resolved against the current working directory.
- **Mount-bound**: every resolved path is checked against the approved root list. Access outside these roots raises `PermissionError`.
- **Binary detection**: files with known binary extensions or non-UTF-8 content are rejected by `read_file`.
- **File size limit**: `read_file` refuses files larger than 1 MB.
- **Safe mode for writes**: `write_file` with `mode="create"` refuses to overwrite existing files.

---

## Build & Run

### Using Python directly

```bash
# install
pip install -r requirements.txt

# run (stdio transport)
python -m mcp run src.server:mcp
```

### Using Docker

```bash
docker build -t filesystem-safe .
docker run --rm -i \
  -v /path/to/workspace:/workspace \
  -e ALLOWED_PATHS=/workspace/shared:/workspace/incoming \
  filesystem-safe
```

### Testing

```bash
pip install pytest
pytest tests/ -v
```

---

## Transport

The server communicates over **stdio** only (no HTTP ports exposed). This is the standard MCP transport for CLI-based and IDE-based agents.
