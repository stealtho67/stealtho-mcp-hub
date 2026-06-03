FROM python:3.11-slim AS builder

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim

LABEL org.opencontainers.image.title="youtube-transcript"
LABEL org.opencontainers.image.description="StealthO MCP Server: youtube-transcript"
LABEL org.opencontainers.image.vendor="StealthO"
LABEL io.docker.mcp.server.name="youtube-transcript"
LABEL io.docker.mcp.server.description="MCP server for youtube-transcript operations"

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY src/ ./src/

ENV PYTHONUNBUFFERED=1

USER nobody

CMD ["python", "src/server.py"]
