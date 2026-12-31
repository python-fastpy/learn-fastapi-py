"""Shared helper used by every lesson.

`chat()` sends messages to a model on Hugging Face and returns its reply.
Lesson 00 explains exactly what happens inside it.

If HF_TOKEN is not set, `chat()` returns a fake reply so the lessons
still run offline (the answers are placeholders, the numbers are real).
"""

import json
import os

HF_TOKEN = os.environ.get("HF_TOKEN")
HF_MODEL = os.environ.get("HF_MODEL", "Qwen/Qwen2.5-72B-Instruct")


def count_tokens(text: str) -> int:
    """Rough size of a text: about 4 characters per token."""
    return len(text) // 4


def chat(messages: list[dict], tools: list[dict] | None = None, max_tokens: int = 300) -> dict:
    """Return {"text": str, "tool_calls": [{"id", "name", "arguments"}]}."""
    if not HF_TOKEN:
        return fake_chat(messages, tools)

    from huggingface_hub import InferenceClient

    client = InferenceClient(token=HF_TOKEN)
    extra = {"tools": tools, "tool_choice": "auto"} if tools else {}
    reply = client.chat.completions.create(
        model=HF_MODEL, messages=messages, max_tokens=max_tokens, **extra
    ).choices[0].message

    tool_calls = [
        {"id": call.id, "name": call.function.name, "arguments": _as_dict(call.function.arguments)}
        for call in reply.tool_calls or []
    ]
    return {"text": reply.content or "", "tool_calls": tool_calls}


def _as_dict(arguments) -> dict:
    return json.loads(arguments) if isinstance(arguments, str) else dict(arguments)


def fake_chat(messages: list[dict], tools: list[dict] | None) -> dict:
    """Offline stand-in. Calls the first tool once, then repeats the tool result."""
    last = messages[-1]
    if last["role"] == "tool":
        return {"text": f"(offline) The tool said: {last['content']}", "tool_calls": []}
    if tools:
        function = tools[0]["function"]
        words = [word.strip("?!,;:") for word in last["content"].split()]
        # Guess the argument: a file name like notes.txt if present, otherwise the last word.
        guess = next((w for w in words if "." in w.strip(".")), words[-1])
        arguments = {name: guess for name in function["parameters"]["properties"]}
        return {"text": "", "tool_calls": [{"id": "call_1", "name": function["name"], "arguments": arguments}]}
    return {"text": "(offline) Set HF_TOKEN to get a real answer.", "tool_calls": []}


def title(text: str) -> None:
    mode = f"model: {HF_MODEL}" if HF_TOKEN else "OFFLINE (no HF_TOKEN set)"
    print(f"\n=== {text}  [{mode}] ===\n")
