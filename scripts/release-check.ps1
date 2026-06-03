#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Full release verification for the StealthO MCP Hub.
.DESCRIPTION
    Runs every check needed before a release:
    Docker, MCP Toolkit, catalogs, registry, folders, images,
    server health, secrets, gateway start, logs, docs, mount safety.
.EXAMPLE
    .\scripts\release-check.ps1
#>

$ErrorActionPreference = "Continue"
$hubRoot = Resolve-Path "$PSScriptRoot\.."
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

Write-Host "╔═══════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     StealthO MCP Hub — Release Verification       ║" -ForegroundColor Cyan
Write-Host "║     $timestamp" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════╝" -ForegroundColor Cyan

$checks = @()
$passCount = 0
$failCount = 0

function Add-Check($category, $name, $result, $detail) {
    $script:checks += @{
        Category = $category
        Name = $name
        Result = $result
        Detail = $detail
    }
    if ($result -eq "PASS") { $script:passCount++ }
    else { $script:failCount++ }
}

function Check-Pass($category, $name, $detail) {
    Add-Check $category $name "PASS" $detail
    Write-Host "  [PASS] $name" -ForegroundColor Green
}

function Check-Fail($category, $name, $detail, $fixHint) {
    Add-Check $category $name "FAIL" "$detail | Fix: $fixHint"
    Write-Host "  [FAIL] $name — $detail" -ForegroundColor Red
    if ($fixHint) { Write-Host "         Fix: $fixHint" -ForegroundColor Yellow }
}

# ─────────────────────────────────────────────
# Docker
# ─────────────────────────────────────────────
Write-Host "`n── Docker ──────────────────────────────────" -ForegroundColor Cyan

try {
    $dv = docker version --format '{{.Server.Version}}' 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Not running" }
    Check-Pass "Docker" "Docker Desktop running" "Version: $dv"
} catch {
    Check-Fail "Docker" "Docker Desktop running" $_.Exception.Message "Start Docker Desktop"
}

try {
    $mv = docker mcp version 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Not available" }
    Check-Pass "Docker" "Docker MCP Toolkit" "Available: $mv"
} catch {
    Check-Fail "Docker" "Docker MCP Toolkit" $_.Exception.Message "Enable MCP Toolkit in Docker Desktop Settings → Extensions"
}

# ─────────────────────────────────────────────
# Folders
# ─────────────────────────────────────────────
Write-Host "`n── Folders ─────────────────────────────────" -ForegroundColor Cyan

$requiredFolders = @("workspace", "logs", "catalogs", "registry", "servers", "docs", "scripts")
foreach ($folder in $requiredFolders) {
    $path = Join-Path $hubRoot $folder
    if (Test-Path $path) {
        Check-Pass "Folders" "Folder: $folder" "Exists"
    } else {
        Check-Fail "Folders" "Folder: $folder" "Missing" "Run .\scripts\setup.ps1"
    }
}

# ─────────────────────────────────────────────
# Files
# ─────────────────────────────────────────────
Write-Host "`n── Files ───────────────────────────────────" -ForegroundColor Cyan

$requiredFiles = @(".env", ".env.example", ".gitignore", "docker-compose.yml",
    "catalogs/stealtho-custom.yaml", "registry/registry.yaml",
    "docs/architecture.md", "docs/security-model.md", "docs/troubleshooting.md",
    "docs/agent-connection-guide.md", "docs/docker-mcp-guide.md",
    "docs/opencode-usage.md", "docs/codex-usage.md",
    "docs/hermes-agent-zero-usage.md", "docs/server-creation-guide.md",
    "docs/mcp-server-builder-prompt.md",
    "scripts/setup.ps1", "scripts/start-gateway.ps1", "scripts/start-sse.ps1",
    "scripts/stop.ps1", "scripts/restart.ps1", "scripts/rebuild.ps1",
    "scripts/diagnose.ps1", "scripts/test-all.ps1", "scripts/release-check.ps1",
    "scripts/list-tools.ps1", "scripts/add-server.ps1", "scripts/backup-config.ps1",
    "scripts/check-secrets.ps1")

foreach ($file in $requiredFiles) {
    $path = Join-Path $hubRoot $file
    if (Test-Path $path) {
        Check-Pass "Files" "File: $file" "Exists"
    } else {
        Check-Fail "Files" "File: $file" "Missing" "Create it"
    }
}

# ─────────────────────────────────────────────
# Docker images
# ─────────────────────────────────────────────
Write-Host "`n── Docker Images ───────────────────────────" -ForegroundColor Cyan

$expectedImages = @(
    "stealtho/filesystem-safe-mcp",
    "stealtho/agent-workspace-mcp",
    "stealtho/youtube-transcript-mcp",
    "stealtho/github-tools-mcp",
    "stealtho/web-research-mcp",
    "stealtho/docker-control-mcp",
    "stealtho/game-clipper-tools-mcp",
    "stealtho/stealtho-project-tools-mcp"
)

$existingImages = docker images --format "{{.Repository}}:{{.Tag}}"
foreach ($image in $expectedImages) {
    $found = $existingImages | Select-String -SimpleMatch "$image:latest"
    if ($found) {
        Check-Pass "Images" "Image: $image" "Built"
    } else {
        Check-Fail "Images" "Image: $image" "Not built" "Run .\scripts\rebuild.ps1"
    }
}

