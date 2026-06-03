#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Interactive script to add a new MCP server to the StealthO Hub.
.DESCRIPTION
    Prompts for server details, creates catalog entry, updates registry.
.EXAMPLE
    .\scripts\add-server.ps1
#>

$ErrorActionPreference = "Continue"
$hubRoot = Resolve-Path "$PSScriptRoot\.."

Write-Host "╔═══════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     Add New MCP Server                    ║" -ForegroundColor Cyan
Write-Host "╚═══════════════════════════════════════════╝" -ForegroundColor Cyan

Write-Host "`nThis will add a new MCP server to the StealthO Hub." -ForegroundColor White
Write-Host "The server must already exist at: servers/<name>/" -ForegroundColor Gray

# ─────────────────────────────────────────────
# Collect server info
# ─────────────────────────────────────────────
Write-Host "`n── Server Details ───────────────────────────" -ForegroundColor Cyan

$serverName = Read-Host "Server name (kebab-case, e.g. 'my-tools')"
if ([string]::IsNullOrWhiteSpace($serverName)) {
    Write-Host "Server name is required. Aborting." -ForegroundColor Red
    exit 1
}

$serverDir = Join-Path $hubRoot "servers" $serverName
if (-not (Test-Path $serverDir)) {
    Write-Host "Server directory not found: $serverDir" -ForegroundColor Yellow
    $createDir = Read-Host "Create it now? (y/n)"
    if ($createDir -eq "y") {
        New-Item -ItemType Directory -Path $serverDir -Force | Out-Null
        Write-Host "Created $serverDir" -ForegroundColor Green
        Write-Host "You'll need to create server.py and Dockerfile manually." -ForegroundColor Yellow
    } else {
        Write-Host "Aborting." -ForegroundColor Yellow
        exit 1
    }
}

$description = Read-Host "Short description of what this server does"
if ([string]::IsNullOrWhiteSpace($description)) {
    $description = $serverName
}

# ─────────────────────────────────────────────
# Collect tools
# ─────────────────────────────────────────────
Write-Host "`n── Tool Definitions ─────────────────────────" -ForegroundColor Cyan
Write-Host "Enter tool names one at a time. Leave empty to finish." -ForegroundColor Gray

$tools = @()
do {
    $toolName = Read-Host "  Tool name (snake_case)"
    if (-not [string]::IsNullOrWhiteSpace($toolName)) {
        $tools += $toolName
    }
} while (-not [string]::IsNullOrWhiteSpace($toolName))

if ($tools.Count -eq 0) {
    Write-Host "No tools entered. Adding with empty tool list." -ForegroundColor Yellow
}

# ─────────────────────────────────────────────
# Collect image info
# ─────────────────────────────────────────────
Write-Host "`n── Docker Image ─────────────────────────────" -ForegroundColor Cyan

$defaultImage = "stealtho/${serverName}-mcp:latest"
$image = Read-Host "Docker image tag (default: $defaultImage)"
if ([string]::IsNullOrWhiteSpace($image)) {
    $image = $defaultImage
}

$defaultCommand = '["python", "server.py"]'
$command = Read-Host "Container command (default: $defaultCommand)"
if ([string]::IsNullOrWhiteSpace($command)) {
    $command = $defaultCommand
}

# ─────────────────────────────────────────────
# Collect secrets
# ─────────────────────────────────────────────
Write-Host "`n── Required Secrets ─────────────────────────" -ForegroundColor Cyan
Write-Host "Enter environment variable names one at a time. Leave empty to finish." -ForegroundColor Gray

$secrets = @()
do {
    $secretName = Read-Host "  Env var name (e.g. MY_API_KEY)"
    if (-not [string]::IsNullOrWhiteSpace($secretName)) {
        $secrets += $secretName
        Write-Host "    Add $secretName to .env and .env.example" -ForegroundColor Yellow
    }
} while (-not [string]::IsNullOrWhiteSpace($secretName))

# ─────────────────────────────────────────────
# Update catalog
# ─────────────────────────────────────────────
Write-Host "`n── Updating Catalog ────────────────────────" -ForegroundColor Cyan

$catalogPath = Join-Path $hubRoot "catalogs\stealtho-custom.yaml"
$catalogContent = Get-Content $catalogPath -Raw

$toolEntries = $tools | ForEach-Object { "          - $_" }
$toolBlock = $toolEntries -join "`n"
if ($toolBlock) { $toolBlock = "`n        tools:`n$toolBlock" }

$serverEntry = @"

      - name: $serverName
        description: $description$toolBlock
"@

# Insert before the last line (before close of servers list)
$insertPoint = $catalogContent.LastIndexOf("    servers:")
if ($insertPoint -ge 0) {
    # Find where servers list ends (closing of the servers block)
    $catalogContent = $catalogContent.TrimEnd() + $serverEntry + "`n"
} else {
    $catalogContent = $catalogContent.TrimEnd() + @"

  - name: stealtho-custom
    description: StealthO custom MCP servers
    servers:
      - name: $serverName
        description: $description$toolBlock
"@
}

$catalogContent | Out-File $catalogPath -Encoding UTF8 -NoNewline
Write-Host "Updated catalog: $catalogPath" -ForegroundColor Green

# ─────────────────────────────────────────────
# Update registry
# ─────────────────────────────────────────────
Write-Host "`n── Updating Registry ────────────────────────" -ForegroundColor Cyan

$registryPath = Join-Path $hubRoot "registry\registry.yaml"
$registryContent = Get-Content $registryPath -Raw

$secretEntries = $secrets | ForEach-Object { "      - $_" }
$secretBlock = $secretEntries -join "`n"
if ($secretBlock) { $secretBlock = "`n    env:`n$secretBlock" }

$serverEntry = @"

  $serverName:
    type: docker
    image: $image
    command: $command$secretBlock
"@

if ($registryContent.Trim() -eq 'version: "1"' -or $registryContent.Trim() -eq 'version: "1"' -or $registryContent.Trim() -eq 'version: "1"' -or $registryContent -match 'servers: \{\}') {
    $registryContent = @"
version: "1"
servers:
  $serverName:
    type: docker
    image: $image
    command: $command$secretBlock
"@
} else {
    $registryContent = $registryContent.TrimEnd() + $serverEntry
}

$registryContent | Out-File $registryPath -Encoding UTF8 -NoNewline
Write-Host "Updated registry: $registryPath" -ForegroundColor Green

# ─────────────────────────────────────────────
# Done
# ─────────────────────────────────────────────
Write-Host "`n═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  Server added: $serverName" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "`nNext steps:"
Write-Host "  1. Implement the server in: servers/$serverName/"
if ($secrets.Count -gt 0) {
    Write-Host "  2. Add secrets to .env: $($secrets -join ', ')"
    Write-Host "  3. Add secrets to .env.example (with 'replace_me' values)"
}
Write-Host "  4. Build: docker build -t $image servers/$serverName/"
Write-Host "  5. Restart gateway: .\scripts\restart.ps1"
Write-Host "  6. Verify: .\scripts\list-tools.ps1"
Write-Host ""
