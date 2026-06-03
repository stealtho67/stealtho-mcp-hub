FROM python:3.11-slim

LABEL org.opencontainers.image.title="github-tools"
LABEL org.opencontainers.image.description="StealthO MCP Server: github-tools"
LABEL org.opencontainers.image.vendor="StealthO"
LABEL io.docker.mcp.server.name="github-tools"
LABEL io.docker.mcp.server.description="MCP server for github-tools operations"

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

USER nobody

CMD ["python", "src/server.py"]
