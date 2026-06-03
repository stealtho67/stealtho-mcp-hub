import json
import pytest
from unittest.mock import AsyncMock, patch

from src.server import app, HelloInput, health_check


@pytest.mark.asyncio
async def test_list_tools():
    tools = await app.list_tools()
    tool_names = [t.name for t in tools]
    assert "hello_world" in tool_names
    for tool in tools:
        assert tool.name
        assert tool.description
        assert tool.inputSchema


@pytest.mark.asyncio
async def test_hello_world_valid():
    result = await app.call_tool("hello_world", {"name": "Alice"})
    assert len(result) == 1
    assert result[0].type == "text"
    assert "Alice" in result[0].text
    assert "Welcome to StealthO MCP" in result[0].text


@pytest.mark.asyncio
async def test_hello_world_custom_greeting():
    result = await app.call_tool("hello_world", {"name": "Bob", "greeting": "Hi"})
    assert "Hi, Bob!" in result[0].text


@pytest.mark.asyncio
async def test_hello_world_missing_name():
    result = await app.call_tool("hello_world", {})
    assert "error" in result[0].text.lower() or "field required" in result[0].text


@pytest.mark.asyncio
async def test_hello_world_none_args():
    result = await app.call_tool("hello_world", None)
    assert "error" in result[0].text.lower() or "field required" in result[0].text


@pytest.mark.asyncio
async def test_unknown_tool():
    result = await app.call_tool("nonexistent_tool", {})
    assert "error" in result[0].text.lower()
    assert "unknown tool" in result[0].text.lower()


@pytest.mark.asyncio
async def test_hello_input_model():
    inp = HelloInput(name="Test", greeting="Howdy")
    assert inp.name == "Test"
    assert inp.greeting == "Howdy"


@pytest.mark.asyncio
async def test_hello_input_defaults():
    inp = HelloInput(name="Test")
    assert inp.greeting == "Hello"


@pytest.mark.asyncio
async def test_health_check():
    result = await health_check()
    assert result["status"] == "ok"
    assert "stealtho-template-server" in result["server"]
    assert result["tools_available"] >= 1


@pytest.mark.asyncio
async def test_list_tools_schema_format():
    tools = await app.list_tools()
    for tool in tools:
        schema = tool.inputSchema
        assert "type" in schema
        assert schema["type"] == "object"
        if tool.name == "hello_world":
            assert "name" in schema.get("properties", {})
            assert "required" in schema
            assert "name" in schema["required"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
