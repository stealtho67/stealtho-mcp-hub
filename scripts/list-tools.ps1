#!/usr/bin/env pwsh
<#
.SYNOPSIS
    List all MCP tools available through the gateway.
.DESCRIPTION
    Reads the catalog and registry to list all registered MCP servers
    and their available tools. Does not require the gateway to be running.
.EXAMPLE
    .\scripts\list-tools.ps1
#>

$ErrorActionPreference = "Continue"
$hubRoot = Resolve-Path "$PSScriptRoot\.."

$catalogPath = Join-Path $hubRoot "catalogs\stealtho-custom.yaml"
$registryPath = Join-Path $hubRoot "registry\registry.yaml"

Write-Host "╔═══════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     MCP Server Tools — Registry           ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════╝" -ForegroundColor Cyan

# Read catalog
if (-not (Test-Path $catalogPath)) {
    Write-Host "`n[ERROR] Catalog not found: $catalogPath" -ForegroundColor Red
    Write-Host "Run .\scripts\setup.ps1 first." -ForegroundColor Yellow
    exit 1
}

$catalog = Get-Content $catalogPath -Raw

# Read registry
if (-not (Test-Path $registryPath)) {
    Write-Host "`n[ERROR] Registry not found: $registryPath" -ForegroundColor Red
    Write-Host "Run .\scripts\setup.ps1 first." -ForegroundColor Yellow
    exit 1
}

$registry = Get-Content $registryPath -Raw

# Parse catalog entries using basic text matching
$serverBlocks = $catalog -split "(?=^- name:)" | Where-Object { $_ -match "name:" }
$toolCount = 0
$serverCount = 0

if ($serverBlocks.Count -eq 0) {
    Write-Host "`nNo servers defined in catalog." -ForegroundColor Yellow
    Write-Host "Add servers to catalogs\stealtho-custom.yaml" -ForegroundColor Gray
    exit 0
}

foreach ($block in $serverBlocks) {
    if ($block -match "name: (\S+)") {
        $serverName = $Matches[1]
        $serverCount++
        $description = ""
        if ($block -match "description: (.+)") {
            $description = $Matches[1]
        }

        Write-Host "`n── $serverName ─────────────────────────" -ForegroundColor White
        if ($description) {
            Write-Host "  $description" -ForegroundColor Gray
        }

        # Check registry for this server
        $hasRegistryEntry = $registry -match "$serverName:"
        if ($hasRegistryEntry) {
            Write-Host "  Registry: CONFIGURED" -ForegroundColor Green

            # Extract image from registry
            if ($registry -match "$serverName:[\s\S]*?image: (.+)") {
                Write-Host "  Image:    $($Matches[1])" -ForegroundColor Gray
            }
        } else {
            Write-Host "  Registry: NOT CONFIGURED" -ForegroundColor Red
        }

        # List tools
        $toolSection = $block -split "tools:" | Select-Object -Skip 1
        if ($toolSection) {
            $tools = $toolSection[0] -split "`n" | Where-Object { $_ -match "^\s*-\s+(\S+)" }
            if ($tools.Count -gt 0) {
                Write-Host "  Tools:" -ForegroundColor Yellow
                foreach ($tool in $tools) {
                    if ($tool -match "^\s*-\s+(\S+)") {
                        Write-Host "    • $($Matches[1])" -ForegroundColor Gray
                        $toolCount++
                    }
                }
            } else {
                Write-Host "  Tools: (none listed)" -ForegroundColor Yellow
            }
        }
    }
}

Write-Host "`n═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  Servers: $serverCount" -ForegroundColor White
Write-Host "  Tools:   $toolCount" -ForegroundColor White
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan

# Also list via docker mcp if gateway is running
try {
    $serverList = docker mcp server list 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`nActive Servers (from running gateway):" -ForegroundColor Green
        $serverList | ForEach-Object { Write-Host "  $_" -ForegroundColor Gray }
    }
} catch {
    # Gateway not running, that's fine
}
