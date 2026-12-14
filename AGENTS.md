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

- Run `make ci` for shell syntax checks and Python unit tests.

## Org Standards

Follow the shared [JAE Labs engineering standards](https://github.com/jae-labs/.github/blob/main/AGENTS.md).
