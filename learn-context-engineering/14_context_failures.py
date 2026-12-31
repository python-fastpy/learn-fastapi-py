"""Lesson 14 - Context failures: when more context gives worse answers
==================================================================

Text that fits in the window can still hurt. Four common problems:

    buried        the key fact sits in the middle of a lot of text
    distracting   unrelated text pulls the answer off topic
    conflicting   an old and a new version of the same fact
    poisoned      an early mistake stays in the history and gets repeated

    problem                     fix
    buried, distracting    -->  remove what the task does not need
    conflicting            -->  keep only the newest version
    poisoned               -->  correct it, or start a fresh session

This lesson: clean a messy context, then ask the same question with both.

Picture:  diagrams/14_context_failures.svg
Run:  uv run python 14_context_failures.py
"""

from common import chat, count_tokens, title

# (date, topic, text): what an agent might have collected.
notes = [("2024-01-01", f"meeting {i}", "We talked about the office plants. " * 5) for i in range(20)]
notes.insert(5, ("2023-03-01", "api limit", "The API limit is 100 requests per minute."))
notes.insert(12, ("2025-06-01", "api limit", "The API limit is 500 requests per minute."))


def clean(notes, topic_word: str):
    """Keep only notes on the topic, and only the newest note per topic."""
    newest = {}
    for date, topic, text in sorted(notes):  # oldest first, so newer notes replace older ones
        if topic_word in topic:
            newest[topic] = (date, topic, text)
    return list(newest.values())


def ask(notes, question: str):
    context = "\n".join(text for _, _, text in notes)
    print(f"   {count_tokens(context)} tokens")
    print("   answer:", chat([{"role": "user", "content": f"{context}\n\n{question}"}], max_tokens=60)["text"])


title("Lesson 14 - Context failures")

question = "What is the API limit? Reply with the number only."
print("messy context (two different limits, no dates):")
ask(notes, question)
print("clean context:")
ask(clean(notes, "api"), question)

# A strong model may still get the messy one right. The point is that you made it
# guess, and paid for the extra tokens. Use evals (lesson 10) to see the effect.
#
# When an agent gives a bad answer, print the exact messages it received and ask:
# "Could a person answer correctly from only this?" If not, fix the context first.
# Next lesson: 15_prompt_injection.py
