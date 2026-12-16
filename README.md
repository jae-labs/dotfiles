# Dotfiles

<p align="center">
<a href="https://github.com/jae-labs/dotfiles/actions/workflows/ci.yml"><img src="https://github.com/jae-labs/dotfiles/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
<a href="LICENSE"><img src="https://img.shields.io/github/license/jae-labs/dotfiles" alt="License"></a>
<a href="https://github.com/jae-labs/dotfiles/issues"><img src="https://img.shields.io/github/issues/jae-labs/dotfiles" alt="GitHub issues"></a>
<a href="https://github.com/jae-labs/dotfiles/stargazers"><img src="https://img.shields.io/github/stars/jae-labs/dotfiles" alt="GitHub stars"></a>
<a href="https://github.com/jae-labs/dotfiles/network"><img src="https://img.shields.io/github/forks/jae-labs/dotfiles" alt="GitHub forks"></a>
<a href="https://buymeacoffee.com/luiz1361"><img src="https://img.shields.io/badge/Buy%20Me%20A%20Coffee-donate-orange.svg?logo=buymeacoffee" alt="Buy Me A Coffee"></a>
</p>

My personal dotfiles configuration for macOS.

## Disclaimer

> **Use at your own risk!**

These dotfiles are tailored to my specific workflow and preferences. While you are free to clone, fork, use, and modify them as you see fit, I strongly recommend that you **do not** blindly apply these settings.

Instead:
1.  Fork this repository.
2.  Review the code and configurations.
3.  Cherry-pick the parts that are useful to you.
4.  Remove what you don't need or understand.

Most configurations include comments explaining their purpose and default values.

## Philosophy

The goal of this repository is to create a **lean, efficient, and modern** development environment.

-   **Not a Rice**: This is not intended to be a "rice" or a theme pack. It focuses on functionality and speed over flashy aesthetics.
-   **Modern Tools**: Utilizes modern replacements for legacy tools where appropriate (e.g., `eza`, `bat`, `fd`, `ripgrep`, `starship`, `neovim`, `zoxide`, `delta`, ...).

## Stack

- **Shell & Terminal:** Zsh, Bash, Tmux, Starship, Neovim
- **Provisioning:** Homebrew, `mise`, GitHub CLI extensions, shell bootstrap scripts
- **Testing:** Python `unittest`, Zsh/Bash syntax checks

## Quick Start

This is the bootstrap command I run on a new laptop:

```bash
./bootstrap/main.sh install
```

## Project Structure

```text
.zshrc              primary Zsh shell configuration
.aliases.d/         modular shell alias definitions
.config/            application and CLI tool configurations
.tmux.conf          Tmux configuration and local overrides
.gitconfig          Git defaults and commit message template
.claude/            shared Claude Code configuration and hooks
bootstrap/          ordered macOS bootstrap scripts (Homebrew, mise, symlinks, backup/restore)
tests/              Python unit tests for bootstrap and shell helpers
```

## Feedback

If you have feedback, suggestions, or improvements, please feel free to open an issue or reach out.

## Local checks

With Bash, Zsh and Python 3 installed, run `make ci`. Use `make lint` for syntax checks or `make test` for the Python suite.

## Contributing

See [CONTRIBUTING.md](https://github.com/jae-labs/dotfiles?tab=contributing-ov-file).

## License

See [LICENSE](LICENSE).

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=jae-labs/dotfiles&type=date&legend=top-left)](https://www.star-history.com/#jae-labs/dotfiles&type=date&legend=top-left)
