"""Unit 0 - Onboarding: what is context engineering?
===================================================

The model only knows what is in its CONTEXT: the messages you send on each
call (rules, tools, conversation, files). The context window is a fixed
budget, so everything competes for space.

    context window (e.g. 128,000 tokens)
    +--------+-------+--------------+-------------+------------------+
    | rules  | tools | conversation | files read  | room for work    |
    +--------+-------+--------------+-------------+------------------+

Context engineering = putting the RIGHT information in at the RIGHT time.
The rest of the course is five ways to do that:

    Unit 1 Skills      load knowledge only when needed
    Unit 2 MCP         give the agent tools and data
    Unit 3 Plugins     bundle the above for a team
    Unit 4 Sub-agents  do messy work in a separate context
    Unit 5 Hooks       run code at fixed points to guard or add context
    Unit 6 Harness     the loop that ties it together

This lesson: measure a context, then check your setup.

Picture:  diagrams/01_onboarding.svg
Run:  uv run python 01_onboarding.py
"""

import shutil

from common import HF_TOKEN, count_tokens, title

WINDOW = 128_000

# What an agent might hold in context (token counts are examples).
context = {
    "rules": 3_000,
    "tool definitions": 12_000,
    "conversation": 30_000,
    "files read": 40_000,
}

title("Unit 0 - Onboarding")

used = sum(context.values())
for part, tokens in context.items():
    print(f"{part:<18} {tokens:>7,}")
print(f"{'room left':<18} {WINDOW - used:>7,}  ({used / WINDOW:.0%} already used)")

# Measure a real text the same way the lessons do.
sample = "Context engineering means giving the model the right information."
print(f"\n'{sample}' is about {count_tokens(sample)} tokens")

# Setup check.
print("\nHF_TOKEN set:", bool(HF_TOKEN))
for agent in ("claude", "codex", "opencode"):
    print(f"{agent} installed:", bool(shutil.which(agent)))

# Next lesson: 02_agent_skills.py
