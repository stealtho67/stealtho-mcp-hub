FROM python:3.11-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/

FROM python:3.11-slim

LABEL org.opencontainers.image.title="agent-workspace"
LABEL org.opencontainers.image.description="StealthO MCP Server: agent-workspace"
LABEL org.opencontainers.image.vendor="StealthO"
LABEL io.docker.mcp.server.name="agent-workspace"
LABEL io.docker.mcp.server.description="MCP server for agent-workspace operations"

RUN addgroup --system --gid 1001 app && \
    adduser --system --uid 1001 --ingroup app app

WORKDIR /app
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /app/src ./src

USER app

CMD ["python", "src/server.py"]
