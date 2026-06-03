$servers = @("agent-workspace","docker-control","filesystem-safe","game-clipper-tools","github-tools","stealtho-project-tools","web-research","youtube-transcript")
$results = @()
foreach ($s in $servers) {
    Write-Host "Testing ${s}..." -ForegroundColor Cyan
    $proc = Start-Process -NoNewWindow -FilePath "docker" -ArgumentList "run --rm -i stealtho/${s}-mcp:latest" -RedirectStandardOutput "$env:TEMP\mcp_out.txt" -RedirectStandardError "$env:TEMP\mcp_err.txt" -PassThru
    Start-Sleep 2
    if (!$proc.HasExited) {
        $proc.Kill()
        $results += "${s}: RUNNING (killed)"
        $stdout = Get-Content "$env:TEMP\mcp_out.txt" -TotalCount 5 -ErrorAction SilentlyContinue
        if ($stdout) { Write-Host "  stdout: $($stdout[0])" -ForegroundColor Gray }
    } else {
        $exitCode = $proc.ExitCode
        $stderr = Get-Content "$env:TEMP\mcp_err.txt" -TotalCount 3 -ErrorAction SilentlyContinue
        $results += "${s}: EXIT CODE ${exitCode}"
        if ($stderr) { Write-Host "  stderr: $stderr" -ForegroundColor Red }
    }
    Remove-Item "$env:TEMP\mcp_out.txt","$env:TEMP\mcp_err.txt" -ErrorAction SilentlyContinue
}
Write-Host "`n=== RESULTS ===" -ForegroundColor Green
$results | ForEach-Object { Write-Host "  $_" }
