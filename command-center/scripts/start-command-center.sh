#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")/../../.." && pwd)"
BACKEND_DIR="$(cd "$(dirname "$0")/../backend" && pwd)"
FRONTEND_DIR="$(cd "$(dirname "$0")/../frontend" && pwd)"

echo "========================================"
echo "  StealthO Agent Command Center"
echo "  Starting services..."
echo "========================================"
echo ""

# Check Python
PYTHON_CMD=""
if command -v python3 &> /dev/null; then
  PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
  PYTHON_CMD="python"
else
  echo "ERROR: Python not found"
  exit 1
fi

# Check Node
if ! command -v node &> /dev/null; then
  echo "ERROR: Node.js not found"
  exit 1
fi

echo "Python: $($PYTHON_CMD --version)"
echo "Node:   $(node --version)"
echo ""

# Install deps
echo "[Backend] Installing dependencies..."
cd "$BACKEND_DIR"
$PYTHON_CMD -m pip install -r requirements.txt -q 2>/dev/null || true

if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
  echo "[Frontend] Installing dependencies..."
  cd "$FRONTEND_DIR"
  npm install --silent 2>/dev/null || npm install
fi

cleanup() {
  echo ""
  echo "Stopping services..."
  kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
  wait $BACKEND_PID $FRONTEND_PID 2>/dev/null || true
  echo "Done."
}
trap cleanup EXIT

# Start backend
echo "[Backend] Starting API server on http://localhost:8000..."
cd "$BACKEND_DIR"
$PYTHON_CMD -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Start frontend
echo "[Frontend] Starting dev server on http://localhost:5173..."
cd "$FRONTEND_DIR"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo "  Dashboard: http://localhost:5173"
echo "  API:       http://localhost:8000"
echo "  API Docs:  http://localhost:8000/docs"
echo "========================================"
echo ""

wait
