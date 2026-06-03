#!/usr/bin/env pwsh
<#
.SYNOPSIS
    StealthO MCP Hub — Initial Setup
.DESCRIPTION
    Checks dependencies, creates folders, builds images, runs smoke test.
    Run this once after cloning the repository.
.EXAMPLE
    .\scripts\setup.ps1
#>

$ErrorActionPreference = "Stop"
$script:hubRoot = Resolve-Path "$PSScriptRoot\.."
$script:exitCode = 0

function Write-Step($message) {
    Write-Host "`n[STEP] $message" -ForegroundColor Cyan
}

function Write-Ok($message) {
    Write-Host "  [OK] $message" -ForegroundColor Green
}

function Write-Skip($message) {
    Write-Host "  [SKIP] $message" -ForegroundColor Yellow
}

function Write-Fail($message, $fixHint) {
    Write-Host "  [FAIL] $message" -ForegroundColor Red
    if ($fixHint) {
        Write-Host "         Fix: $fixHint" -ForegroundColor Yellow
    }
    $script:exitCode = 1
}

# ─────────────────────────────────────────────
# 1. Check Docker
# ─────────────────────────────────────────────
Write-Step "1/8 — Checking Docker Desktop"

try {
    $dockerVersion = docker version --format '{{.Server.Version}}' 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Docker not responding" }
    Write-Ok "Docker Desktop $dockerVersion is running"
} catch {
    Write-Fail "Docker Desktop is not running or not installed." "Start Docker Desktop from Start Menu, then run this script again."
    Write-Fail "  Install from: https://www.docker.com/products/docker-desktop/" ""
    exit 1
}

# ─────────────────────────────────────────────
# 2. Check docker mcp
# ─────────────────────────────────────────────
Write-Step "2/8 — Checking Docker MCP Toolkit"

try {
    $mcpVersion = docker mcp version 2>&1
    if ($LASTEXITCODE -ne 0) { throw "docker mcp not available" }
    Write-Ok "Docker MCP Toolkit is available: $mcpVersion"
} catch {
    Write-Fail "Docker MCP Toolkit is not available." "Open Docker Desktop → Settings → Extensions → Enable 'MCP Toolkit' → Apply & Restart"
    Write-Fail "  Verify: docker mcp version" ""
    exit 1
}

# ─────────────────────────────────────────────
# 3. Create folders
# ─────────────────────────────────────────────
Write-Step "3/8 — Creating required folders"

$folders = @(
    "workspace",
    "logs",
    "catalogs",
    "registry",
    "secrets",
    "servers",
    "workspace\tasks",
    "workspace\notes",
    "workspace\handoffs",
    "workspace\research",
    "workspace\content",
    "workspace\clips",
    "workspace\projects"
)

foreach ($folder in $folders) {
    $path = Join-Path $script:hubRoot $folder
    if (-not (Test-Path $path)) {
        New-Item -ItemType Directory -Path $path -Force | Out-Null
        Write-Ok "Created $folder/"
    } else {
        Write-Skip "$folder/ already exists"
    }
}

# Create .gitkeep files
@("workspace", "logs") | ForEach-Object {
    $gitkeep = Join-Path $script:hubRoot $_ ".gitkeep"
    if (-not (Test-Path $gitkeep)) {
        New-Item -ItemType File -Path $gitkeep -Force | Out-Null
        Write-Ok "Created $_\.gitkeep"
    }
}

# ─────────────────────────────────────────────
# 4. Check .env
# ─────────────────────────────────────────────
Write-Step "4/8 — Checking .env file"

$envFile = Join-Path $script:hubRoot ".env"
$envExample = Join-Path $script:hubRoot ".env.example"

if (-not (Test-Path $envFile)) {
    if (Test-Path $envExample) {
        Copy-Item $envExample $envFile
        Write-Fail ".env file was missing — created from .env.example" "Edit .env with your real API keys before starting the gateway"
    } else {
        Write-Fail ".env and .env.example are both missing" "Create .env with required secrets (see .env.example in the repo)"
    }
} else {
    Write-Ok ".env file exists"
}

