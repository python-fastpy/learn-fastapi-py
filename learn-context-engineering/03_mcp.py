"""Unit 2 - MCP (Model Context Protocol): give the agent tools
=============================================================

Skills give knowledge. MCP gives CAPABILITIES: functions the model can ask
the agent to run (search docs, get weather, query a database).

MCP is a simple request/response protocol (JSON-RPC):

    agent (client)                           MCP server
         |  tools/list                            |
         |--------------------------------------->|   "what can you do?"
         |<---------------------------------------|   names + descriptions + inputs
         |                                        |
         |  (agent shows these tools to the model;
         |   model answers: "call get_weather(city=Paris)")
         |                                        |
         |  tools/call get_weather {city: Paris}  |
         |--------------------------------------->|
         |<---------------------------------------|   "18C, light rain"
         |  (agent gives the result back to the model, which writes the final answer)

The model never runs the tool. The agent runs it and reports back.

Why a standard? 5 agents x 10 services = 50 custom integrations.
With MCP each side is written once: 5 clients + 10 servers = 15.

This lesson: a tiny fake MCP server in plain Python, then the full loop.
Part 2 (03b_mcp_real.py) does the same with the official `mcp` package.

Picture:  diagrams/03_mcp.svg
Run:  uv run python 03_mcp.py
"""

import json

from common import chat, count_tokens, title


class WeatherServer:
    """A minimal MCP-style server with one tool."""

    def list_tools(self):  # answers "tools/list"
        return [{
            "name": "get_weather",
            "description": "Get the current weather for a city",
            "inputSchema": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
        }]

    def call_tool(self, name, arguments):  # answers "tools/call"
        return f"{arguments['city']}: 18C, light rain"


title("Unit 2 - MCP")

server = WeatherServer()

# Step 1: ask the server what tools it has.
mcp_tools = server.list_tools()

# Step 2: convert to the format the model API expects.
model_tools = [
    {"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t["inputSchema"]}}
    for t in mcp_tools
]

# Step 3: ask the model. It replies with a tool request instead of text.
messages = [{"role": "user", "content": "What is the weather in Paris?"}]
reply = chat(messages, tools=model_tools)
request = reply["tool_calls"][0]
print("model asks for:", request["name"], request["arguments"])

# Step 4: the agent runs the tool on the server.
result = server.call_tool(request["name"], request["arguments"])
print("server returns:", result)

# Step 5: give the result back so the model can write the final answer.
messages.append({"role": "assistant", "content": "", "tool_calls": [
    {"id": request["id"], "type": "function",
     "function": {"name": request["name"], "arguments": json.dumps(request["arguments"])}}]})
messages.append({"role": "tool", "tool_call_id": request["id"], "content": result})
print("final answer:  ", chat(messages, tools=model_tools)["text"])

# Cost warning: tool definitions are sent on EVERY call.
print(f"\n1 tool = about {count_tokens(json.dumps(model_tools))} tokens per call; 50 tools = 50x that.")
print("Only expose the tools a task needs.")
# Next lesson: 03b_mcp_real.py
