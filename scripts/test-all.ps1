#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Test all MCP servers by running health checks.
.DESCRIPTION
    Runs a health check on each MCP server container and displays
    a SERVER HEALTH REPORT table with PASS/FAIL/PARTIAL status.
.EXAMPLE
    .\scripts\test-all.ps1
#>

$ErrorActionPreference = "Continue"
$hubRoot = Resolve-Path "$PSScriptRoot\.."

Write-Host "╔═══════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║        StealthO MCP — Server Health Report        ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

$servers = @(
    @{ Name = "filesystem-safe"; Container = "stealtho-filesystem-safe"; Image = "stealtho/filesystem-safe-mcp:latest" },
    @{ Name = "agent-workspace"; Container = "stealtho-agent-workspace"; Image = "stealtho/agent-workspace-mcp:latest" },
    @{ Name = "youtube-transcript"; Container = "stealtho-youtube-transcript"; Image = "stealtho/youtube-transcript-mcp:latest" },
    @{ Name = "github-tools"; Container = "stealtho-github-tools"; Image = "stealtho/github-tools-mcp:latest" },
    @{ Name = "web-research"; Container = "stealtho-web-research"; Image = "stealtho/web-research-mcp:latest" },
    @{ Name = "docker-control"; Container = "stealtho-docker-control"; Image = "stealtho/docker-control-mcp:latest" },
    @{ Name = "game-clipper-tools"; Container = "stealtho-game-clipper-tools"; Image = "stealtho/game-clipper-tools-mcp:latest" },
    @{ Name = "stealtho-project-tools"; Container = "stealtho-stealtho-project-tools"; Image = "stealtho/stealtho-project-tools-mcp:latest" }
)

# Table header
Write-Host ("{0,-25} {1,-10} {2,-10} {3,-20}" -f "Server", "Image", "Container", "Result") -ForegroundColor White
Write-Host ("{0,-25} {1,-10} {2,-10} {3,-20}" -f ("-"*25), ("-"*10), ("-"*10), ("-"*20)) -ForegroundColor Gray

$passCount = 0
$failCount = 0

foreach ($server in $servers) {
    $name = $server.Name
    $container = $server.Container
    $image = $server.Image
    $statuses = @()

    # Check 1: Docker image exists
    $imageExists = docker images --format "{{.Repository}}:{{.Tag}}" | Select-String -SimpleMatch $image
    if ($imageExists) {
        $statuses += "IMG_OK"
    } else {
        $statuses += "IMG_MISSING"
    }

    # Check 2: Container is running
    $containerRunning = docker ps --filter "name=$container" --filter "status=running" --format "{{.Names}}"
    if ($containerRunning -eq $container) {
        $statuses += "RUNNING"
    } else {
        # Check if container exists but is not running
        $containerExists = docker ps -a --filter "name=$container" --format "{{.Names}}"
        if ($containerExists -eq $container) {
            $statuses += "STOPPED"
        } else {
            $statuses += "NOT_FOUND"
        }
    }

    # Determine overall status
    $result = ""
    $color = ""
    if ($statuses -contains "IMG_MISSING" -and $statuses -contains "NOT_FOUND") {
        $result = "FAIL"
        $color = "Red"
        $failCount++
    } elseif ($statuses -contains "IMG_OK" -and $statuses -contains "RUNNING") {
        $result = "PASS"
        $color = "Green"
        $passCount++
    } elseif ($statuses -contains "IMG_OK" -and $statuses -contains "STOPPED") {
        $result = "PARTIAL"
        $color = "Yellow"
        $failCount++
    } elseif ($statuses -contains "IMG_OK" -and $statuses -contains "NOT_FOUND") {
        $result = "PARTIAL"
        $color = "Yellow"
        $failCount++
    } else {
        $result = "FAIL"
        $color = "Red"
        $failCount++
    }

    $statusStr = $statuses -join "/"
    Write-Host ("{0,-25} {1,-10} {2,-10} " -f $name, ($image -replace 'stealtho/', ''), $container) -NoNewline
    Write-Host ("{0,-20}" -f $result) -ForegroundColor $color
}

# Summary
Write-Host ""
Write-Host "╔═══════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  Summary: $passCount passed, $failCount failed" -ForegroundColor $(if ($failCount -eq 0) { "Green" } else { "Yellow" })
Write-Host "╚═══════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

if ($failCount -gt 0) {
    Write-Host "Actions to fix failures:" -ForegroundColor Yellow
    Write-Host "  • Run .\scripts\rebuild.ps1 to rebuild missing images" -ForegroundColor Gray
    Write-Host "  • Run .\scripts\start-gateway.ps1 to start containers" -ForegroundColor Gray
    Write-Host "  • Run .\scripts\diagnose.ps1 for detailed diagnostics" -ForegroundColor Gray
}