# ─────────────────────────────────────────────
# Server health
# ─────────────────────────────────────────────
Write-Host "`n── Server Health ───────────────────────────" -ForegroundColor Cyan

$testScript = Join-Path $hubRoot "scripts\test-all.ps1"
if (Test-Path $testScript) {
    & $testScript
} else {
    Check-Fail "Health" "Server health test" "test-all.ps1 not found" "Run setup.ps1 first"
}

# ─────────────────────────────────────────────
# Secrets check
# ─────────────────────────────────────────────
Write-Host "`n── Secrets ─────────────────────────────────" -ForegroundColor Cyan

$secretsScript = Join-Path $hubRoot "scripts\check-secrets.ps1"
if (Test-Path $secretsScript) {
    & $secretsScript
} else {
    Check-Fail "Secrets" "Secrets check" "check-secrets.ps1 not found" "Run setup.ps1 first"
}

# ─────────────────────────────────────────────
# Mount safety
# ─────────────────────────────────────────────
Write-Host "`n── Mount Safety ────────────────────────────" -ForegroundColor Cyan

$composePath = Join-Path $hubRoot "docker-compose.yml"
if (Test-Path $composePath) {
    $composeContent = Get-Content $composePath -Raw

    # Check for full-disk mounts
    $fullDiskPatterns = @("C:\\", "D:\\", "/home/", "/Users/", "/etc/", "/var/", "/System/")
    $foundFullDisk = $false
    foreach ($pattern in $fullDiskPatterns) {
        if ($composeContent -match [regex]::Escape($pattern)) {
            Check-Fail "Mounts" "Full-disk mount found" "Volume mounts $pattern" "Remove full-disk mounts from docker-compose.yml"
            $foundFullDisk = $true
        }
    }
    if (-not $foundFullDisk) {
        Check-Pass "Mounts" "No full-disk mounts" "All mounts are scoped"
    }

    # Check for privileged containers
    if ($composeContent -match "privileged:\s*true") {
        Check-Fail "Mounts" "Privileged containers" "Found privileged: true" "Remove privileged mode"
    } else {
        Check-Pass "Mounts" "No privileged containers" "OK"
    }
}

# ─────────────────────────────────────────────
# Logs
# ─────────────────────────────────────────────
Write-Host "`n── Logs ────────────────────────────────────" -ForegroundColor Cyan

$logsPath = Join-Path $hubRoot "logs"
if (Test-Path $logsPath) {
    $logFiles = Get-ChildItem $logsPath -File
    if ($logFiles.Count -gt 0) {
        Check-Pass "Logs" "Log files exist" "$($logFiles.Count) files"
    } else {
        # Not a failure — just noting
        Check-Pass "Logs" "Log directory empty" "No logs yet (gateway hasn't run)"
    }
}

# ─────────────────────────────────────────────
# Gateway start test
# ─────────────────────────────────────────────
Write-Host "`n── Gateway Test ────────────────────────────" -ForegroundColor Cyan

$catalog = Join-Path $hubRoot "catalogs\stealtho-custom.yaml"
$registry = Join-Path $hubRoot "registry\registry.yaml"
if (Test-Path $catalog -and (Get-Content $catalog -Raw).Trim().Length -gt 0) {
    Check-Pass "Gateway" "Catalog readable" "OK"
} else {
    Check-Fail "Gateway" "Catalog readable" "Empty or missing" "Add server entries to catalog"
}
if (Test-Path $registry -and (Get-Content $registry -Raw).Trim().Length -gt 0) {
    Check-Pass "Gateway" "Registry readable" "OK"
} else {
    Check-Fail "Gateway" "Registry readable" "Empty or missing" "Add server entries to registry"
}

# ─────────────────────────────────────────────
# No secrets committed check
# ─────────────────────────────────────────────
Write-Host "`n── Git Security ───────────────────────────" -ForegroundColor Cyan

$gitDir = Join-Path $hubRoot ".git"
if (Test-Path $gitDir) {
    # Check if .env is tracked
    $envTracked = git -C $hubRoot ls-files .env 2>&1
    if ([string]::IsNullOrWhiteSpace($envTracked)) {
        Check-Pass "Git" ".env not tracked" "OK (gitignored)"
    } else {
        Check-Fail "Git" ".env is tracked" ".env is in git! Remove it!" "git rm --cached .env && echo '.env' >> .gitignore"
    }
} else {
    Check-Pass "Git" "Git repo" "No .git directory (not a repo)"
}

# ─────────────────────────────────────────────
# Summary
# ─────────────────────────────────────────────
Write-Host "`n═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
if ($failCount -eq 0) {
    Write-Host "  RELEASE CHECK PASSED — All $passCount checks passed!" -ForegroundColor Green
    Write-Host "  The StealthO MCP Hub is ready for use." -ForegroundColor Green
} else {
    Write-Host "  RELEASE CHECK FAILED — $failCount checks failed" -ForegroundColor Red
    Write-Host "  Review the [FAIL] messages above and fix before proceeding." -ForegroundColor Yellow
    Write-Host "  Summary: $passCount passed, $failCount failed" -ForegroundColor Yellow
}
Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
