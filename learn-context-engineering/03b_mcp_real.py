"""Unit 2, part 2 - A real MCP server with the official SDK
========================================================

A server can offer three things:

    tool       an action                 the MODEL decides to call it
    resource   data to read, with a URI  the APP decides to load it
    prompt     a saved prompt template   the USER picks it

The SDK builds each name, description and input schema from your function's
name, docstring and type hints.

Who is who:  HOST (Claude Code) contains a CLIENT, which talks to a SERVER (this file).

How they connect:
    stdio   the host starts the server as a local process
    http    the server runs elsewhere, shared by many users (needs auth)
Here client and server share one process, so there is nothing to start.

Older tutorials say `FastMCP`; version 2 of the SDK renamed it `MCPServer`.

Picture:  diagrams/03b_mcp_real.svg
Run:  uv run python 03b_mcp_real.py
"""

import asyncio

from mcp import Client
from mcp.server import MCPServer

server = MCPServer("weather")


@server.tool()
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    return f"{city}: 18C, light rain"


@server.resource("weather://cities")
def cities() -> str:
    """Cities this server knows."""
    return "Paris, London, Tokyo"


@server.prompt()
def packing_list(city: str) -> str:
    """Ask for a packing list."""
    return f"Check the weather in {city}, then list what I should pack."


async def main():
    async with Client(server) as client:
        tools = await client.list_tools()
        print("tools:   ", [tool.name for tool in tools.tools])

        result = await client.call_tool("get_weather", {"city": "Paris"})
        print("tool:    ", result.content[0].text)

        resource = await client.read_resource("weather://cities")
        print("resource:", resource.contents[0].text)

        prompt = await client.get_prompt("packing_list", {"city": "Paris"})
        print("prompt:  ", prompt.messages[0].content.text)


if __name__ == "__main__":
    asyncio.run(main())

# To use it from a real agent, replace asyncio.run(main()) with server.run()
# (stdio), then register it:  claude mcp add weather -- uv run python 03b_mcp_real.py
# Next lesson: 04_plugins.py