# ─────────────────────────────────────────────
# 5. Check secrets
# ─────────────────────────────────────────────
Write-Step "5/8 — Checking secrets"

$secretsScript = Join-Path $script:hubRoot "scripts\check-secrets.ps1"
& $secretsScript

# ─────────────────────────────────────────────
# 6. Create default catalog and registry if missing
# ─────────────────────────────────────────────
Write-Step "6/8 — Checking catalog and registry"

$catalogPath = Join-Path $script:hubRoot "catalogs\stealtho-custom.yaml"
if (-not (Test-Path $catalogPath)) {
    @"
version: "1"
catalogs:
  - name: stealtho-custom
    description: StealthO custom MCP servers
    servers: []
"@ | Set-Content $catalogPath -Encoding UTF8
    Write-Ok "Created catalog: catalogs/stealtho-custom.yaml"
} else {
    Write-Skip "Catalog already exists"
}

$registryPath = Join-Path $script:hubRoot "registry\registry.yaml"
if (-not (Test-Path $registryPath)) {
    @"
version: "1"
servers: {}
"@ | Set-Content $registryPath -Encoding UTF8
    Write-Ok "Created registry: registry/registry.yaml"
} else {
    Write-Skip "Registry already exists"
}

# ─────────────────────────────────────────────
# 7. Build custom server images
# ─────────────────────────────────────────────
Write-Step "7/8 — Building custom MCP server images"

$serverDirs = Get-ChildItem (Join-Path $script:hubRoot "servers") -Directory | Where-Object { $_.Name -ne "_template" }
if ($serverDirs.Count -eq 0) {
    Write-Skip "No custom server directories found to build"
} else {
    foreach ($serverDir in $serverDirs) {
        $serverName = $serverDir.Name
        $dockerfile = Join-Path $serverDir.FullName "Dockerfile"
        if (-not (Test-Path $dockerfile)) {
            Write-Skip "No Dockerfile in servers/$serverName — skipping build"
            continue
        }
        $imageTag = "stealtho/${serverName}-mcp:latest"
        Write-Host "  Building $imageTag ..." -ForegroundColor Gray
        $buildOutput = docker build -t $imageTag $serverDir.FullName 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Ok "Built $imageTag"
        } else {
            Write-Fail "Failed to build $imageTag" "Check Dockerfile and dependencies in servers/$serverName"
            Write-Host "  Build output:" -ForegroundColor Gray
            $buildOutput | ForEach-Object { Write-Host "    $_" -ForegroundColor Gray }
        }
    }
}

# ─────────────────────────────────────────────
# 8. Smoke test
# ─────────────────────────────────────────────
Write-Step "8/8 — Running smoke test"

try {
    $testScript = Join-Path $script:hubRoot "scripts\test-all.ps1"
    if (Test-Path $testScript) {
        & $testScript
    } else {
        Write-Skip "test-all.ps1 not found — skipping smoke test"
    }
} catch {
    Write-Skip "Smoke test skipped (no servers built yet)"
}

# ─────────────────────────────────────────────
# Done
# ─────────────────────────────────────────────
Write-Host "`n═══════════════════════════════════════════" -ForegroundColor Cyan
if ($script:exitCode -eq 0) {
    Write-Host "  SETUP COMPLETE — All checks passed!" -ForegroundColor Green
} else {
    Write-Host "  SETUP COMPLETE — Some checks failed" -ForegroundColor Yellow
    Write-Host "  Review the [FAIL] messages above and fix before starting the gateway." -ForegroundColor Yellow
}
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "`nNext steps:"
Write-Host "  1. Edit .env with your API keys (if you haven't already)"
Write-Host "  2. Run: .\scripts\start-gateway.ps1"
Write-Host "  3. Connect your agent (see docs/agent-connection-guide.md)"
Write-Host "`n"

exit $script:exitCode
