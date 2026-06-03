FROM python:3.11-slim AS builder

RUN pip install --no-cache-dir uv

WORKDIR /build
COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

FROM python:3.11-slim

LABEL org.opencontainers.image.title="stealtho-project-tools"
LABEL org.opencontainers.image.description="StealthO MCP Server: stealtho-project-tools"
LABEL org.opencontainers.image.vendor="StealthO"
LABEL io.docker.mcp.server.name="stealtho-project-tools"
LABEL io.docker.mcp.server.description="MCP server for stealtho-project-tools operations"

RUN addgroup --system --gid 1001 app && \
    adduser --system --uid 1001 --ingroup app --no-create-home app

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY src/ ./src/

USER nobody

CMD ["python", "src/server.py"]
