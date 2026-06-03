# Troubleshooting — StealthO MCP Server Hub

This guide covers common issues and their fixes. All commands assume you are in the `StealthO-MCP-Hub` directory.

---

## Docker Not Running

**Symptom:** `docker ps` returns: `error during connect: This error may indicate...`

**Fix:**
```powershell
# Check Docker Desktop status
Get-Service com.docker.service

# Start Docker Desktop
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"

# Wait for it to be ready (can take 30-60 seconds)
docker version
```

---

## Docker MCP Command Missing

**Symptom:** `docker mcp` returns: `'mcp' is not a docker command`

**Fix:**
```powershell
# Check if Docker MCP Toolkit is installed
docker mcp version

# If not found, enable it in Docker Desktop:
# 1. Open Docker Desktop
# 2. Go to Settings (gear icon)
# 3. Go to Extensions
# 4. Enable "MCP Toolkit" (or "Docker MCP")
# 5. Apply & Restart
# 6. Verify: docker mcp version
```

---

## MCP Toolkit Not Enabled in Docker Desktop

**Symptom:** Docker Desktop settings show MCP Toolkit is available but disabled.

**Fix:**
1. Open Docker Desktop
2. Click the gear icon (Settings)
3. Navigate to **Extensions** → **MCP Toolkit**
4. Toggle to **Enabled**
5. Click **Apply & Restart**
6. Verify: `docker mcp version`

> **Note:** Docker MCP Toolkit is available in Docker Desktop 4.38+. If you don't see it, update Docker Desktop.

---

## Server Tools Not Appearing in Gateway

**Symptom:** Gateway starts but no tools are available.

**Fix:**
```powershell
# 1. Check catalog syntax
.\scripts\diagnose.ps1

# 2. Check registry entries match catalog
Get-Content .\registry\registry.yaml

# 3. Verify Docker images exist
docker images | findstr stealtho

# 4. Rebuild missing images
.\scripts\rebuild.ps1

# 5. Restart gateway
.\scripts\restart.ps1
```

---

## Catalog Syntax Errors

**Symptom:** Gateway fails with: `error parsing catalog` or `invalid YAML`

**Fix:**
```powershell
# Validate YAML with PowerShell
try { [void](ConvertFrom-Yaml (Get-Content .\catalogs\stealtho-custom.yaml -Raw)) } catch { $_ }

# Or use a YAML linter if available
docker run --rm -v "${PWD}:/work" mikefarah/yq eval .\catalogs\stealtho-custom.yaml

# Common issues:
# - Missing colon after key names
# - Incorrect indentation (use spaces, not tabs)
# - Missing required fields (name, description for servers)
```

---

## Registry Errors

**Symptom:** Gateway fails with: `server not found in registry` or `registry parse error`

**Fix:**
```powershell
# Check registry exists and is valid
Get-Content .\registry\registry.yaml

# Ensure every server in catalog has a matching entry in registry
# Server names must match exactly (case-sensitive)
```

---

## Docker Image Missing or Build Fails

**Symptom:** `docker compose up` fails with: `manifest for stealtho/xxx not found`

**Fix:**
```powershell
# Build specific server
docker build -t stealtho/filesystem-safe-mcp:latest ./servers/filesystem-safe

# Build all servers
.\scripts\rebuild.ps1

# Check build output for specific errors:
# - Missing package.json or requirements.txt
# - Incorrect Dockerfile syntax
# - Network issues pulling base images
```

---

## Container Crashes

**Symptom:** Container starts then immediately exits.

**Fix:**
```powershell
# View container logs
docker logs stealtho-filesystem-safe

# Check if server script has errors
docker run --rm stealtho/filesystem-safe-mcp:latest

# Common issues:
# - Missing Python/Node dependencies
# - Incorrect entrypoint
# - Port already in use
# - Permission denied on volume mount
```

---

## Secret Missing

**Symptom:** Container logs show: `xxx_API_KEY not set` or `Error: GITHUB_TOKEN required`

