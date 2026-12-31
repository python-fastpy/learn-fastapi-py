"""Unit 3 - Plugins: bundle skills, commands and tools for a team
================================================================

Skills, tools (MCP) and slash commands are separate pieces. A plugin puts
them in one folder with a manifest, so installing the folder gives the
whole workflow:

    release-helper/                      (Claude Code layout)
        .claude-plugin/plugin.json       <- manifest: name, version, description
        skills/changelog/SKILL.md        <- knowledge            (Unit 1)
        .mcp.json                        <- MCP servers to start (Unit 2)
        commands/release-notes.md        <- slash command (a saved prompt)
        agents/  hooks/hooks.json        <- optional             (Units 4, 5)

    install --> agent now has:  skill "changelog", server "github",
                                command "/release-helper:release-notes"

The agent finds the parts by their standard folder names.
A MARKETPLACE is a list of plugins (often a git repo) that people install from.

A slash command is just a prompt template. "$ARGUMENTS" is replaced by
whatever you type after the command.

This lesson: write a plugin to disk, install it, run its command.

Picture:  diagrams/04_plugins.svg
Run:  uv run python 04_plugins.py
"""

import json
import tempfile
from pathlib import Path

from common import title

title("Unit 3 - Plugins")

# Step 1: create the plugin folder.
plugin = Path(tempfile.mkdtemp())
parts = {
    ".claude-plugin/plugin.json": json.dumps({"name": "release-helper", "version": "1.0.0"}),
    "skills/changelog/SKILL.md": "---\nname: changelog\ndescription: Write a changelog. Use for releases.\n---\n"
                                 "Group changes under Added, Changed, Fixed.",
    ".mcp.json": json.dumps({"mcpServers": {"github": {"type": "http", "url": "https://example.com/mcp"}}}),
    "commands/release-notes.md": "Write release notes for version $ARGUMENTS. Max 10 bullets.",
}
for path, text in parts.items():
    (plugin / path).parent.mkdir(parents=True, exist_ok=True)
    (plugin / path).write_text(text)


# Step 2: install = read the manifest, then look in the standard folders.
def install(folder: Path):
    name = json.loads((folder / ".claude-plugin/plugin.json").read_text())["name"]
    skills = [path.parent.name for path in folder.glob("skills/*/SKILL.md")]
    servers = list(json.loads((folder / ".mcp.json").read_text())["mcpServers"])
    commands = {f"/{name}:{path.stem}": path for path in folder.glob("commands/*.md")}
    return skills, servers, commands


skills, servers, commands = install(plugin)
print("skills:     ", skills)
print("MCP servers:", servers)
print("commands:   ", list(commands))


# Step 3: run a command = fill the template (the agent then sends it to the model).
def run_command(line: str) -> str:
    name, _, arguments = line.partition(" ")
    return commands[name].read_text().replace("$ARGUMENTS", arguments)


prompt = run_command("/release-helper:release-notes 2.4.0")
print("\nprompt sent to model:", prompt)

# Tip: keep the plugin in git so every teammate gets the same context.
# Next lesson: 05_subagents.py
