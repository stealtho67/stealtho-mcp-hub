#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Full diagnostic report for the StealthO MCP Hub.
.DESCRIPTION
    Checks all components and generates a report at logs/diagnose-report.md.
.EXAMPLE
    .\scripts\diagnose.ps1
#>

$ErrorActionPreference = "Continue"
$hubRoot = Resolve-Path "$PSScriptRoot\.."
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$reportPath = Join-Path $hubRoot "logs\diagnose-report.md"

function Check($name, $scriptBlock) {
    try {
        $result = & $scriptBlock
        if ($LASTEXITCODE -eq 0 -or $LASTEXITCODE -eq $null) {
            return @{ Status = "PASS"; Detail = $result }
        } else {
            return @{ Status = "FAIL"; Detail = $result }
        }
    } catch {
        return @{ Status = "FAIL"; Detail = $_.Exception.Message }
    }
}

$results = @{}

# ─────────────────────────────────────────────
# 1. Docker
# ─────────────────────────────────────────────
$results["Docker Desktop"] = Check "Docker Desktop" { docker version --format '{{.Server.Version}}' 2>&1 }
$results["Docker Containers"] = Check "Docker Containers" { docker ps --format '{{.Names}}' 2>&1 }
$results["MCP Images"] = Check "MCP Images" { docker images --format '{{.Repository}}:{{.Tag}}' | Select-String "stealtho" 2>&1 }

# ─────────────────────────────────────────────
# 2. Docker MCP
# ─────────────────────────────────────────────
$results["Docker MCP"] = Check "Docker MCP" { docker mcp version 2>&1 }
$results["MCP Server List"] = Check "MCP Server List" { docker mcp server list 2>&1 }

# ─────────────────────────────────────────────
# 3. Catalogs
# ─────────────────────────────────────────────
$catalogPath = Join-Path $hubRoot "catalogs\stealtho-custom.yaml"
$results["Catalog Exists"] = Check "Catalog Exists" {
    if (Test-Path $catalogPath) { "Found at $catalogPath" } else { throw "Not found" }
}

if (Test-Path $catalogPath) {
    $catalogContent = Get-Content $catalogPath -Raw
    $results["Catalog Non-Empty"] = Check "Catalog Non-Empty" {
        if ([string]::IsNullOrWhiteSpace($catalogContent)) { throw "Catalog is empty" } else { "OK" }
    }
    $results["Catalog Has Servers"] = Check "Catalog Has Servers" {
        if ($catalogContent -match "servers:") { "Has server definitions" } else { throw "No servers defined" }
    }
}

# ─────────────────────────────────────────────
# 4. Registry
# ─────────────────────────────────────────────
$registryPath = Join-Path $hubRoot "registry\registry.yaml"
$results["Registry Exists"] = Check "Registry Exists" {
    if (Test-Path $registryPath) { "Found at $registryPath" } else { throw "Not found" }
}

if (Test-Path $registryPath) {
    $registryContent = Get-Content $registryPath -Raw
    $results["Registry Non-Empty"] = Check "Registry Non-Empty" {
        if ([string]::IsNullOrWhiteSpace($registryContent)) { throw "Registry is empty" } else { "OK" }
    }
}

# ─────────────────────────────────────────────
# 5. Server directories
# ─────────────────────────────────────────────
$serversDir = Join-Path $hubRoot "servers"
$serverDirs = Get-ChildItem $serversDir -Directory | Where-Object { $_.Name -ne "_template" }
$results["Server Dirs"] = Check "Server Dirs" {
    if ($serverDirs.Count -gt 0) { "$($serverDirs.Count) server directories: $($serverDirs.Name -join ', ')" }
    else { throw "No server directories found" }
}

# Check each server has a Dockerfile
$missingDockerfile = @()
foreach ($dir in $serverDirs) {
    $df = Join-Path $dir.FullName "Dockerfile"
    if (-not (Test-Path $df)) { $missingDockerfile += $dir.Name }
}
$results["Server Dockerfiles"] = Check "Server Dockerfiles" {
    if ($missingDockerfile.Count -eq 0) { "All servers have Dockerfiles" }
    else { throw "Missing Dockerfiles: $($missingDockerfile -join ', ')" }
}

