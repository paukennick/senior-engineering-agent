# Changelog

## 0.1.0

Initial release.

- Canonical role definitions in `roles/` for a coordinator and seven specialists:
  architecture, security, adversarial testing, performance, implementation,
  infrastructure, release validation.
- `build.py` renders the Claude Code and Anthropic Managed Agents editions from one
  source, with `build`, `doctor`, and `install` subcommands and no third-party
  dependencies.
- Four shared skills: `codebase-discovery`, `adversarial-validation`,
  `performance-proof`, `release-readiness`. Copied, never generated.
- `docs/capabilities.md` generated from the roles so the authorization matrix cannot
  drift from what the tool lists actually permit.
- CI verifies that committed output matches a fresh render.
