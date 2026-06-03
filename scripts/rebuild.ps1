#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Rebuild all custom MCP server Docker images.
.DESCRIPTION
    Rebuilds all Docker images for custom StealthO MCP servers,
    then restarts the gateway.
.PARAMETER Server
    Rebuild only a specific server (e.g. -Server "filesystem-safe").
.PARAMETER SSE
    Start gateway in SSE mode after rebuild.
.PARAMETER Port
    Port for SSE mode (default: 8811).
.EXAMPLE
    .\scripts\rebuild.ps1
    .\scripts\rebuild.ps1 -Server filesystem-safe
    .\scripts\rebuild.ps1 -SSE
#>

param(
    [string]$Server = "",
    [switch]$SSE,
    [int]$Port = 8811
)

$ErrorActionPreference = "Continue"
$hubRoot = Resolve-Path "$PSScriptRoot\.."

Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  Rebuilding MCP Server Images" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan

$serversDir = Join-Path $hubRoot "servers"

if ($Server -ne "") {
    $serverDirs = @(Get-ChildItem $serversDir -Directory | Where-Object { $_.Name -eq $Server })
} else {
    $serverDirs = Get-ChildItem $serversDir -Directory | Where-Object { $_.Name -ne "_template" }
}

if ($serverDirs.Count -eq 0) {
    if ($Server -ne "") {
        Write-Host "`nServer '$Server' not found in servers/ directory." -ForegroundColor Red
        exit 1
    } else {
        Write-Host "`nNo custom server directories found in servers/ (excluding _template)." -ForegroundColor Yellow
        exit 0
    }
}

$built = 0
$failed = 0

foreach ($serverDir in $serverDirs) {
    $serverName = $serverDir.Name
    $dockerfile = Join-Path $serverDir.FullName "Dockerfile"

    if (-not (Test-Path $dockerfile)) {
        Write-Host "  [SKIP] $serverName (no Dockerfile)" -ForegroundColor Yellow
        continue
    }

    $imageTag = "stealtho/${serverName}-mcp:latest"
    Write-Host "`n  Building $imageTag ..." -ForegroundColor Cyan

    $output = docker build -t $imageTag $serverDir.FullName 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  [OK] $imageTag built successfully" -ForegroundColor Green
        $built++
    } else {
        Write-Host "  [FAIL] $imageTag build failed" -ForegroundColor Red
        $output | ForEach-Object { Write-Host "    $_" -ForegroundColor Gray }
        $failed++
    }
}

# Summary
Write-Host "`n═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  Build Summary" -ForegroundColor Cyan
Write-Host "    Built:  $built" -ForegroundColor Green
if ($failed -gt 0) {
    Write-Host "    Failed: $failed" -ForegroundColor Red
}
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan

# Restart gateway
Write-Host "`nRestarting gateway..." -ForegroundColor Cyan
$restartScript = Join-Path $hubRoot "scripts\restart.ps1"
if ($SSE) {
    & $restartScript -SSE -Port $Port
} else {
    & $restartScript
}
