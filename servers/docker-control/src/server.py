import json
import subprocess
from datetime import datetime, timezone
from typing import Any

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("docker-control")


def _run_docker(args: list[str]) -> str:
    result = subprocess.run(
        ["docker", *args],
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"docker {' '.join(args)} failed: {result.stderr.strip()}"
        )
    return result.stdout.strip()


def _parse_ports(port_str: str) -> list[str]:
    if not port_str or port_str == "":
        return []
    return [p.strip() for p in port_str.split(",")]


@mcp.tool()
def list_containers(all: bool = False) -> str:
    """List Docker containers. Optionally include stopped ones."""
    cmd = ["ps", "--format", "{{json .}}"]
    if all:
        cmd.append("--all")
    raw = _run_docker(cmd)
    containers = []
    if raw:
        for line in raw.split("\n"):
            if not line.strip():
                continue
            item = json.loads(line)
            containers.append({
                "id": item.get("ID", ""),
                "name": item.get("Names", "").lstrip("/"),
                "image": item.get("Image", ""),
                "status": item.get("Status", ""),
                "ports": _parse_ports(item.get("Ports", "")),
                "created": item.get("CreatedAt", ""),
            })
    return json.dumps(containers, indent=2)


@mcp.tool()
def list_images() -> str:
    """List Docker images available locally."""
    raw = _run_docker(["images", "--format", "{{json .}}"])
    images = []
    if raw:
        for line in raw.split("\n"):
            if not line.strip():
                continue
            item = json.loads(line)
            images.append({
                "id": item.get("ID", ""),
                "repository": item.get("Repository", ""),
                "tag": item.get("Tag", ""),
                "size": item.get("Size", ""),
                "created": item.get("CreatedAt", ""),
            })
    return json.dumps(images, indent=2)


@mcp.tool()
def build_server_image(server_name: str, path: str, tag: str = "latest") -> str:
    """Build a Docker image for an MCP server from its directory."""
    image_tag = f"{server_name}:{tag}"
    output = _run_docker(["build", "-t", image_tag, path])
    return f"Built image {image_tag}\n{output}"


@mcp.tool()
def restart_server(container_name: str) -> str:
    """Restart a container by name."""
    output = _run_docker(["restart", container_name])
    return f"Restarted container: {output}"


@mcp.tool()
def view_logs(container_name: str, tail: int = 100, follow: bool = False) -> str:
    """View logs from a container."""
    cmd = ["logs", "--tail", str(tail)]
    if follow:
        cmd.append("--follow")
    cmd.append(container_name)
    return _run_docker(cmd)


@mcp.tool()
def inspect_container(container_name: str) -> str:
    """Inspect detailed container metadata."""
    raw = _run_docker(["inspect", container_name])
    data = json.loads(raw)
    return json.dumps(data, indent=2)


@mcp.tool()
def run_health_check(container_name: str) -> str:
    """Run a health check against a container: check running status, uptime, and port mapping."""
    result = {}
    raw = _run_docker(["inspect", container_name])
    details = json.loads(raw)[0]
    state = details.get("State", {})
    result["running"] = state.get("Running", False)
    result["status"] = state.get("Status", "unknown")
    result["started_at"] = state.get("StartedAt", "")
    if result["running"] and result["started_at"]:
        started = datetime.fromisoformat(result["started_at"].replace("Z", "+00:00"))
        uptime = datetime.now(timezone.utc) - started
        result["uptime_seconds"] = int(uptime.total_seconds())
    else:
        result["uptime_seconds"] = 0
    host_config = details.get("HostConfig", {})
    port_bindings = host_config.get("PortBindings", {})
    mapped = {}
    for container_port, bindings in port_bindings.items():
        if bindings:
            mapped[container_port] = [
                f"{b.get('HostIp', '0.0.0.0')}:{b.get('HostPort', '')}"
                for b in bindings
            ]
    result["port_mapping"] = mapped
    return json.dumps(result, indent=2)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
