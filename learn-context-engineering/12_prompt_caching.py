"""Lesson 12 - Prompt caching: do not pay full price for the same text twice
========================================================================

An agent sends its rules and tools again on every call. Many providers can reuse
the work for text they have just seen, which is cheaper and faster. The catch:
it only works for an identical START of the prompt (the prefix).

    call 1:  [rules][tools][question 1]
    call 2:  [rules][tools][question 2]
             |-- reused --||--- new --|

One changed character makes everything AFTER it new. So: stable text first,
changing text last.

This lesson: measure how much of the prompt could be reused with two layouts.
It simulates the matching; it does not call a model.

Picture:  diagrams/12_prompt_caching.svg
Run:  uv run python 12_prompt_caching.py
"""

import os

from common import count_tokens, title

RULES = "Follow the team style guide. " * 100
CALLS = [("10:01", "Fix the login bug"), ("10:02", "Now add a test"), ("10:03", "Write the commit message")]


def bad_layout(time: str, question: str) -> str:
    return f"Time: {time}\n{RULES}\n{question}"  # the time changes, so the rules after it are new again


def good_layout(time: str, question: str) -> str:
    return f"{RULES}\nTime: {time}\n{question}"  # the rules never change and come first


title("Lesson 12 - Prompt caching")

for layout in (bad_layout, good_layout):
    print(layout.__name__)
    previous = ""
    for time, question in CALLS:
        prompt = layout(time, question)
        same_start = os.path.commonprefix([previous, prompt])
        print(f"   {count_tokens(prompt)} tokens, reusable: {count_tokens(same_start)}")
        previous = prompt

# What breaks the cache: a time or random id at the top, adding or reordering
# tools mid-session, editing old messages (so compact rarely, not on every turn).
#
# Rules differ per provider: some cache automatically, some need a marker, most
# have a minimum length and an expiry time. Check their docs, then confirm with
# the cached-token count in the response's usage data.
# Next lesson: 13_tool_design.py
