import sys
import json
import logging
from typing import Any

from mcp.server import Server, NotificationOptions
from mcp.server.models import InitializationOptions
from mcp.types import Tool, TextContent
from pydantic import BaseModel, Field

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stdout,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("mcp-server-template")

app = Server("stealtho-template-server")


class HelloInput(BaseModel):
    name: str = Field(..., description="The name to greet")
    greeting: str = Field("Hello", description="Optional greeting prefix")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="hello_world",
            description="Example tool: returns a greeting for the given name",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The name to greet",
                    },
                    "greeting": {
                        "type": "string",
                        "description": "Optional greeting prefix",
                        "default": "Hello",
                    },
                },
                "required": ["name"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict[str, Any] | None) -> list[TextContent]:
    if arguments is None:
        arguments = {}
    logger.info("Tool called: %s with arguments: %s", name, arguments)

    try:
        if name == "hello_world":
            validated = HelloInput(**arguments)
            result = f"{validated.greeting}, {validated.name}! Welcome to StealthO MCP."
            return [TextContent(type="text", text=result)]

        else:
            raise ValueError(f"Unknown tool: {name}")

    except Exception as e:
        logger.error("Error executing tool '%s': %s", name, str(e), exc_info=True)
        return [TextContent(type="text", text=json.dumps({"error": str(e)}))]


async def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "server": "stealtho-template-server",
        "tools_available": len((await list_tools())),
    }


async def main() -> None:
    logger.info("Starting StealthO MCP server template")

    async with app.run(
        initialization_options=InitializationOptions(
            server_name="stealtho-template-server",
            server_version="0.1.0",
            capabilities=app.get_capabilities(
                notification_options=NotificationOptions(),
                experimental_capabilities={},
            ),
        ),
    ):
        logger.info("Server running and accepting requests")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
