$hub = "C:\AI-Agent-Workspace\StealthO-MCP-Hub"
Set-Location $hub

docker mcp profile create stealtho-mcp-hub --title "StealthO MCP Hub" `
  --server docker://localhost:5000/stealtho/filesystem-safe-mcp:latest `
  --server docker://localhost:5000/stealtho/agent-workspace-mcp:latest `
  --server docker://localhost:5000/stealtho/youtube-transcript-mcp:latest `
  --server docker://localhost:5000/stealtho/github-tools-mcp:latest `
  --server docker://localhost:5000/stealtho/web-research-mcp:latest `
  --server docker://localhost:5000/stealtho/docker-control-mcp:latest `
  --server docker://localhost:5000/stealtho/game-clipper-tools-mcp:latest `
  --server docker://localhost:5000/stealtho/stealtho-project-tools-mcp:latest

if ($LASTEXITCODE -eq 0) {
  Write-Host "Profile created successfully!" -ForegroundColor Green
  Write-Host "Now run: docker mcp client connect opencode --profile stealtho-mcp-hub" -ForegroundColor Yellow
} else {
  Write-Host "Profile creation failed with exit code: $LASTEXITCODE" -ForegroundColor Red
}
