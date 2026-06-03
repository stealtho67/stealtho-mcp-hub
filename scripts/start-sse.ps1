#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Start the MCP Gateway in SSE (HTTP) mode on localhost.
.DESCRIPTION
    Starts the Docker MCP Gateway with SSE transport on localhost:$Port.
    This allows multiple agents to share a single gateway instance.
    Default port: 8811.
.PARAMETER Port
    Port to listen on (default: 8811).
.EXAMPLE
    .\scripts\start-sse.ps1
    .\scripts\start-sse.ps1 -Port 8811
#>

param(
    [int]$Port = 8811
)

$ErrorActionPreference = "Stop"
$hubRoot = Resolve-Path "$PSScriptRoot\.."

Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  MCP Gateway — SSE Mode" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════" -ForegroundColor Cyan

Write-Host "`n⚠  SECURITY WARNING" -ForegroundColor Red
Write-Host "  ─────────────────────────────────────" -ForegroundColor Red
Write-Host "  SSE mode exposes the MCP gateway on" -ForegroundColor Yellow
Write-Host "  localhost:$Port as an HTTP server." -ForegroundColor Yellow
Write-Host "  This means:"
Write-Host "  • Any process on this machine can connect"
Write-Host "  • Other machines on your network CAN connect"
Write-Host "  • There is NO built-in authentication"
Write-Host "  • Tools are available to anyone who can reach this port" -ForegroundColor Yellow
Write-Host "`n  Only use on trusted, local networks." -ForegroundColor Yellow
Write-Host "  Do NOT expose to the public internet." -ForegroundColor Yellow
Write-Host "  Do NOT expose via port forwarding or ngrok." -ForegroundColor Red
Write-Host "  ─────────────────────────────────────" -ForegroundColor Red

Write-Host "`nStarting gateway in SSE mode on localhost:$Port ...`n" -ForegroundColor Green

docker mcp gateway run `
    --transport sse `
    --catalog ".\catalogs\stealtho-custom.yaml" `
    --registry ".\registry\registry.yaml" `
    --port $Port
