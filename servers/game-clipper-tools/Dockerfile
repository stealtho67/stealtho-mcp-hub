FROM python:3.11-slim

LABEL org.opencontainers.image.title="game-clipper-tools"
LABEL org.opencontainers.image.description="StealthO MCP Server: game-clipper-tools"
LABEL org.opencontainers.image.vendor="StealthO"
LABEL io.docker.mcp.server.name="game-clipper-tools"
LABEL io.docker.mcp.server.description="MCP server for game-clipper-tools operations"

RUN pip install --no-cache-dir mcp>=1.0.0 pydantic>=2.0.0

WORKDIR /app

COPY src/ ./src/

USER nobody

CMD ["python", "src/server.py"]
