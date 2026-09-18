# Running as an omni step

[OmniEngineering](https://github.com/M4K4TT4CK/OmniEngineering) keeps one `.ai/` source
of truth and regenerates per-assistant entrypoints with `omni sync`. This package is
built to slot into that model rather than sit beside it as a second, unrelated build
system.

## Contract

`build.py` holds to the same constraints as the `omni` CLI, so it can be invoked as a
step without changing omni's dependency story:

- **Standard library only.** No YAML, no TOML, no third-party anything.
- **Subcommand-shaped.** `build`, `doctor`, `install` — the same verbs omni already uses.
- **Deterministic.** Byte-identical output for identical input; newline-normalized to `\n`.
- **Non-destructive.** Writes only to `dist/`, `docs/capabilities.md`, and paths given
  explicitly to `install`. Never touches `CLAUDE.md`, `AGENTS.md`, `.ai/`, or anything
  omni owns.
- **Exit codes.** `doctor` exits 1 on drift and prints one line per problem to stderr,
  matching what `omni doctor` expects to aggregate.

## Wiring

An `omni agents` step maps onto the three verbs directly:

| omni verb | Delegates to | Purpose |
| --- | --- | --- |
| `omni agents build` | `build.py build` | Regenerate both editions. |
| `omni doctor` | `build.py doctor` | Fold agent-team drift into the existing health report. |
| `omni adopt` / `omni sync` | `build.py install <project>` | Place the rendered team and shared skills into the adopting repository. |

Register the outputs as generated artifacts in `.ai/context-manifest.json` so the same
"this file is produced, not authored" rule that covers the assistant shims also covers
`.claude/agents/`. Suggested shape:

```json
{
  "generated_artifacts": {
    "claude_code_agents": ".claude/agents/",
    "managed_agents": "managed-agents/agents/",
    "agent_capabilities": "docs/capabilities.md"
  },
  "agent_team_source": "roles/"
}
```

## Why the roles stay out of `.ai/`

`.ai/` carries project-specific governance — requirements, rulepacks, the project map,
safety flags. Roles are the opposite: identical across every project that adopts them,
and versioned with this package rather than with the repository that uses them. Keeping
them here means a role fix ships once and every adopting project picks it up on the next
sync, instead of drifting per repository.

What *is* project-specific — which roles a repo enables, and the real build, test, lint,
and typecheck commands they should run — already lives in `.ai/project-configuration.md`.
The `codebase-discovery` skill exists precisely to derive verification commands from the
repository rather than guess them, so the roles do not need to hardcode them.

## Ordering

Run the agent step after `omni sync` writes entrypoints, not before. The roles reference
skills by directory name, and `doctor` verifies each one resolves to a real `SKILL.md`;
running it first would report drift against files sync has not written yet.
