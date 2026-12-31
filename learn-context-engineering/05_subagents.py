"""Unit 4 - Sub-agents: keep the main context clean
=================================================

Reading 12 files to find one bug fills the main agent's context with noise.
A sub-agent does that reading in ITS OWN context and returns a short summary.

    without a sub-agent              with a sub-agent

    PARENT context                   PARENT context          SUB-AGENT context
    +---------------------+          +----------------+      +-------------------+
    | question            |          | question       | task | rules             |
    | file 1 ... file 12  |          | short summary  |<---->| file 1 ... file 12|
    | answer              |          | answer         |      | (thrown away)     |
    +---------------------+          +----------------+      +-------------------+
        big and noisy                    small and focused

A sub-agent is just: a role prompt + its own message list + (optionally) fewer tools.

Four ways to organize them:

    fan-out / fan-in   same input to several at once, then merge the answers
    pipeline           research -> implement -> review (each gets the last output)
    supervisor         a lead agent decides who does what, and checks the work
    swarm              agents hand work to each other, with no lead

Use them for: reading many files, independent tasks, a fresh second opinion.
Avoid them for: tiny tasks, or several agents editing the same file.

This lesson: measure the saving, then run a fan-out and a pipeline.

Picture:  diagrams/05_subagents.svg
Run:  uv run python 05_subagents.py
"""

from concurrent.futures import ThreadPoolExecutor

from common import chat, count_tokens, title

# Twelve fake source files; only module_7 has a bug.
files = {f"module_{i}.py": "def handler():\n    pass  # " + "filler " * 150 for i in range(12)}
files["module_7.py"] += "\n# BUG: connection is never closed"


def run_subagent(role: str, task: str, material: str) -> str:
    """Give a task to a fresh agent. Its messages are private to this call."""
    messages = [
        {"role": "system", "content": role},
        {"role": "user", "content": f"{task}\n\n{material}"},
    ]
    return chat(messages, max_tokens=100)["text"]


title("Unit 4 - Sub-agents")

question = "Which module has a bug?"
all_files = "\n".join(f"# {name}\n{code}" for name, code in files.items())

# Without a sub-agent the parent must hold every file.
without = count_tokens(question + all_files)

# With a sub-agent the parent only holds the summary.
summary = run_subagent("Find bugs. Reply in one sentence.", question, all_files)
if summary.startswith("(offline)"):  # placeholder answer, so write the real finding by hand
    summary = "module_7.py never closes its connection."
with_agent = count_tokens(question + summary)

print(f"parent context without sub-agent: {without:,} tokens")
print(f"parent context with sub-agent:    {with_agent:,} tokens")
print("summary:", summary)

# Fan-out: same code, different roles, all running at the same time.
code = "def add(a, b): return a - b"
roles = {
    "reviewer": "Name the biggest problem in one sentence.",
    "tester": "Write one pytest test. Output only code.",
    "documenter": "Write a one-line docstring.",
}
with ThreadPoolExecutor() as pool:
    answers = list(pool.map(lambda role: run_subagent(role, "Handle this code.", code), roles.values()))
print("\nfan-out:")
for name, answer in zip(roles, answers):  # fan-in: the parent collects the answers
    print(f"  {name}: {answer}")

# Pipeline: each step works on the previous step's output.
print("\npipeline:")
work = code
for name, role in {
    "fixer": "Fix the bug. Output only code.",
    "checker": "Is this code correct? Answer yes or no, with one reason.",
}.items():
    work = run_subagent(role, "Handle this:", work)
    print(f"  {name}: {work}")

# Tips:
# - Ask the sub-agent to include file:line so the parent can verify its summary.
# - Give each sub-agent only the tools it needs (a reviewer does not need to edit files).
# Next lesson: 06_hooks.py
