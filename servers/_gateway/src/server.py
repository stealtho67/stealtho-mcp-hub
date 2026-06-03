import asyncio
import json
import logging
import os
from pathlib import Path

import yaml
from mcp import ClientSession, StdioServerParameters, stdio_client
from mcp.server.fastmcp import FastMCP

logger = logging.getLogger("stealtho-gateway")

HUB_ROOT = Path(os.environ.get("STEALTHO_HUB_ROOT", Path(__file__).resolve().parent.parent.parent.parent))
CATALOG_PATH = HUB_ROOT / "catalogs" / "stealtho-custom.yaml"
REGISTRY_PATH = HUB_ROOT / "registry" / "registry.yaml"

mcp = FastMCP("StealthO Gateway")


def load_catalog_and_registry():
    with open(CATALOG_PATH) as f:
        catalog = yaml.safe_load(f)
    with open(REGISTRY_PATH) as f:
        registry = yaml.safe_load(f) or {"servers": {}}
    return catalog, registry


def get_enabled_servers():
    catalog, registry = load_catalog_and_registry()
    enabled = []
    for name, config in registry.get("servers", {}).items():
        if config.get("enabled", False):
            server_def = catalog.get("registry", {}).get(name, {})
            enabled.append({
                "name": name,
                "image": server_def.get("image", f"stealtho/{name}-mcp:latest"),
                "tools": [t["name"] for t in server_def.get("tools", [])],
            })
    return enabled


_server_sessions: dict[str, ClientSession] = {}
_server_tasks: dict[str, asyncio.Task] = {}


async def _server_connection_task(name: str, image: str):
    """Long-running task that keeps the MCP connection alive."""
    params = StdioServerParameters(
        command="docker",
        args=["run", "-i", "--rm", image],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            _server_sessions[name] = session
            logger.info(f"Server '{name}' connected")
            try:
                while True:
                    await asyncio.sleep(3600)
            except asyncio.CancelledError:
                logger.info(f"Server '{name}' disconnecting")
            finally:
                _server_sessions.pop(name, None)


async def start_server(name: str, image: str):
    """Start a server in the background and wait for it to connect."""
    task = asyncio.create_task(_server_connection_task(name, image))
    _server_tasks[name] = task
    for _ in range(100):
        if name in _server_sessions:
            session = _server_sessions[name]
            result = await session.list_tools()
            tools = [{"name": t.name, "description": t.description, "inputSchema": t.inputSchema} for t in result.tools]
            logger.info(f"Server '{name}' connected with {len(tools)} tools")
            return tools
        await asyncio.sleep(0.1)
    raise TimeoutError(f"Server '{name}' failed to connect within 10 seconds")


async def stop_server(name: str):
    if name in _server_tasks:
        _server_tasks[name].cancel()
        del _server_tasks[name]
    _server_sessions.pop(name, None)


@mcp.tool()
async def stealtho_list_servers() -> str:
    """List all enabled MCP servers and their tools."""
    servers = get_enabled_servers()
    lines = [f"# StealthO MCP Servers\n"]
    for s in servers:
        status = "connected" if s["name"] in _server_sessions else "not started"
        tools_str = ", ".join(s["tools"]) if s["tools"] else "none registered"
        lines.append(f"- **{s['name']}**: {status}")
        lines.append(f"  Tools: {tools_str}")
    return "\n".join(lines)


@mcp.tool()
async def stealtho_start_servers() -> str:
    """Start all enabled MCP server containers and connect."""
    servers = get_enabled_servers()
    results = []
    for s in servers:
        if s["name"] in _server_sessions:
            results.append(f"{s['name']}: already connected")
            continue
        try:
            tools = await start_server(s["name"], s["image"])
            results.append(f"{s['name']}: connected ({len(tools)} tools)")
        except Exception as e:
            results.append(f"{s['name']}: FAILED - {e}")
    return "\n".join(results)


@mcp.tool()
async def stealtho_stop_servers() -> str:
    """Stop all MCP server containers and disconnect."""
    names = list(_server_sessions.keys())
    for name in names:
        await stop_server(name)
    return f"Stopped {len(names)} servers"


@mcp.tool()
async def stealtho_call_tool(server_name: str, tool_name: str, arguments: str = "{}") -> str:
    """Call a tool on a specific MCP server.

    Args:
        server_name: Name of the server (e.g. filesystem-safe, agent-workspace)
        tool_name: Name of the tool to call
        arguments: JSON string of arguments for the tool
    """
    session = _server_sessions.get(server_name)
    if not session:
        return f"Error: Server '{server_name}' not connected. Run stealtho_start_servers first."
    try:
        args_dict = json.loads(arguments) if arguments else {}
        result = await session.call_tool(tool_name, args_dict)
        return str(result.content[0].text) if result.content else "Tool returned no content"
    except json.JSONDecodeError:
        return f"Error: Invalid JSON arguments: {arguments}"
    except Exception as e:
        return f"Error calling {server_name}.{tool_name}: {e}"


@mcp.tool()
async def stealtho_list_active_tools() -> str:
    """List all tools available from all connected servers."""
    if not _server_sessions:
        return "No servers connected. Run stealtho_start_servers first."
    lines = ["# Active Tools\n"]
    for name, session in _server_sessions.items():
        try:
            result = await session.list_tools()
            for t in result.tools:
                lines.append(f"- **{name}** / `{t.name}`: {t.description or 'No description'}")
        except Exception as e:
            lines.append(f"- **{name}**: error listing tools - {e}")
    return "\n".join(lines)


async def main():
    logging.basicConfig(level=logging.INFO)
    logger.info("Starting StealthO MCP Gateway...")
    servers = get_enabled_servers()
    logger.info(f"Found {len(servers)} enabled servers in registry")

    logger.info("Connecting servers in background...")
    for s in servers:
        task = asyncio.create_task(_server_connection_task(s["name"], s["image"]))
        _server_tasks[s["name"]] = task

    logger.info("Gateway listener starting immediately...")
    try:
        await mcp.run_stdio_async()
    finally:
        logger.info("Shutting down server connections...")
        for name, task in _server_tasks.items():
            task.cancel()
        if _server_tasks:
            await asyncio.gather(*_server_tasks.values(), return_exceptions=True)
        logger.info("Gateway shut down.")


if __name__ == "__main__":
    asyncio.run(main())
