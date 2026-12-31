"""Unit 5 - Hooks: code that runs at fixed points in the agent loop
=================================================================

A prompt rule ("never delete files") is only a request. A hook is code the
agent runs automatically, so it is a guarantee.

    session starts
         |
         v
    SessionStart  --> add project rules to context
         |
    UserPromptSubmit --> log the prompt, or add context to it
         |
    model asks to use a tool
         |
         v
    PreToolUse    --> can BLOCK the call (the tool never runs)
         |
    tool runs
         |
         v
    PostToolUse   --> can ADD info to context (lint results) or write a log
         |
    Stop / SessionEnd --> notify, save state, clean up

Three uses: guardrails (block), automation (lint, format), observability (log).

A hook is a plain function. It returns nothing to allow, or a dict:
    {"block": "reason"}      stop the tool call
    {"context": "text"}      add text to the agent's context

This lesson: hooks before and after a tool, and a tiny runner that respects them.

Picture:  diagrams/06_hooks.svg
Run:  uv run python 06_hooks.py
"""

from common import title

audit_log = []


# --- the hooks ------------------------------------------------------------
def pre_tool_hook(tool, args):
    """Runs BEFORE a tool. Blocks dangerous commands and protected files."""
    if "rm -rf" in args.get("command", ""):
        return {"block": "destructive command"}
    if args.get("path", "").startswith("migrations/"):
        return {"block": "migrations/ is read-only"}


def post_tool_hook(tool, args):
    """Runs AFTER a tool. Logs the call and gives lint feedback on Python edits."""
    audit_log.append(f"{tool} {args}")
    if tool == "edit_file" and args["path"].endswith(".py"):
        return {"context": "linter: 2 warnings"}


# --- the runner (this is where the agent would call hooks) ----------------
def run_tool(tool, args):
    verdict = pre_tool_hook(tool, args)
    if verdict and "block" in verdict:
        return f"BLOCKED: {verdict['block']}"

    result = f"ran {tool}"  # a real agent would execute the tool here
    feedback = post_tool_hook(tool, args)
    return result + (f" | extra context: {feedback['context']}" if feedback else "")


title("Unit 5 - Hooks")

print(run_tool("bash", {"command": "pytest -q"}))
print(run_tool("bash", {"command": "rm -rf /"}))
print(run_tool("edit_file", {"path": "migrations/001.sql"}))
print(run_tool("edit_file", {"path": "app/main.py"}))
print("\naudit log:", audit_log)

# In Claude Code a hook is a command listed in .claude/settings.json:
#
#   {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
#       {"type": "command", "command": "python check.py"}]}]}}
#
# check.py reads the call as JSON from stdin (tool_name, tool_input), then:
#   exit 0 = no objection     exit 2 = BLOCK (stderr tells the model why)
# Other exit codes, such as a crash, do not block. Matching text like "rm -rf" is
# easy to get around, so use the agent's permission settings as well.
# Next lesson: 07_nano_harness.py
