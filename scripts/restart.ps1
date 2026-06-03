#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Restart the MCP Gateway.
.DESCRIPTION
    Stops all containers, then starts the gateway.
.PARAMETER SSE
    Enable SSE transport after restart.
.PARAMETER Port
    Port for SSE mode (default: 8811).
.EXAMPLE
    .\scripts\restart.ps1
    .\scripts\restart.ps1 -SSE
#>

param(
    [switch]$SSE,
    [int]$Port = 8811
)

$ErrorActionPreference = "Stop"
$hubRoot = Resolve-Path "$PSScriptRoot\.."

Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  Restarting MCP Gateway" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan

# Step 1: Stop
Write-Host "`n[1/2] Stopping current containers..." -ForegroundColor Cyan
$stopScript = Join-Path $hubRoot "scripts\stop.ps1"
& $stopScript

# Step 2: Start
Write-Host "`n[2/2] Starting gateway..." -ForegroundColor Cyan
$startScript = Join-Path $hubRoot "scripts\start-gateway.ps1"
if ($SSE) {
    & $startScript -SSE -Port $Port
} else {
    & $startScript
}
