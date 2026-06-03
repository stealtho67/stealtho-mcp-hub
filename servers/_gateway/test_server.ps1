Write-Host "=== Listing /app ==="
docker run --rm stealtho/filesystem-safe-mcp:latest sh -c 'ls -la /app/'
Write-Host "=== Listing /app/src ==="
docker run --rm stealtho/filesystem-safe-mcp:latest sh -c 'ls -la /app/src/'
Write-Host "=== Python version ==="
docker run --rm stealtho/filesystem-safe-mcp:latest sh -c "python --version"
Write-Host "=== Test direct run (2 second timeout) ==="
$proc = Start-Process -NoNewWindow -FilePath "docker" -ArgumentList "run --rm -i stealtho/filesystem-safe-mcp:latest" -RedirectStandardOutput "$env:TEMP\mcp_stdout.txt" -RedirectStandardError "$env:TEMP\mcp_stderr.txt" -PassThru
Start-Sleep 2
if (!$proc.HasExited) { $proc.Kill(); Write-Host "Killed after 2s" } else { Write-Host "Exited on its own" }
Write-Host "=== STDOUT (first 20 lines) ==="
if (Test-Path "$env:TEMP\mcp_stdout.txt") { Get-Content "$env:TEMP\mcp_stdout.txt" -TotalCount 20 } else { "No stdout file" }
Write-Host "=== STDERR (first 50 lines) ==="
if (Test-Path "$env:TEMP\mcp_stderr.txt") { Get-Content "$env:TEMP\mcp_stderr.txt" -TotalCount 50 } else { "No stderr file" }
