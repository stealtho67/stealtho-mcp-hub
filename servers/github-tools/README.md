# github-tools MCP Server

GitHub repository inspection and management via the **Model Context Protocol (MCP)**.

AI agents can list repos, read files, search code, create branches/issues/PRs, and commit changes — all through the GitHub REST API.

---

## Tools

| Tool | Description | Key Inputs |
|---|---|---|
| `list_repos` | List repositories for a user/org | `owner` |
| `read_repo_file` | Read a file from a repo | `owner`, `repo`, `path`, `ref` |
| `search_repo` | Search repo for code | `owner`, `repo`, `query` |
| `create_branch` | Create a new branch | `owner`, `repo`, `branch_name`, `base_branch` |
| `create_issue` | Create an issue | `owner`, `repo`, `title`, `body`, `labels` |
| `create_pull_request` | Create a pull request | `owner`, `repo`, `title`, `body`, `head`, `base` |
| `read_issues` | List issues | `owner`, `repo`, `state`, `labels` |
| `read_pull_requests` | List pull requests | `owner`, `repo`, `state` |
| `commit_changes` | Commit to a file (requires approval) | `owner`, `repo`, `path`, `message`, `content`, `branch` |

---

## Required Environment Variables

| Variable | Description |
|---|---|
| `GITHUB_TOKEN` | GitHub personal access token with appropriate scopes |

### Optional

| Variable | Default | Description |
|---|---|---|
| `APPROVAL_REQUIRED` | `true` | Set to `false` to allow `commit_changes` without explicit approval |

---

## Safety Notes

- All tools are **read-only by default** except `create_branch`, `create_issue`, `create_pull_request`, and `commit_changes`.
- `commit_changes` is explicitly dangerous — it is **blocked by default** unless `APPROVAL_REQUIRED=false` is set.
- Unauthorized (401), forbidden (403), and not-found (404) responses from GitHub are mapped to Python exceptions with clear messages.

---

## Build & Run

### Using Python directly

```bash
pip install -r requirements.txt
python -m mcp run src.server:mcp
```

### Using Docker

```bash
docker build -t github-tools .
docker run --rm -i \
  -e GITHUB_TOKEN=ghp_... \
  github-tools
```

### Testing

```bash
pip install pytest
pytest tests/ -v
```

---

## Transport

Stdio only — no HTTP ports exposed. Standard MCP transport for CLI/IDE-based agents.
