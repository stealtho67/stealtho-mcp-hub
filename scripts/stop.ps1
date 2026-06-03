#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Stop the MCP Gateway and all MCP server containers.
.DESCRIPTION
    Stops and removes the stealtho-mcp-gateway and all
    stealtho-* MCP server containers.
.EXAMPLE
    .\scripts\stop.ps1
#>

$ErrorActionPreference = "Continue"

Write-Host "Stopping StealthO MCP containers..." -ForegroundColor Cyan

$containers = @(
    "stealtho-mcp-gateway",
    "stealtho-filesystem-safe",
    "stealtho-agent-workspace",
    "stealtho-youtube-transcript",
    "stealtho-github-tools",
    "stealtho-web-research",
    "stealtho-docker-control",
    "stealtho-game-clipper-tools",
    "stealtho-stealtho-project-tools"
)

$stopped = 0
$removed = 0

foreach ($container in $containers) {
    $exists = docker ps -a --filter "name=$container" --format "{{.Names}}" 2>&1
    if ($exists -eq $container) {
        Write-Host "  Stopping $container ..." -ForegroundColor Gray
        docker stop $container 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) { $stopped++ }

        Write-Host "  Removing $container ..." -ForegroundColor Gray
        docker rm $container 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) { $removed++ }
    }
}

Write-Host "`nDone." -ForegroundColor Green
Write-Host "  Containers stopped: $stopped" -ForegroundColor Cyan
Write-Host "  Containers removed: $removed" -ForegroundColor Cyan

if ($stopped -eq 0 -and $removed -eq 0) {
    Write-Host "  (No containers were running)" -ForegroundColor Yellow
}
