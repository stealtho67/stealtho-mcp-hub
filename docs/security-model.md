# Security Model — StealthO MCP Server Hub

## Core Principles

1. **Default to least privilege** — every server gets only what it needs
2. **Default to local-only** — stdio transport, no network exposure
3. **Never trust the agent** — all actions are sandboxed
4. **Never trust the network** — SSE is optional and localhost-only by default
5. **Audit everything** — all tool calls are logged

## Transport Security

### stdio (Default)

- Gateway runs as a subprocess of the agent
- Communication via stdin/stdout pipes
- No network socket is opened
- No remote code can access the gateway
- **Security level: maximum**

### SSE (Optional, Localhost-Only)

- Gateway binds to `127.0.0.1:8811`
- Not accessible from other machines on the network
- No authentication (SSE does not support it natively)
- Only enable when multiple agents need to share the gateway
- **Security level: medium**
- **Never expose to 0.0.0.0 or public networks**

## Mount Security

### Allowed
- `workspace/` → `/workspace` (read-write for agent-workspace, read-only for filesystem-safe)
- `catalogs/` → `/catalogs` (read-only)
- `registry/` → `/registry` (read-only)
- `logs/` → `/logs` (read-write for gateway only)
- Docker socket → `/var/run/docker.sock` (gateway and docker-control only)

### Strictly Forbidden
- Full disk mounts (`C:\`, `/`, `/home`, `/Users`)
- Browser credential directories
- SSH key directories
- Cloud credential directories (`.aws`, `.gcp`, `.azure`)
- `.git` directories
- System directories (`/etc`, `/var`, `/System`)

## Secrets Security

### Where Secrets Live
- `.env` file (root of the project, never committed)
- Passed as environment variables to Docker containers
- `secrets/` directory (gitignored, for file-based secrets)

### Where Secrets Never Go
- **Never** in source code
- **Never** in git history
- **Never** in log files
- **Never** in tool responses (servers must redact secrets from output)

### Checking Secrets
Use `.\scripts\check-secrets.ps1` to verify all required secrets are set:
```
Checking secrets in .env...
  GITHUB_TOKEN ......... OK
  YOUTUBE_API_KEY ..... MISSING
  SEARCH_API_KEY ...... OK
  OPENAI_API_KEY ...... OK
```

The script reports which secrets are missing but **never prints their values**.

## Risk Level Classification

| Level | Description | Examples | Approval Required |
|-------|-------------|----------|-----------------|
| **Safe** | Read-only operations | Reading files, listing directories, search, fetching transcripts | No |
| **Medium** | Writing to workspace | Writing files, creating directories, saving results | No |
| **High** | System operations | Running shell commands, installing packages, Docker operations | Yes |
| **Requires Approval** | Destructive/network ops | Deleting files, pushing code, deploying, exposing network services | Yes |

### High-Risk Actions

These actions require explicit approval and are logged with extra detail:

| Action | Risk | Why |
|--------|------|-----|
| **Deleting files** | High | Irreversible data loss |
| **Running shell** | High | Arbitrary code execution |
| **Pushing code** | High | Remote changes with broad impact |
| **Deploying** | Critical | Production changes |
| **Exposing network** | Critical | Security boundary violation |
| **Installing packages** | High | Supply chain risk |
| **Modifying Docker** | High | Infrastructure changes |

## Docker Isolation

### Container Boundaries
- Each MCP server runs in its own container
- Containers share the `stealtho-mcp-net` network
- Gateway is the only entry point
- Containers cannot communicate with each other except through the gateway

### Resource Limits (Recommended)
```yaml
deploy:
  resources:
    limits:
      cpus: "0.5"
      memory: 512M
    reservations:
      cpus: "0.1"
      memory: 128M
```

### No Privileged Containers
- No container runs in privileged mode
- No container has host network access
- Only `docker-control` and `mcp-gateway` have Docker socket access

## Logging and Audit Trail

### What Is Logged
Every tool call is logged with:
- Timestamp (ISO 8601)
- Source agent (from MCP client ID)
- Server name
- Tool name
- Parameters (truncated, secrets redacted)
- Duration
- Success/failure
- Warning flags (if high-risk)

### Log Format
```
2026-05-22T14:30:00.123Z | opencode | filesystem-safe | read_file | {"path":"/workspace/config.json"} | 42ms | SUCCESS
2026-05-22T14:30:05.456Z | opencode | github-tools | push_code | ***HIGH RISK*** | 1200ms | SUCCESS
```

### Log Retention
- Logs are stored in `logs/` directory
- Each gateway session creates a new log file
- Old logs are never deleted automatically (manual cleanup)
- Logs should be reviewed regularly for unusual activity

## Network Security

### Docker Network
- All containers on `stealtho-mcp-net` bridge network
- No `host` network mode
- No published ports unless necessary (only gateway port 8811 in SSE mode)
- Internal DNS resolution between containers only

### Outbound Access
- Servers that need internet: `youtube-transcript`, `github-tools`, `web-research`
- Servers that do NOT need internet: `filesystem-safe`, `agent-workspace`
- Block outbound access for offline servers if possible (in future Docker network policies)

## Security Checklist

Before running in production or with real data:
- [ ] `.env` exists and has real values (not `replace_me`)
- [ ] No secrets in git history (`git log -S GITHUB_TOKEN`)
- [ ] `workspace/` does not contain sensitive files
- [ ] Docker socket access restricted to gateway and docker-control
- [ ] SSE mode disabled unless explicitly needed
- [ ] Firewall blocks external access to port 8811
- [ ] Logs are being written correctly
- [ ] `check-secrets.ps1` shows all OK
- [ ] Audit log review scheduled
