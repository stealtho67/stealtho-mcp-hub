#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Backup all configuration files to a timestamped folder.
.DESCRIPTION
    Creates a timestamped backup of catalogs, registry, .env,
    docker-compose.yml, and other config files.
.EXAMPLE
    .\scripts\backup-config.ps1
#>

$ErrorActionPreference = "Continue"
$hubRoot = Resolve-Path "$PSScriptRoot\.."
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$backupDir = Join-Path $hubRoot "backup\config-$timestamp"

Write-Host "Backing up configuration to: $backupDir" -ForegroundColor Cyan

# Files to back up
$backupItems = @(
    ".env",
    ".env.example",
    ".gitignore",
    "docker-compose.yml",
    "catalogs/",
    "registry/"
)

# Create backup directory
New-Item -ItemType Directory -Path $backupDir -Force | Out-Null

$copied = 0
$failed = 0

foreach ($item in $backupItems) {
    $sourcePath = Join-Path $hubRoot $item
    $destPath = Join-Path $backupDir $item

    if (Test-Path $sourcePath) {
        # For directories, create destination and copy recursively
        if ($item.EndsWith("/") -or (Get-Item $sourcePath) -is [System.IO.DirectoryInfo]) {
            $destPath = $destPath.TrimEnd("/")
            Copy-Item -Path $sourcePath -Destination $destPath -Recurse -Force -ErrorAction SilentlyContinue
            if ($?) {
                Write-Host "  [OK] Backed up $item" -ForegroundColor Green
                $copied++
            } else {
                Write-Host "  [FAIL] Could not back up $item" -ForegroundColor Red
                $failed++
            }
        } else {
            # For files, ensure parent directory exists
            $parentDir = Split-Path $destPath -Parent
            if (-not (Test-Path $parentDir)) {
                New-Item -ItemType Directory -Path $parentDir -Force | Out-Null
            }
            Copy-Item -Path $sourcePath -Destination $destPath -Force -ErrorAction SilentlyContinue
            if ($?) {
                Write-Host "  [OK] Backed up $item" -ForegroundColor Green
                $copied++
            } else {
                Write-Host "  [FAIL] Could not back up $item" -ForegroundColor Red
                $failed++
            }
        }
    } else {
        Write-Host "  [SKIP] $item does not exist" -ForegroundColor Yellow
    }
}

Write-Host "`nBackup complete." -ForegroundColor Green
Write-Host "  Location: $backupDir" -ForegroundColor Cyan
Write-Host "  Files:    $copied backed up, $failed failed" -ForegroundColor Cyan

if ($failed -gt 0) {
    Write-Host "  Some items failed to back up." -ForegroundColor Yellow
}
