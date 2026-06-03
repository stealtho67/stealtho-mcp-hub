import datetime
import json
from pathlib import Path
from typing import List, Optional

import yaml
from sqlalchemy.orm import Session

from src.db.models import McpServer, McpTool

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
CATALOGS_DIR = WORKSPACE_ROOT / "catalogs"
REGISTRY_DIR = WORKSPACE_ROOT / "registry"


def _load_catslog_servers() -> dict:
    servers = {}
    yaml_path = CATALOGS_DIR / "stealtho-custom.yaml"
    if not yaml_path.exists():
        return servers
    try:
        with open(yaml_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if not data or not isinstance(data, dict):
            return servers
        mcp_config = data.get("mcpServers") or data.get("mcp_servers") or data
        for key, value in mcp_config.items():
            if isinstance(value, dict):
                servers[key] = {
                    "name": key,
                    "description": value.get("description", ""),
                    "image": value.get("image") or value.get("docker", ""),
                    "command": value.get("command", ""),
                    "args": value.get("args", []),
                    "env": value.get("env", {}),
                }
    except Exception:
        pass
    return servers


def _load_registry_servers() -> dict:
    servers = {}
    yaml_path = REGISTRY_DIR / "registry.yaml"
    if not yaml_path.exists():
        return servers
    try:
        with open(yaml_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        if not data:
            return servers
        servers_list = data if isinstance(data, list) else data.get("servers", [])
        for item in servers_list:
            if isinstance(item, dict):
                sid = item.get("id") or item.get("name", "")
                servers[sid] = {
                    "id": sid,
                    "name": item.get("name", sid),
                    "description": item.get("description", ""),
                    "enabled": item.get("enabled", True),
                }
    except Exception:
        pass
    return servers


def _get_docker_container_status(server_name: str) -> dict:
    import subprocess
    try:
        result = subprocess.run(
            ["docker", "ps", "--filter", f"name={server_name}", "--format", "{{.ID}}\t{{.Status}}"],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0 and result.stdout.strip():
            lines = result.stdout.strip().split("\n")
            for line in lines:
                parts = line.split("\t", 1)
                if len(parts) == 2:
                    container_id, status_text = parts
                    is_healthy = "healthy" in status_text.lower() or "up" in status_text.lower()
                    return {
                        "container_id": container_id,
                        "status": "running" if "up" in status_text.lower() else "stopped",
                        "health": "healthy" if is_healthy else "degraded",
                    }
        return {"container_id": None, "status": "stopped", "health": "unknown"}
    except Exception:
        return {"container_id": None, "status": "unknown", "health": "unknown"}


def sync_servers(db: Session):
    catslog_servers = _load_catslog_servers()
    registry_servers = _load_registry_servers()

    all_server_names = set(list(catslog_servers.keys()) + list(registry_servers.keys()))

    for name in all_server_names:
        cs = catslog_servers.get(name, {})
        rs = registry_servers.get(name, {})
        docker_status = _get_docker_container_status(name)

        existing = db.query(McpServer).filter(McpServer.id == name).first()
        if existing:
            existing.description = cs.get("description") or rs.get("description") or existing.description
            existing.image = cs.get("image") or existing.image
            existing.status = docker_status.get("status", existing.status)
            existing.health = docker_status.get("health", existing.health)
            existing.enabled = rs.get("enabled", existing.enabled) if "enabled" in rs else existing.enabled
            existing.last_checked = datetime.datetime.utcnow()
        else:
            server = McpServer(
                id=name,
                name=cs.get("name", name),
                description=cs.get("description") or rs.get("description", ""),
                image=cs.get("image", ""),
                container_id=docker_status.get("container_id"),
                status=docker_status.get("status", "unknown"),
                health=docker_status.get("health", "unknown"),
                enabled=rs.get("enabled", True),
                last_checked=datetime.datetime.utcnow(),
            )
            db.add(server)
    db.commit()


def _parse_tools_from_catslog(server_name: str) -> List[dict]:
    tools = []
    yaml_path = CATALOGS_DIR / "stealtho-custom.yaml"
    if not yaml_path.exists():
        return tools
    try:
        with open(yaml_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        mcp_config = data.get("mcpServers") or data.get("mcp_servers") or {}
        server_config = mcp_config.get(server_name, {})
        raw_tools = server_config.get("tools", [])
        for t in raw_tools:
            if isinstance(t, dict):
                tools.append({
                    "name": t.get("name", ""),
                    "description": t.get("description", ""),
                    "risk_level": t.get("risk_level", "low"),
                    "requires_approval": t.get("requires_approval", False),
                })
            elif isinstance(t, str):
                tools.append({"name": t, "description": "", "risk_level": "low", "requires_approval": False})
    except Exception:
        pass
    return tools


def get_servers(db: Session) -> List[dict]:
    servers = db.query(McpServer).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "description": s.description,
            "image": s.image,
            "container_id": s.container_id,
            "status": s.status,
            "health": s.health,
            "enabled": s.enabled,
            "last_checked": s.last_checked.isoformat() if s.last_checked else None,
            "tool_count": len(s.tools) if s.tools else 0,
        }
        for s in servers
    ]


def get_server_tools(db: Session, server_id: str) -> List[dict]:
    server = db.query(McpServer).filter(McpServer.id == server_id).first()
    if not server:
        return []
    if not server.tools:
        parsed_tools = _parse_tools_from_catslog(server_id)
        for pt in parsed_tools:
            tool = McpTool(
                server_id=server_id,
                name=pt["name"],
                description=pt["description"],
                risk_level=pt["risk_level"],
                requires_approval=pt["requires_approval"],
            )
            db.add(tool)
        db.commit()
        server = db.query(McpServer).filter(McpServer.id == server_id).first()
    return [
        {
            "id": t.id,
            "name": t.name,
            "description": t.description,
            "risk_level": t.risk_level,
            "requires_approval": t.requires_approval,
        }
        for t in server.tools
    ]


def restart_server(server_id: str) -> dict:
    import subprocess
    try:
        result = subprocess.run(
            ["docker", "restart", server_id],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode == 0:
            return {"success": True, "message": f"Server {server_id} restarted"}
        return {"success": False, "message": result.stderr.strip()}
    except Exception as e:
        return {"success": False, "message": str(e)}
