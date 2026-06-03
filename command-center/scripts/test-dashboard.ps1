# Test StealthO Command Center Backend (Non-Interactive Safe)
# Uses -UseBasicParsing to avoid PowerShell 5.1 security prompt issues
param(
    [string]$BackendUrl = "http://localhost:8001",
    [int]$MaxWaitSeconds = 30
)

$ErrorActionPreference = "Stop"

function Test-Endpoint($url) {
    try {
        $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 10 -ErrorAction Stop
        return @{ Success = $true; StatusCode = $response.StatusCode; Content = $response.Content }
    } catch {
        return @{ Success = $false; Error = $_.Exception.Message }
    }
}

Write-Host "Testing StealthO Command Center at $BackendUrl" -ForegroundColor Cyan
Write-Host "Waiting up to $MaxWaitSeconds seconds for backend..." -ForegroundColor Gray

$start = Get-Date
$healthy = $false
$rootResponse = $null

while (((Get-Date) - $start).TotalSeconds -lt $MaxWaitSeconds) {
    $rootResponse = Test-Endpoint $BackendUrl
    if ($rootResponse.Success -and $rootResponse.StatusCode -eq 200) {
        $healthy = $true
        break
    }
    Start-Sleep -Milliseconds 500
}

if (-not $healthy) {
    Write-Host "FAILED: Backend did not respond at $BackendUrl within ${MaxWaitSeconds}s" -ForegroundColor Red
    if ($rootResponse) {
        Write-Host "  Last error: $($rootResponse.Error)" -ForegroundColor Red
    }
    exit 1
}

Write-Host "Root endpoint OK (Status: $($rootResponse.StatusCode))" -ForegroundColor Green

# Extract title if HTML
if ($rootResponse.Content -match '<title>(.*?)</title>') {
    $title = $matches[1].Trim()
    Write-Host "Title: $title" -ForegroundColor Green
}

# Test API health
$health = Test-Endpoint "$BackendUrl/api/health"
if ($health.Success) {
    $data = $health.Content | ConvertFrom-Json
    Write-Host "API Health: $($data.status)" -ForegroundColor Green
    Write-Host "  Checks: $($data.checks | ConvertTo-Json -Compress)" -ForegroundColor Gray
} else {
    Write-Host "API Health check failed: $($health.Error)" -ForegroundColor Yellow
}

# Test dashboard API
$dash = Test-Endpoint "$BackendUrl/api/dashboard"
if ($dash.Success) {
    $data = $dash.Content | ConvertFrom-Json
    Write-Host "Dashboard API: OK" -ForegroundColor Green
    Write-Host "  Agents: $($data.agents.total) total, $($data.agents.active) active" -ForegroundColor Gray
    Write-Host "  Servers: $($data.servers.total) total, $($data.servers.enabled) enabled" -ForegroundColor Gray
    Write-Host "  Tasks: $($data.tasks.active) active, $($data.tasks.total) total" -ForegroundColor Gray
    Write-Host "  System Health: $($data.system_health)" -ForegroundColor Gray
} else {
    Write-Host "Dashboard API failed: $($dash.Error)" -ForegroundColor Yellow
}

Write-Host "`nAll critical checks passed. Command Center is accessible." -ForegroundColor Green
