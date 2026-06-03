$hub = "C:\AI-Agent-Workspace\StealthO-MCP-Hub"
$servers = @("agent-workspace","docker-control","filesystem-safe","game-clipper-tools","github-tools","stealtho-project-tools","web-research","youtube-transcript")
$results = @()
foreach ($s in $servers) {
    Write-Host "Building ${s}..." -ForegroundColor Cyan
    $out = docker build -t "stealtho/${s}-mcp:latest" "${hub}\servers\${s}" 2>&1
    $last = $out | Select-Object -Last 1
    Write-Host "  ${last}"
    if ($LASTEXITCODE -eq 0) { $results += "${s}: OK" } else { $results += "${s}: FAILED" }
}
Write-Host "`n=== BUILD RESULTS ===" -ForegroundColor Green
$results | ForEach-Object { Write-Host "  $_" }
