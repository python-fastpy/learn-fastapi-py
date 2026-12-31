"""Lesson 9 - Memory: remember things between sessions
==================================================

When a session ends, its messages are gone. Memory = notes saved to disk,
with only the USEFUL ones loaded next time.

    session 1:  learn a fact  --save-->  memory/database.md
    session 2:  new question  --pick relevant notes-->  context  --> answer

Same idea as skills (Unit 1): a short description is always visible, the full
note is loaded only when it matches.

This lesson: save three notes, start a "new session", load only what fits.

Picture:  diagrams/09_memory.svg
Run:  uv run python 09_memory.py
"""

import tempfile
from pathlib import Path

from common import chat, title

memory = Path(tempfile.mkdtemp())  # a real agent uses a permanent folder


def save(name: str, description: str, note: str):
    """One file per topic. Saving the same name again UPDATES the note."""
    (memory / f"{name}.md").write_text(f"{description}\n---\n{note}")


def words(text: str) -> set:
    return {word.strip("?.,!").lower() for word in text.split()}


def recall(question: str) -> list[str]:
    """Return the notes whose description shares a word with the question."""
    found = []
    for file in sorted(memory.glob("*.md")):
        description, note = file.read_text().split("\n---\n")
        if words(description) & words(question):
            found.append(note)
    return found


title("Lesson 9 - Memory")

# Session 1: the agent learns things worth keeping.
save("database", "database tables sql", "The project uses MySQL.")
save("style", "code style formatting", "Use 4 spaces and type hints.")
save("deploy", "deploy release", "Deploy only from the main branch.")
save("database", "database tables sql", "The project uses PostgreSQL 16.")  # a fact changed: update it
print("saved notes:", sorted(file.stem for file in memory.glob("*.md")))

# Session 2: an empty conversation, but the notes are still on disk.
question = "Which database do we use?"
notes = recall(question)
print("question:   ", question)
print("recalled:   ", notes)

messages = [
    {"role": "system", "content": "Answer briefly. Notes from earlier sessions:\n" + "\n".join(notes)},
    {"role": "user", "content": question},
]
print("answer:     ", chat(messages)["text"])

# What to save:       user preferences, decisions and their reasons, corrections.
# What NOT to save:   secrets, or anything the code already says.
# Notes get old:      update or delete wrong ones, and check a note before relying on it.
# Next lesson: 10_evals.py
