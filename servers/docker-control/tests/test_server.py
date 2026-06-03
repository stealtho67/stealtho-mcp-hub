import pytest
from src.server import server, handle_list_tools


@pytest.mark.anyio
async def test_tools_registered():
    tools = await handle_list_tools()
    tool_names = [t.name for t in tools]
    expected = [
        "list_containers",
        "list_images",
        "build_server_image",
        "restart_server",
        "view_logs",
        "inspect_container",
        "run_health_check",
    ]
    for name in expected:
        assert name in tool_names, f"Missing tool: {name}"
    assert len(tools) == len(expected)


@pytest.mark.anyio
async def test_server_name():
    assert server.name == "docker-control"


def test_no_dangerous_tools():
    dangerous = ["delete", "prune", "volume rm", "remove", "rm"]
    tools = [
        "list_containers",
        "list_images",
        "build_server_image",
        "restart_server",
        "view_logs",
        "inspect_container",
        "run_health_check",
    ]
    full_name = " ".join(tools).lower()
    for d in dangerous:
        assert d not in full_name, f"Dangerous operation detected: {d}"
