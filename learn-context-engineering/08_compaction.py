"""Lesson 8 - Compaction: what to do when the window fills up
=========================================================

The loop in lesson 07 only ever ADDS messages. Sooner or later they no longer fit.
Two fixes, cheapest first:

    1. clear old tool results    the agent can run the tool again if needed
    2. summarize old turns       keep decisions and facts, drop the chat

    before:  [rules] [old turns ............................] [recent turns]
    after:   [rules + summary] [recent turns]

This lesson: apply both to a long conversation and measure each step.

Picture:  diagrams/08_compaction.svg
Run:  uv run python 08_compaction.py
"""

from common import chat, count_tokens, title

LIMIT = 500       # compact above this size (a real agent uses e.g. 80% of the window)
KEEP_RECENT = 2   # newest messages stay word for word

rules = {"role": "system", "content": "You are a coding assistant. Answer briefly."}
history = [
    {"role": "user", "content": "We use PostgreSQL. Find out why login is slow."},
    {"role": "tool", "content": "log line: SELECT * FROM users took 900ms\n" * 60},
    {"role": "assistant", "content": "The users.email column has no index. " + "Here is the long explanation. " * 40},
    {"role": "user", "content": "Add the index, but do not touch the sessions table."},
    {"role": "assistant", "content": "Done: added index idx_users_email. " + "Details of the change. " * 40},
    {"role": "user", "content": "Thanks, login is fast now."},
    {"role": "assistant", "content": "Great. Anything else?"},
]


def size(messages) -> int:
    return sum(count_tokens(m["content"]) for m in messages)


def clear_tool_results(messages):
    """Fix 1: replace old tool output with a short note."""
    old, recent = messages[:-KEEP_RECENT], messages[-KEEP_RECENT:]
    return [{**m, "content": "[old result cleared]"} if m["role"] == "tool" else m for m in old] + recent


def summarize(messages) -> str:
    """Fix 2: ask the model for the few facts worth keeping."""
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
    prompt = "Summarize for a colleague taking over. Keep decisions, names and limits set by the user.\n\n"
    summary = chat([{"role": "user", "content": prompt + transcript}], max_tokens=150)["text"]
    if summary.startswith("(offline)"):  # placeholder answer, so write the summary by hand
        summary = "PostgreSQL. Login was slow; fixed with idx_users_email. User rule: do not touch the sessions table."
    return summary


title("Lesson 8 - Compaction")
print("start:               ", size([rules] + history), "tokens")

if size([rules] + history) > LIMIT:
    history = clear_tool_results(history)
    print("tool results cleared:", size([rules] + history), "tokens")

if size([rules] + history) > LIMIT:
    old, recent = history[:-KEEP_RECENT], history[-KEEP_RECENT:]
    summary = summarize(old)
    rules = {**rules, "content": rules["content"] + "\n\nEarlier in this conversation:\n" + summary}
    history = recent
    print("old turns summarized:", size([rules] + history), "tokens")
    print("\nsummary:", summary)

# Does the agent still know the important rule?
history.append({"role": "user", "content": "Which table must you not touch?"})
print("\nanswer:", chat([rules] + history)["text"])

# Tips:
# - A summary loses detail. Save anything you must not lose to a file (next lesson).
# - Never separate a tool request from its result: the API rejects half a pair.
# Next lesson: 09_memory.py