**Fix:**
```powershell
# Check which secrets are missing
.\scripts\check-secrets.ps1

# Edit .env file with real values
notepad .env

# After updating, restart the gateway
.\scripts\restart.ps1
```

---

## Permission Denied on Mounts

**Symptom:** `Permission denied` when trying to read/write files in workspace.

**Fix:**
```powershell
# Ensure workspace directory exists
New-Item -ItemType Directory -Path .\workspace -Force

# Check workspace permissions (Windows)
Get-Acl .\workspace | Format-List

# On WSL2/Linux, ensure the workspace has proper permissions
# On Windows, Docker Desktop usually handles permissions automatically
```

---

## WSL2 Issues

**Symptom:** Docker Desktop shows `WSL2 integration not working` or containers fail to start.

**Fix:**
```powershell
# Check WSL2 status
wsl --status

# List installed distributions
wsl --list --verbose

# Restart WSL2
wsl --shutdown

# Restart Docker Desktop
Restart-Service com.docker.service

# If still issues, update WSL2
wsl --update
```

---

## Windows Path Issues

**Symptom:** Docker volume mounts fail or paths are corrupted.

**Fix:**
```powershell
# Use absolute paths
docker run -v "C:\AI-Agent-Workspace\StealthO-MCP-Hub\workspace:/workspace" ...

# In docker-compose.yml, use relative paths (they work in PowerShell)
# ./workspace:/workspace

# Avoid mixed separators — always use forward slashes in Docker contexts
```

---

## Port Conflict (8811)

**Symptom:** Gateway fails to start with: `port is already allocated` or `address already in use`.

**Fix:**
```powershell
# Find what's using port 8811
netstat -ano | findstr :8811

# Kill the process (replace 1234 with PID from above)
Stop-Process -Id 1234 -Force

# Or use a different port
$env:MCP_GATEWAY_PORT=8812
.\scripts\start-sse.ps1
```

---

## Firewall Blocking

**Symptom:** SSE clients cannot connect or connection refused.

**Fix:**
```powershell
# Check Windows Firewall
netsh advfirewall firewall show rule name=all | findstr 8811

# Add a rule if needed (admin required)
netsh advfirewall firewall add rule name="MCP Gateway 8811" dir=in action=allow protocol=TCP localport=8811

# Verify gateway is listening
netstat -ano | findstr :8811
```

---

## Client Cannot Connect

**Symptom:** Agent reports: `Failed to connect to MCP server` or `Connection refused`.

**Fix:**
```powershell
# 1. Verify gateway is running
docker ps | findstr gateway

# 2. Check gateway logs
docker logs stealtho-mcp-gateway

# 3. Test connection (stdio mode)
docker mcp gateway run --catalog ./catalogs/stealtho-custom.yaml --registry ./registry/registry.yaml --transport stdio

# 4. Test connection (SSE mode)
curl http://localhost:8811/health

# 5. Verify client configuration (see agent-connection-guide.md)
```

---

## Logs Not Showing

**Symptom:** `logs/` directory is empty or no recent entries.

**Fix:**
```powershell
# Check logs directory
Get-ChildItem .\logs

# Ensure logs directory is mounted
# In docker-compose.yml, verify: - ./logs:/logs

# Check container can write to logs
docker exec stealtho-mcp-gateway ls -la /logs

# Set LOG_LEVEL to debug in .env for more verbose logging
LOG_LEVEL=debug
```

---

## Package Dependency Errors

**Symptom:** Build fails with: `ModuleNotFoundError`, `Package not found`, or `npm ERR!`.

**Fix:**
```powershell
# Python: check requirements.txt
cat .\servers\xxx\requirements.txt

# Node: check package.json
cat .\servers\xxx\package.json

# Try building with verbose output
docker build --no-cache --progress=plain ./servers/xxx 2>&1

# Common issues:
# - Missing package from requirements.txt
# - Package version conflicts
# - Network issues during pip/npm install
# - Incorrect base image
```

---

## Still Stuck?

Run the full diagnostic suite:
```powershell
.\scripts\diagnose.ps1
```

This checks everything and writes a report to `logs\diagnose-report.md`. Share the report when asking for help.
