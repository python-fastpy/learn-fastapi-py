"""Unit 6 (Bonus) - Nano harness: the whole agent in one small loop
=================================================================

Claude Code, Codex and OpenCode are all this loop:

    messages = [rules, user task]
    repeat:
        reply = model(messages, tools)
        if no tool requested:  return reply          <- done
        run each requested tool (hooks can block it)
        add the results to messages                  <- model sees them next round

Where each earlier unit plugs in:

    Unit 1 skills      -> RULES text (or files read on demand)
    Unit 2 MCP         -> TOOLS list
    Unit 4 sub-agents  -> a tool that calls run_agent() again
    Unit 5 hooks       -> check_tool() before running a tool

A step limit stops the loop from running forever.

Picture:  diagrams/07_nano_harness.svg
Run:  uv run python 07_nano_harness.py
"""

import json
import tempfile
from pathlib import Path

from common import chat, title

workdir = Path(tempfile.mkdtemp())
(workdir / "notes.txt").write_text("Context engineering = right information at the right time.")

RULES = "You are a small coding agent. Use tools to look at files, then answer briefly."


# --- tools ----------------------------------------------------------------
def read_file(path: str) -> str:
    file = workdir / path
    return file.read_text() if file.exists() else "error: file not found"


TOOL_FUNCTIONS = {"read_file": read_file}

TOOLS = [{
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read a text file from the working folder",
        "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]},
    },
}]


# --- hook (Unit 5) --------------------------------------------------------
def check_tool(name: str, arguments: dict):
    """Return a reason to block the call, or None to allow it."""
    if ".." in arguments.get("path", ""):
        return "path must stay inside the working folder"


# --- the loop -------------------------------------------------------------
def run_agent(task: str, max_steps: int = 5) -> str:
    messages: list[dict] = [{"role": "system", "content": RULES}, {"role": "user", "content": task}]

    for step in range(1, max_steps + 1):
        reply = chat(messages, tools=TOOLS)

        if not reply["tool_calls"]:  # the model is done
            return reply["text"]

        # Record what the model asked for.
        messages.append({"role": "assistant", "content": reply["text"], "tool_calls": [
            {"id": c["id"], "type": "function", "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}}
            for c in reply["tool_calls"]]})

        # Run each tool and record the result.
        for call in reply["tool_calls"]:
            blocked = check_tool(call["name"], call["arguments"])
            result = blocked or TOOL_FUNCTIONS[call["name"]](**call["arguments"])
            print(f"step {step}: {call['name']}({call['arguments']}) -> {result}")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})

    return "stopped: too many steps"


title("Unit 6 - Nano harness")
print("answer:", run_agent("Read notes.txt and tell me what it says."))
# Next lesson: 08_compaction.py
