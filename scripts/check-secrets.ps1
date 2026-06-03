#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Check which required secrets are set in .env.
.DESCRIPTION
    Reads .env and checks for required secret variables.
    Reports only MISSING or OK per secret — never prints values.
.EXAMPLE
    .\scripts\check-secrets.ps1
#>

$ErrorActionPreference = "Continue"
$hubRoot = Resolve-Path "$PSScriptRoot\.."
$envFile = Join-Path $hubRoot ".env"

Write-Host "Checking secrets in .env..." -ForegroundColor Cyan

if (-not (Test-Path $envFile)) {
    Write-Host "  [ERROR] .env file not found at $envFile" -ForegroundColor Red
    Write-Host "  Create .env from .env.example: Copy-Item .env.example .env" -ForegroundColor Yellow
    exit 1
}

# Parse .env file — extract variable names and whether they have non-empty values
$envVars = @{}
Get-Content $envFile | ForEach-Object {
    if ($_ -match "^([A-Za-z_][A-Za-z0-9_]*)=(.*)") {
        $name = $Matches[1]
        $value = $Matches[2]
        $envVars[$name] = $value
    }
}

# Define secrets to check (known sensitive variables)
$requiredSecrets = @(
    "GITHUB_TOKEN",
    "YOUTUBE_API_KEY",
    "SEARCH_API_KEY",
    "OPENAI_API_KEY"
)

# Check for unknown secrets too (any env var that might be a secret)
$allKeys = $envVars.Keys | Sort-Object

$allOk = $true

# Check required secrets
Write-Host "`nRequired secrets:" -ForegroundColor White
foreach ($secret in $requiredSecrets) {
    $isPlaceholder = $false
    if ($envVars.ContainsKey($secret)) {
        $value = $envVars[$secret]
        if ([string]::IsNullOrWhiteSpace($value) -or $value -eq "replace_me") {
            $isPlaceholder = $true
        }
        if ($isPlaceholder) {
            Write-Host "  $("$secret".PadRight(25)) MISSING (empty or placeholder)" -ForegroundColor Red
            $allOk = $false
        } else {
            Write-Host "  $("$secret".PadRight(25)) OK" -ForegroundColor Green
        }
    } else {
        Write-Host "  $("$secret".PadRight(25)) MISSING (not in .env)" -ForegroundColor Yellow
        $allOk = $false
    }
}

# Check for any other env vars that look like secrets
$knownNonSecret = @("LOG_LEVEL", "MCP_GATEWAY_PORT", "STEALTHO_WORKSPACE_PATH")
$possibleSecrets = $allKeys | Where-Object {
    $_ -notin $requiredSecrets -and
    $_ -notin $knownNonSecret -and
    ($_ -match "TOKEN|KEY|SECRET|PASSWORD|PASS|CREDENTIAL|AUTH|API_")
}

if ($possibleSecrets.Count -gt 0) {
    Write-Host "`nAdditional secrets found:" -ForegroundColor White
    foreach ($secret in $possibleSecrets) {
        $value = $envVars[$secret]
        if ([string]::IsNullOrWhiteSpace($value) -or $value -eq "replace_me") {
            Write-Host "  $("$secret".PadRight(25)) MISSING (empty or placeholder)" -ForegroundColor Yellow
        } else {
            Write-Host "  $("$secret".PadRight(25)) OK" -ForegroundColor Green
        }
    }
}

Write-Host ""
if ($allOk) {
    Write-Host "All required secrets are set." -ForegroundColor Green
} else {
    Write-Host "Some secrets are missing. Edit .env with real values before starting the gateway." -ForegroundColor Yellow
}
