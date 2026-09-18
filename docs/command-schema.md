# Command schema

Every command this package expects you to run, in the order you need them.

## Renderer

| Command | Effect |
| --- | --- |
| `python3 build.py build` | Render both editions plus `docs/capabilities.md` into their output paths. Removes generated files whose role was deleted. |
| `python3 build.py doctor` | Exit 1 if any generated file is missing or stale, or if a role references a skill with no `SKILL.md`. Exit 0 and print a one-line summary otherwise. |
| `python3 build.py install <target>` | Run `doctor`, then copy the Claude Code edition to `<target>/.claude/agents/` and skills to `<target>/.claude/skills/`. |
| `python3 build.py install <target> --managed` | The same, plus `managed-agents/agents/` for `ant apply`. |

`install` overwrites files at those paths. It never touches `CLAUDE.md`, `AGENTS.md`,
or anything else in the target repository.

## Claude Code

Install the CLI (macOS, Linux, WSL):

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude --version
```

Windows PowerShell uses `irm https://claude.ai/install.ps1 | iex`; Homebrew and WinGet
are also supported. On WSL, install inside the WSL distribution, not on the Windows
side.

Launch in a project — the working directory *is* the scope, there is nothing else to
point at:

```bash
cd ~/dev/my-project
claude
```

| Command | Effect |
| --- | --- |
| `claude` | Interactive session in the current directory. |
| `claude "task"` | Interactive session seeded with a prompt. |
| `claude -p "query"` | One-off query, then exit. |
| `claude -c` | Continue the most recent conversation in this directory. |
| `claude -r` | Resume a previous conversation. |

Subagents in `.claude/agents/` are selected by Claude from their `description`. Name one
explicitly to force it. Skills in `.claude/skills/` work the same way, and `/` lists both.

## Managed Agents (`ant`)

Install the CLI. Requires 1.30.0 or later for `ant apply`:

```bash
brew install anthropics/tap/ant               # macOS, Linux, WSL
go install github.com/anthropics/anthropic-cli/cmd/ant@latest   # any platform, Go 1.22+
ant auth login
```

### Apply the team

```bash
python3 build.py install ~/dev/my-project --managed
cd ~/dev/my-project
ant apply managed-agents/agents/coordinator.md
```

Apply only the coordinator. Its roster entries are relative paths, so `ant apply`
creates the seven specialists first and rewrites each path to a pinned
`{type: agent, id, version}` reference. Re-apply the coordinator whenever a specialist
changes, or the roster stays pinned to the old version.

`ant apply` prints a plan and waits for `y`, then writes `claude-lock.json` mapping each
file to its resource ID. Commit that file — without it, the next apply creates
duplicates instead of updating.

### Environment

```yaml
# environments/engineering.yaml
name: engineering
config:
  type: cloud
  networking:
    type: unrestricted
```

```bash
ant apply environments/engineering.yaml
ant beta:environments list
```

Prefer `networking: {type: limited, allowed_hosts: [...]}` in production.

### Session with a repository mounted

```bash
ant beta:sessions create <<YAML
agent: $AGENT_ID
environment_id: $ENV_ID
resources:
  - type: github_repository
    url: https://github.com/YOUR_ORG/YOUR_REPO
    authorization_token: $GH_TOKEN
    checkout:
      type: branch
      name: main
initial_events:
  - type: user.message
    content:
      - type: text
        text: >
          Assess this repository for release readiness. You may edit and execute
          local checks. First map the codebase, delegate independent architecture,
          security, testing, and performance work where relevant, implement
          necessary fixes, then obtain an independent release decision.
          Do not mutate external systems.
YAML
```

| Field | Notes |
| --- | --- |
| `url` | `https://github.com/<owner>/<repo>` — no `.git` suffix, no SSH form. |
| `authorization_token` | GitHub PAT. `repo` scope for private, `public_repo` for public. Not echoed back. |
| `mount_path` | Optional. Defaults to `/workspace/<repo-name>`. |
| `checkout` | Optional branch or commit. |

Continue an existing session:

```bash
ant beta:sessions:events send --session-id "$SESSION_ID" <<'YAML'
events:
  - type: user.message
    content:
      - type: text
        text: Show me the diff so far.
YAML
```

Give the coordinator an outcome, not a role description, and always state whether
production systems, destructive tests, paid resources, external mutations, and
sensitive data are in scope.