# ─────────────────────────────────────────────
# 6. Workspace
# ─────────────────────────────────────────────
$workspacePath = Join-Path $hubRoot "workspace"
$results["Workspace Dir"] = Check "Workspace Dir" {
    if (Test-Path $workspacePath) { "Found" } else { throw "Not found" }
}

# ─────────────────────────────────────────────
# 7. Logs
# ─────────────────────────────────────────────
$logsPath = Join-Path $hubRoot "logs"
$results["Logs Dir"] = Check "Logs Dir" {
    if (Test-Path $logsPath) { "Found" } else { throw "Not found" }
}
$logFiles = Get-ChildItem $logsPath -File
$results["Log Files"] = Check "Log Files" {
    if ($logFiles.Count -gt 0) { "$($logFiles.Count) log files found" } else { "No log files (empty directory)" }
}

# ─────────────────────────────────────────────
# 8. Port check (if SSE)
# ─────────────────────────────────────────────
$portCheck = netstat -ano | Select-String ":8811"
$results["Port 8811"] = Check "Port 8811" {
    if ($portCheck) { "Port 8811 is in use" } else { "Port 8811 is free" }
}

# ─────────────────────────────────────────────
# 9. Required files
# ─────────────────────────────────────────────
$requiredFiles = @(
    ".env",
    ".env.example",
    ".gitignore",
    "catalogs/stealtho-custom.yaml",
    "registry/registry.yaml",
    "docker-compose.yml"
)

$missingFiles = @()
foreach ($file in $requiredFiles) {
    $path = Join-Path $hubRoot $file
    if (-not (Test-Path $path)) { $missingFiles += $file }
}
$results["Required Files"] = Check "Required Files" {
    if ($missingFiles.Count -eq 0) { "All required files present" }
    else { throw "Missing: $($missingFiles -join ', ')" }
}

# ─────────────────────────────────────────────
# Build report
# ─────────────────────────────────────────────
Write-Host "Generating diagnostic report..." -ForegroundColor Cyan

$passCount = ($results.Values | Where-Object { $_.Status -eq "PASS" }).Count
$failCount = ($results.Values | Where-Object { $_.Status -eq "FAIL" }).Count
$totalCount = $results.Count

$reportLines = @(
    "# Diagnostic Report — StealthO MCP Hub",
    "",
    "**Generated:** $timestamp",
    "**Hub Root:** $hubRoot",
    "",
    "## Summary",
    "",
    "- **Passed:** $passCount / $totalCount",
    "- **Failed:** $failCount / $totalCount",
    "",
    "---",
    "",
    "## Detailed Checks",
    "",
    "| Check | Status | Detail |",
    "|-------|--------|--------|"
)

foreach ($key in $results.Keys | Sort-Object) {
    $result = $results[$key]
    $icon = if ($result.Status -eq "PASS") { "✅" } else { "❌" }
    $detail = ($result.Detail -replace '\|', '/') -replace "`n", " "
    $reportLines += "| $key | $icon $($result.Status) | $detail |"
}

$reportLines += @(
    "",
    "---",
    "",
    "## How to Fix Failures",
    "",
    "See [docs/troubleshooting.md](docs/troubleshooting.md) for detailed fix instructions.",
    "",
    "Quick commands:",
    "- `.\scripts\setup.ps1` — re-run setup",
    "- `.\scripts\rebuild.ps1` — rebuild all Docker images",
    "- `.\scripts\restart.ps1` — restart gateway",
    "- `.\scripts\check-secrets.ps1` — verify secrets",
    ""
)

$reportContent = $reportLines -join "`n"
$reportContent | Out-File -FilePath $reportPath -Encoding UTF8

Write-Host "`nDiagnostic Report" -ForegroundColor Cyan
Write-Host "  Passed: $passCount / $totalCount" -ForegroundColor Green
if ($failCount -gt 0) {
    Write-Host "  Failed: $failCount / $totalCount" -ForegroundColor Red
    foreach ($key in $results.Keys | Sort-Object) {
        if ($results[$key].Status -eq "FAIL") {
            Write-Host "    ❌ $key — $($results[$key].Detail)" -ForegroundColor Red
        }
    }
}
Write-Host "`nFull report saved to: logs/diagnose-report.md" -ForegroundColor Cyan
