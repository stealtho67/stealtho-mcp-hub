#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Start the MCP Gateway in stdio mode (default) or SSE mode.
.DESCRIPTION
    Starts the Docker MCP Gateway with the StealthO catalog and registry.
    Default mode: stdio (for local agent integration).
    Use -SSE flag for network-accessible mode.
.PARAMETER SSE
    Enable SSE (HTTP) transport instead of stdio.
.PARAMETER Port
    Port for SSE mode (default: 8811).
.EXAMPLE
    .\scripts\start-gateway.ps1
    .\scripts\start-gateway.ps1 -SSE
    .\scripts\start-gateway.ps1 -SSE -Port 8811
#>

param(
    [switch]$SSE,
    [int]$Port = 8811
)

$ErrorActionPreference = "Stop"
$hubRoot = Resolve-Path "$PSScriptRoot\.."

function Write-Step($message) {
    Write-Host "[STEP] $message" -ForegroundColor Cyan
}

function Write-Ok($message) {
    Write-Host "  [OK] $message" -ForegroundColor Green
}

function Write-Fail($message, $fixHint) {
    Write-Host "  [FAIL] $message" -ForegroundColor Red
    if ($fixHint) {
        Write-Host "         Fix: $fixHint" -ForegroundColor Yellow
        }
    }

# ─────────────────────────────────────────────
# 1. Check Docker is running
# ─────────────────────────────────────────────
Write-Step "1/4 — Checking Docker"

try {
    $version = docker version --format '{{.Server.Version}}' 2>&1
    if ($LASTEXITCODE -ne 0) { throw "Docker not responding" }
    Write-Ok "Docker Desktop $version is running"
} catch {
    Write-Fail "Docker Desktop is not running." "Start Docker Desktop and try again."
    exit 1
}

# ─────────────────────────────────────────────
# 2. Check docker mcp exists
# ─────────────────────────────────────────────
Write-Step "2/4 — Checking Docker MCP Toolkit"

try {
    $mcpVersion = docker mcp version 2>&1
    if ($LASTEXITCODE -ne 0) { throw "docker mcp not available" }
    Write-Ok "Docker MCP Toolkit is available"
} catch {
    Write-Fail "Docker MCP Toolkit is not available." "Open Docker Desktop → Settings → Extensions → Enable MCP Toolkit → Apply & Restart"
    exit 1
}

# ─────────────────────────────────────────────
# 3. Check catalog and registry
# ─────────────────────────────────────────────
Write-Step "3/4 — Checking catalog and registry"

$catalogPath = Join-Path $hubRoot "catalogs\stealtho-custom.yaml"
$registryPath = Join-Path $hubRoot "registry\registry.yaml"

if (-not (Test-Path $catalogPath)) {
    Write-Fail "Catalog not found: $catalogPath" "Run .\scripts\setup.ps1 first"
    exit 1
}
Write-Ok "Catalog found: catalogs/stealtho-custom.yaml"

if (-not (Test-Path $registryPath)) {
    Write-Fail "Registry not found: $registryPath" "Run .\scripts\setup.ps1 first"
    exit 1
}
Write-Ok "Registry found: registry/registry.yaml"

# ─────────────────────────────────────────────
# 4. Start gateway
# ─────────────────────────────────────────────
Write-Step "4/4 — Starting gateway"

$transport = if ($SSE) { "sse" } else { "stdio" }

Write-Host "`n  Mode:      $transport" -ForegroundColor White
if ($SSE) {
    Write-Host "  Port:      $Port" -ForegroundColor White
}
Write-Host "  Catalog:   $catalogPath" -ForegroundColor White
Write-Host "  Registry:  $registryPath" -ForegroundColor White

if ($SSE) {
    Write-Host "`n  ⚠ SECURITY WARNING: SSE mode exposes the gateway on localhost:$Port" -ForegroundColor Yellow
    Write-Host "  Only use on trusted local networks." -ForegroundColor Yellow
    Write-Host "  Do NOT expose to the public internet." -ForegroundColor Yellow
}

Write-Host "`n  Starting gateway...`n" -ForegroundColor Green

$catalogRel = ".\catalogs\stealtho-custom.yaml"
$registryRel = ".\registry\registry.yaml"

if ($SSE) {
    docker mcp gateway run `
        --transport sse `
        --catalog $catalogRel `
        --registry $registryRel `
        --port $Port
} else {
    docker mcp gateway run `
        --transport stdio `
        --catalog $catalogRel `
        --registry $registryRel
}
