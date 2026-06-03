# docker-control — MCP Server

Inspect and manage MCP infrastructure through Docker.

> **⚠️ SECURITY WARNING — HIGH RISK**
> This server requires access to the Docker socket (`/var/run/docker.sock`).
> Mounting the Docker socket gives the container **root-equivalent access** to the host's Docker daemon.
> Only deploy in trusted environments. Do **not** expose this server to untrusted users or networks.
> Dangerous operations (delete, prune, volume rm) are intentionally omitted but would require explicit user approval if added later.

## Required Mount

When running this server in a container, the Docker socket must be mounted:

```yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock
```

## Tools

| Tool | Description | Inputs |
|------|-------------|--------|
| `list_containers` | List Docker containers | `all` (bool, default false) |
| `list_images` | List Docker images | none |
| `build_server_image` | Build an MCP server image | `server_name`, `path`, `tag` (default latest) |
| `restart_server` | Restart a container | `container_name` |
| `view_logs` | View container logs | `container_name`, `tail` (default 100), `follow` (default false) |
| `inspect_container` | Inspect container details | `container_name` |
| `run_health_check` | Health check a container | `container_name` |

## Build & Test

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Build Docker image
docker build -t docker-control .

# Run with Docker socket
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock docker-control
```
