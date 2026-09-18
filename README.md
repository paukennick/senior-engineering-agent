# Senior Engineering Agent

An evidence-driven engineering team defined once and rendered for two platforms:
**Claude Code** subagents and **Anthropic Managed Agents** definitions applied with
the `ant` CLI.

A coordinator plus seven specialists cover architecture, implementation, defensive
security, adversarial testing, performance, infrastructure, and independent release
validation. Primary language coverage is JavaScript/TypeScript, Python, Go, Rust, C,
and C++; repository discovery lets the team adapt to other stacks.

The package never claims software is fully secure, bug-free, unbreakable, or
completely optimized. Work ends in exactly one of: **Verified within stated scope**,
**Conditionally acceptable**, **Changes required**, **Blocked**.

## Why a generator

Claude Code and Managed Agents express the same idea with incompatible schemas —
different name casing, different model syntax, different tool grammar, different
delegation model. Neither parser tolerates the other's frontmatter, so one file
cannot serve both. What *is* shareable is the part that matters: the system prompt.

`roles/` holds the canonical definition. `build.py` renders both editions into
`dist/`. Skills are shared verbatim and never generated.

```
roles/<slug>.md          canonical: prose + neutral frontmatter   <- edit this
build.py                 renderer, stdlib only
dist/claude-code/agents/ GENERATED  -> .claude/agents/
dist/managed-agents/     GENERATED  -> ant apply
skills/                  shared as-is, both platforms
docs/capabilities.md     GENERATED  -> authorization matrix
```

## Quick start

```bash
git clone https://github.com/<owner>/senior-engineering-agent
cd senior-engineering-agent
python3 build.py doctor          # verify dist/ matches roles/
python3 build.py install ~/dev/my-project
```

`install` copies the Claude Code edition into `<project>/.claude/agents/` and the
skills into `<project>/.claude/skills/`. Add `--managed` to also install
`managed-agents/agents/` for `ant apply`. Then:

```bash
cd ~/dev/my-project
claude
```

See [docs/command-schema.md](docs/command-schema.md) for the Managed Agents path,
including mounting a repository into a session.

## Skills are single-source

The four skills — `codebase-discovery`, `adversarial-validation`, `performance-proof`,
`release-readiness` — live in `skills/` and are copied, not rendered.

Claude Code reads `.claude/skills/` directly. Managed Agents scans that same directory
when the repository is mounted as a `github_repository` resource and injects each
skill's name, description, and sandbox path into the system prompt. One copy serves
both, which also removes the need to upload skills and paste `skill_*` IDs into agent
definitions.

Three constraints on the Managed Agents side: the scan runs once at session start, so
mid-session skill edits do not register; only `.claude/skills/<name>/SKILL.md` is
discovered; and the first 64 skill directories are announced.

## Editing a role

Change `roles/<slug>.md`, then rebuild:

```bash
python3 build.py build
```

Never edit anything under `dist/` — it is overwritten, and `build.py doctor` fails
in CI when it drifts. The canonical frontmatter is small on purpose:

```yaml
---
slug: security-reviewer
title: Security Reviewer
description: ...
tier: standard                       # standard -> sonnet, lead -> opus
effort: high
capabilities: [read, search, execute]
skills: [codebase-discovery, adversarial-validation]
---
```

Capabilities are a platform-neutral vocabulary — `read`, `search`, `execute`, `write`,
`web` — that the renderer maps to each platform's tool names. Adding a capability is
the only place a new tool has to be taught to both editions. Full schema in
[docs/frontmatter-schemas.md](docs/frontmatter-schemas.md).

## What each role may do

Reviewers cannot write, and that is enforced by the generated tool lists rather than
by instruction. The full matrix, including the authorization model for external
systems, is generated into [docs/capabilities.md](docs/capabilities.md).

## Using it as an omni step

The renderer is dependency-free and subcommand-shaped so it can be driven by an
[OmniEngineering](https://github.com/M4K4TT4CK/OmniEngineering) workspace rather than
run by hand. See [docs/omni-step.md](docs/omni-step.md) for the integration contract.

## Before you attach a regulated repository

Managed Agents is a stateful beta service, and mounting a repository sends it to an
Anthropic-hosted sandbox. Confirm current retention, residency, compliance, and
workspace controls before attaching regulated, export-controlled, or otherwise
restricted code. A self-hosted sandbox alone does not change the model-service data
boundary. The Claude Code edition runs locally and does not carry this concern.
