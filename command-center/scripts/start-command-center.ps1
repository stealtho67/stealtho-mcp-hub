param(
  [switch]$FrontendOnly,
  [switch]$BackendOnly,
  [switch]$NoOpen
)

$RootDir = Resolve-Path "$PSScriptRoot\..\..\.."
$BackendDir = "$PSScriptRoot\..\backend"
$FrontendDir = "$PSScriptRoot\..\frontend"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  StealthO Agent Command Center" -ForegroundColor Cyan
Write-Host "  Starting services..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
$pythonCmd = "python"
try {
  & $pythonCmd --version | Out-Null
} catch {
  $pythonCmd = "python3"
  try {
    & $pythonCmd --version | Out-Null
  } catch {
    Write-Host "ERROR: Python not found. Install Python 3.10+" -ForegroundColor Red
    exit 1
  }
}

# Check Node
try {
  $nodeVer = node --version
} catch {
  Write-Host "ERROR: Node.js not found. Install Node 18+" -ForegroundColor Red
  exit 1
}

Write-Host "Python: $(& $pythonCmd --version)" -ForegroundColor Gray
Write-Host "Node:   $nodeVer" -ForegroundColor Gray
Write-Host ""

# Install backend deps
Write-Host "[Backend] Installing dependencies..." -ForegroundColor Yellow
Push-Location $BackendDir
& $pythonCmd -m pip install -r requirements.txt -q 2>&1 | Out-Null
Pop-Location

# Install frontend deps if needed
if (-not (Test-Path "$FrontendDir\node_modules\.package-lock.json")) {
  Write-Host "[Frontend] Installing dependencies..." -ForegroundColor Yellow
  Push-Location $FrontendDir
  npm install --silent 2>&1 | Out-Null
  Pop-Location
}

$jobs = @()

if (-not $FrontendOnly) {
  Write-Host "[Backend] Starting API server on http://localhost:8001..." -ForegroundColor Green
  $backendProc = Start-Process -NoNewWindow -PassThru -FilePath $pythonCmd -ArgumentList "-m uvicorn src.main:app --host 0.0.0.0 --port 8001 --reload" -WorkingDirectory $BackendDir
}

if (-not $BackendOnly) {
  Write-Host "[Frontend] Starting dev server on http://localhost:5173..." -ForegroundColor Green
  $frontendProc = Start-Process -NoNewWindow -PassThru -FilePath "npm" -ArgumentList "run dev" -WorkingDirectory $FrontendDir
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
if (-not $BackendOnly) {
  Write-Host "  Dashboard: http://localhost:5173" -ForegroundColor Cyan
}
if (-not $FrontendOnly) {
  Write-Host "  API:       http://localhost:8001" -ForegroundColor Cyan
  Write-Host "  API Docs:  http://localhost:8001/docs" -ForegroundColor Cyan
}
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

if (-not $NoOpen -and -not $BackendOnly) {
  Start-Sleep -Seconds 3
  try { Start-Process "http://localhost:5173" } catch {}
}

Write-Host "Services running. Use Ctrl+C or close window to stop." -ForegroundColor Yellow
Write-Host ""

try {
  while ($true) {
    Start-Sleep -Seconds 2
    if ($backendProc -and $backendProc.HasExited) {
      Write-Host "[WARN] Backend process exited (PID $($backendProc.Id))" -ForegroundColor Red
    }
    if ($frontendProc -and $frontendProc.HasExited) {
      Write-Host "[WARN] Frontend process exited (PID $($frontendProc.Id))" -ForegroundColor Red
    }
  }
} finally {
  Write-Host "`nStopping services..." -ForegroundColor Yellow
  if ($backendProc -and -not $backendProc.HasExited) { $backendProc | Stop-Process -Force }
  if ($frontendProc -and -not $frontendProc.HasExited) { $frontendProc | Stop-Process -Force }
  Write-Host "Done." -ForegroundColor Green
}
