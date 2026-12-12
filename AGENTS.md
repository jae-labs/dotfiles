# AGENTS.md

## Overview

Personal macOS/Unix dotfiles repository for `jae-labs`, managing shell configuration (`.zshrc`, `.aliases.d/`, `.config/`, `.tmux.conf`, `.gitconfig`, `.claude/`, `bootstrap/`, and `tests/`).

## Commands

```bash
lefthook run pre-commit      # Run local secrets scan (.lefthook.yml)
```

## Repo-Specific Notes

- `.lefthook.yml` is intentionally dot-prefixed because it is symlinked to `~/.lefthook.yml`.
- Shared Claude settings under `.claude/` are tracked intentionally; local overrides (`/.claude/settings.local.json`) and compiled hooks (`.claude/hooks/meeting-detect`) remain ignored in `.gitignore`.
- Never commit private SSH keys, tokens, `.env` files, or machine-specific secrets.

## Testing

Follow the [JAE Labs testing guidelines](https://github.com/jae-labs/.github/blob/main/AGENTS.md#testing).

- Run `make ci` for shell syntax checks and Python unit tests.

## Engineering Principles & Org Standards

Follow the shared JAE Labs [engineering principles](https://github.com/jae-labs/.github/blob/main/AGENTS.md#engineering-principles), [CI and security](https://github.com/jae-labs/.github/blob/main/AGENTS.md#ci-and-security), [dependencies and releases](https://github.com/jae-labs/.github/blob/main/AGENTS.md#dependencies-and-releases), and [pull request rules](https://github.com/jae-labs/.github/blob/main/AGENTS.md#pull-requests).
