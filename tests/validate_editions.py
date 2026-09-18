#!/usr/bin/env python3
"""Validate the rendered editions against each platform's published schema.

Deliberately independent of build.py: it re-reads what was written to disk and
checks it the way the platforms would, so a renderer bug cannot validate itself.
Standard library only.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CC = ROOT / "dist" / "claude-code" / "agents"
MA = ROOT / "dist" / "managed-agents" / "agents"

MANAGED_MODELS = {"claude-opus-5", "claude-sonnet-5", "claude-fable-5-1"}
MANAGED_TOOLS = {"read", "write", "edit", "bash", "glob", "grep", "web_search", "web_fetch"}
POLICIES = {"always_allow", "always_ask", "auto"}
CLAUDE_TOOLS = {"Read", "Glob", "Grep", "Bash", "Write", "Edit", "WebSearch", "WebFetch"}
CLAUDE_MODELS = {"opus", "sonnet", "haiku", "inherit"}
EFFORTS = {"low", "medium", "high", "xhigh", "max"}
TOOLSET = "agent_toolset_20260401"


def frontmatter(path: Path) -> tuple[list[str], str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return [], ""
    _, raw, body = text.split("---", 2)
    return raw.strip().splitlines(), body.strip()


def scalar(lines: list[str], key: str) -> str | None:
    for line in lines:
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip()
    return None


def check_claude_code(path: Path, problems: list[str]) -> None:
    lines, body = frontmatter(path)
    name = scalar(lines, "name")
    if name != path.stem:
        problems.append(f"{path.name}: name {name!r} does not match filename")
    if not name or not re.fullmatch(r"[a-z0-9-]+", name):
        problems.append(f"{path.name}: name must be lowercase letters, digits, hyphens")
    if not scalar(lines, "description"):
        problems.append(f"{path.name}: missing description")
    if scalar(lines, "model") not in CLAUDE_MODELS:
        problems.append(f"{path.name}: model {scalar(lines, 'model')!r} invalid")
    if scalar(lines, "effort") not in EFFORTS:
        problems.append(f"{path.name}: effort {scalar(lines, 'effort')!r} invalid")
    tools = scalar(lines, "tools") or ""
    for token in re.split(r",\s*(?![^(]*\))", tools):
        token = token.strip()
        if not token:
            continue
        if token.startswith("Agent("):
            if not token.endswith(")"):
                problems.append(f"{path.name}: unbalanced Agent(...)")
                continue
            for slug in token[len("Agent("):-1].split(","):
                slug = slug.strip()
                if not re.fullmatch(r"[a-z0-9-]+", slug):
                    problems.append(f"{path.name}: bad delegate {slug!r}")
                elif not (CC / f"{slug}.md").is_file():
                    problems.append(f"{path.name}: delegates to missing agent {slug!r}")
        elif token not in CLAUDE_TOOLS:
            problems.append(f"{path.name}: unknown tool {token!r}")
    if not body:
        problems.append(f"{path.name}: empty system prompt")


def check_managed(path: Path, problems: list[str]) -> None:
    lines, body = frontmatter(path)
    if not scalar(lines, "name"):
        problems.append(f"{path.name}: missing name")
    if not scalar(lines, "description"):
        problems.append(f"{path.name}: missing description")
    joined = "\n".join(lines)
    model = re.search(r"^model:\n\s+id:\s*(\S+)\n\s+effort:\s*(\S+)", joined, re.M)
    if not model:
        problems.append(f"{path.name}: model must be an object with id and effort")
    else:
        if model.group(1) not in MANAGED_MODELS:
            problems.append(f"{path.name}: model id {model.group(1)!r} invalid")
        if model.group(2) not in EFFORTS:
            problems.append(f"{path.name}: effort {model.group(2)!r} invalid")
    if f"- type: {TOOLSET}" not in joined:
        problems.append(f"{path.name}: missing or wrong toolset type")
    if "default_config:\n      enabled: false" not in joined:
        problems.append(f"{path.name}: toolset is not fail-closed")
    for tool in re.findall(r"^      - name:\s*(\S+)", joined, re.M):
        if tool not in MANAGED_TOOLS:
            problems.append(f"{path.name}: unknown tool {tool!r}")
    for policy in re.findall(r"permission_policy:\n\s+type:\s*(\S+)", joined):
        if policy not in POLICIES:
            problems.append(f"{path.name}: invalid permission policy {policy!r}")
    if re.search(r"permission_policy:[ \t]+\S", joined):
        problems.append(f"{path.name}: permission_policy must be an object, not a string")
    if "multiagent:" in joined:
        if "  type: coordinator" not in joined:
            problems.append(f"{path.name}: multiagent.type must be coordinator")
        for rel in re.findall(r"^    - (\./\S+\.md)$", joined, re.M):
            if not (path.parent / rel).is_file():
                problems.append(f"{path.name}: roster path {rel} does not resolve")
    if not body:
        problems.append(f"{path.name}: empty system prompt")


def main() -> int:
    problems: list[str] = []
    cc_files = sorted(CC.glob("*.md"))
    ma_files = sorted(MA.glob("*.md"))
    if not cc_files or not ma_files:
        print("no rendered output found; run `python3 build.py build`", file=sys.stderr)
        return 1
    if {p.stem for p in cc_files} != {p.stem for p in ma_files}:
        problems.append("editions do not cover the same set of roles")
    for path in cc_files:
        check_claude_code(path, problems)
    for path in ma_files:
        check_managed(path, problems)
    if problems:
        for problem in problems:
            print(f"invalid: {problem}", file=sys.stderr)
        return 1
    print(f"valid: {len(cc_files)} Claude Code agents, {len(ma_files)} Managed Agents definitions")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
