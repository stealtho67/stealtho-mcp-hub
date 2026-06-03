#!/bin/bash
# health_check.sh
# Verifies that the MCP server starts and responds to a tools/list request.
# Usage: bash servers/_template/health_check.sh [image_name]
# Default image: stealtho/your-server-mcp:latest

set -euo pipefail

IMAGE="${1:-stealtho/your-server-mcp:latest}"
SERVER_NAME="${2:-health-check-server}"

echo "============================================"
echo " StealthO MCP Server Health Check"
echo "============================================"
echo "Image:      $IMAGE"
echo "Server:     $SERVER_NAME"
echo ""

# 1. Check if Docker is available
if ! command -v docker &> /dev/null; then
    echo "FAIL: Docker is not installed or not in PATH."
    exit 1
fi

# 2. Check if the image exists locally
if ! docker image inspect "$IMAGE" &> /dev/null; then
    echo "WARN: Image '$IMAGE' not found locally."
    echo "      Build it first with: docker build -t $IMAGE -f Dockerfile ."
    echo "      Attempting to pull..."
    docker pull "$IMAGE" 2>/dev/null || {
        echo "FAIL: Could not pull or find image '$IMAGE'."
        exit 1
    }
fi

# 3. Send a tools/list JSON-RPC request and verify response
echo "Sending tools/list request to container..."
RESULT=$(echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | \
    docker run --rm -i "$IMAGE" 2>/dev/null)

if [ -z "$RESULT" ]; then
    echo "FAIL: No response from server. Check logs with: docker logs <container-id>"
    exit 1
fi

# 4. Validate that the response contains expected fields
if echo "$RESULT" | python -c "
import sys, json
try:
    data = json.loads(sys.stdin.read())
    assert 'result' in data or 'error' in data, 'No result or error field'
    if 'result' in data:
        tools = data['result'].get('tools', [])
        print(f'OK: Server responded with {len(tools)} tool(s)')
        for t in tools:
            print(f'  - {t[\"name\"]}: {t.get(\"description\", \"\")}')
    elif 'error' in data:
        print(f'Server returned error: {data[\"error\"]}')
        sys.exit(1)
except Exception as e:
    print(f'FAIL: Could not parse response: {e}')
    sys.exit(1)
" 2>&1; then
    echo ""
    echo "============================================"
    echo " HEALTH CHECK PASSED"
    echo "============================================"
    exit 0
else
    echo ""
    echo "============================================"
    echo " HEALTH CHECK FAILED"
    echo "============================================"
    echo "Raw response:"
    echo "$RESULT" | python -m json.tool 2>/dev/null || echo "$RESULT"
    exit 1
fi
