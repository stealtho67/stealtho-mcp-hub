"""StealthO Health MCP Server — system health checks for all StealthO services.

Provides tools:
  - health_check: verify all services are running
  - workspace_status: check shared state files
  - service_status: check a specific service by port

Run: python server.py (stdio transport for MCP clients)
"""

import json
import sys
import subprocess
from pathlib import Path
from datetime import datetime

WORKSPACE = Path(__file__).resolve().parent.parent.parent.parent / "StealthO System Engineer"

SERVICES = {
    "nextcut-os": {"port": 3000, "url": "http://localhost:3000"},
    "content-machine": {"port": 3001, "url": "http://localhost:3001"},
    "outbound-sales": {"port": 3002, "url": "http://localhost:3002"},
    "localbiz-os": {"port": 3003, "url": "http://localhost:3003"},
    "bridge-api": {"port": 8002, "url": "http://localhost:8002/api/health"},
    "command-center-api": {"port": 8001, "url": "http://localhost:8001/api/health"},
    "command-center-ui": {"port": 5173, "url": "http://localhost:5173"},
}

STATE_FILES = [
    "CURRENT-STATE.md",
    "MCP_SKILL_REGISTRY.md",
    "LOG.md",
    "AGENT-COORDINATION.md",
    "STEALTHO-MISSION.md",
]


def check_port(port: int) -> bool:
    """Check if a port is listening on localhost."""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        result = s.connect_ex(("127.0.0.1", port))
        s.close()
        return result == 0
    except Exception:
        return False


def handle_request(request: dict) -> dict:
    """Handle a single MCP request."""
    method = request.get("method", "")
    req_id = request.get("id", 0)

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": "health_check",
                        "description": "Check health of all StealthO services (NextCut, Content Machine, Outbound Sales, LocalBiz OS, Bridge API, Command Center, MCP containers)",
                        "inputSchema": {"type": "object", "properties": {}}
                    },
                    {
                        "name": "workspace_status",
                        "description": "Check status of shared workspace files (CURRENT-STATE, LOG, roadmaps, etc.)",
                        "inputSchema": {"type": "object", "properties": {}}
                    },
                    {
                        "name": "service_status",
                        "description": "Check a specific service by name",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "service": {"type": "string", "description": "Service name (nextcut-os, bridge-api, etc.)"}
                            },
                            "required": ["service"]
                        }
                    },
                    {
                        "name": "get_lead_bet",
                        "description": "Read the current lead bet and next steps from CURRENT-STATE.md",
                        "inputSchema": {"type": "object", "properties": {}}
                    },
                    {
                        "name": "run_skill",
                        "description": "Run a StealthO skill script by name",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "skill": {"type": "string", "description": "Skill name (mcp-health-check, workspace-snapshot, agent-handoff)"},
                                "args": {"type": "string", "description": "Additional arguments"}
                            },
                            "required": ["skill"]
                        }
                    },
                ]
            }
        }

    elif method == "tools/call":
        tool_name = request["params"]["name"]
        arguments = request["params"].get("arguments", {})

        if tool_name == "health_check":
            results = {}
            docker_ps = subprocess.run(["docker", "ps", "--format", "{{.Names}}\t{{.Status}}"],
                                       capture_output=True, text=True)
            containers = {}
            for line in docker_ps.stdout.strip().split("\n"):
                if line:
                    parts = line.split("\t")
                    if len(parts) >= 2:
                        containers[parts[0]] = parts[1]

            for name, info in SERVICES.items():
                port_open = check_port(info["port"])
                results[name] = {
                    "port": info["port"],
                    "listening": port_open,
                    "status": "healthy" if port_open else "down"
                }

            results["mcp_containers"] = {
                "total": len(containers),
                "running": sum(1 for s in containers.values() if "Up" in s),
                "containers": containers
            }

            results["timestamp"] = datetime.now().isoformat()

            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(results, indent=2)}]
                }
            }

        elif tool_name == "workspace_status":
            status = {}
            for fname in STATE_FILES:
                fpath = WORKSPACE / fname
                if fpath.exists():
                    mtime = datetime.fromtimestamp(fpath.stat().st_mtime).isoformat()
                    size = fpath.stat().st_size
                    status[fname] = {"exists": True, "size_bytes": size, "last_modified": mtime}
                else:
                    status[fname] = {"exists": False}

            # Count roadmaps
            roadmap_dir = WORKSPACE / "docs" / "roadmaps"
            if roadmap_dir.exists():
                roadmaps = list(roadmap_dir.glob("*.md"))
                status["roadmaps"] = {"count": len(roadmaps), "files": [r.name for r in roadmaps]}

            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(status, indent=2)}]
                }
            }

        elif tool_name == "service_status":
            service = arguments.get("service", "")
            if service not in SERVICES:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({"error": f"Unknown service: {service}", "available": list(SERVICES.keys())}, indent=2)}]
                    }
                }
            info = SERVICES[service]
            port_open = check_port(info["port"])
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"service": service, "port": info["port"], "listening": port_open, "status": "healthy" if port_open else "down"}, indent=2)}]
                }
            }

        elif tool_name == "get_lead_bet":
            cs_path = WORKSPACE / "CURRENT-STATE.md"
            if not cs_path.exists():
                text = "CURRENT-STATE.md not found"
            else:
                with open(cs_path, "r", encoding="utf-8") as f:
                    content = f.read()
                # Extract lead bet section
                lines = content.split("\n")
                lead_section = []
                in_lead = False
                for line in lines:
                    if "## Lead bet" in line:
                        in_lead = True
                    elif in_lead and line.startswith("## ") and "Lead bet" not in line:
                        break
                    elif in_lead:
                        lead_section.append(line)
                text = "\n".join(lead_section) if lead_section else "Lead bet section not found"

            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": text}]
                }
            }

        elif tool_name == "run_skill":
            skill = arguments.get("skill", "")
            args_str = arguments.get("args", "")
            skill_scripts = {
                "mcp-health-check": WORKSPACE / "scripts" / "skills" / "mcp-health-check.py",
                "workspace-snapshot": WORKSPACE / "scripts" / "skills" / "workspace-snapshot.py",
                "agent-handoff": WORKSPACE / "scripts" / "skills" / "agent-handoff.py",
            }
            script = skill_scripts.get(skill)
            if not script or not script.exists():
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps({"error": f"Unknown skill: {skill}", "available": list(skill_scripts.keys())}, indent=2)}]
                    }
                }
            result = subprocess.run(
                ["python", str(script)] + (args_str.split() if args_str else []),
                capture_output=True, text=True, cwd=str(WORKSPACE),
                env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
            )
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": result.stdout + ("\n" + result.stderr if result.stderr else "")}]
                }
            }

    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def main():
    """Run MCP server in stdio mode."""
    for line in sys.stdin:
        try:
            request = json.loads(line.strip())
            response = handle_request(request)
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
        except json.JSONDecodeError:
            continue
        except Exception as e:
            error_response = {
                "jsonrpc": "2.0",
                "id": request.get("id", 0) if 'request' in dir() else 0,
                "error": {"code": -32603, "message": str(e)}
            }
            sys.stdout.write(json.dumps(error_response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
