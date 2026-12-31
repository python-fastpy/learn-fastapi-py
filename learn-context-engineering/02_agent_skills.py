"""Unit 1 - Agent Skills: load knowledge only when it is needed
==============================================================

A skill is a folder with a SKILL.md file:

    skills/review-python/SKILL.md
        ---
        name: review-python
        description: Review Python code. Use when asked to review a .py file.
        ---
        (long instructions go here)

The agent keeps only the short name + description in context. It reads the
long instructions only when a task matches. This is "progressive disclosure".

    always in context (small)         loaded when matched (large)
    name + description  ---task--->   full SKILL.md body

A skill folder can also hold extra files, opened only if SKILL.md points to them:

    references/style-guide.md   details read on demand
    scripts/check.py            code to run (only its output enters the context)

This lesson: build 3 skills, pick one for a task, compare token cost.

Picture:  diagrams/02_agent_skills.svg
Run:  uv run python 02_agent_skills.py
"""

import tempfile
from pathlib import Path

from common import chat, count_tokens, title

SKILLS = {
    "write-commit-message": ("Write commit messages. Use when asked for a commit message.", "Format: type(scope): summary.\n" * 40),
    "review-python": ("Review Python code. Use when asked to review a .py file.", "Check mutable defaults, bare except.\n" * 40),
    "write-sql": ("Write safe SQL. Use for database queries.", "Always use parameters, never f-strings.\n" * 40),
}


def create_skill_files(folder: Path):
    for name, (description, body) in SKILLS.items():
        (folder / name).mkdir()
        (folder / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {description}\n---\n{body}")


def read_skill(path: Path):
    """Split a SKILL.md into (description, body)."""
    _, header, body = path.read_text().split("---\n", 2)
    description = header.split("description: ")[1].strip()
    return description, body


def choose_skill(task: str, descriptions: dict) -> str:
    """Show only the descriptions to the model and let it choose."""
    menu = "\n".join(f"{name}: {text}" for name, text in descriptions.items())
    prompt = f"Skills:\n{menu}\n\nTask: {task}\nReply with the best skill name only."
    answer = chat([{"role": "user", "content": prompt}], max_tokens=20)["text"]
    for name in descriptions:
        if name in answer:
            return name

    # Offline fallback: pick the skill whose description shares the most words with the task.
    task_words = set(task.lower().split())

    def shared_words(name):
        return len(task_words & set(descriptions[name].lower().split()))

    return max(descriptions, key=shared_words)


title("Unit 1 - Agent Skills")

folder = Path(tempfile.mkdtemp())
create_skill_files(folder)

# Step 1: read ONLY descriptions (this is what stays in context).
parsed = {path.parent.name: read_skill(path) for path in folder.glob("*/SKILL.md")}
descriptions = {name: description for name, (description, _) in parsed.items()}

# Step 2: choose a skill for the task.
task = "Please write a commit message for my bug fix"
chosen = choose_skill(task, descriptions)
print("task:  ", task)
print("chosen:", chosen)

# Step 3: only now load the full body of the chosen skill.
body = parsed[chosen][1]

# Step 4: compare costs.
menu_cost = count_tokens(" ".join(descriptions.values()))
all_bodies = sum(count_tokens(body_text) for _, body_text in parsed.values())
print(f"\nprogressive disclosure: {menu_cost + count_tokens(body)} tokens")
print(f"load every skill:       {menu_cost + all_bodies} tokens")

# Skill not working?
# - Never chosen:     the description must say WHAT it does and WHEN to use it.
# - Chosen too often: the description is too broad; narrow it.
# - Not found:        check the path (skills/<name>/SKILL.md) and the --- header.
# Next lesson: 03_mcp.py
