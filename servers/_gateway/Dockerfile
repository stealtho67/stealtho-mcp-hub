FROM python:3.11-slim

RUN pip install --no-cache-dir mcp pyyaml

LABEL org.opencontainers.image.title="stealtho-gateway"
LABEL org.opencontainers.image.description="StealthO MCP Hub Gateway - aggregates all 8 MCP servers"
LABEL org.opencontainers.image.vendor="StealthO"

WORKDIR /stealtho-hub

COPY catalogs/ ./catalogs/
COPY registry/ ./registry/
COPY servers/_gateway/src/ ./src/

ENV STEALTHO_HUB_ROOT=/stealtho-hub

# Requires Docker socket mount: docker run -v /var/run/docker.sock:/var/run/docker.sock -i stealtho/gateway-mcp:latest
CMD ["python", "src/server.py"]
