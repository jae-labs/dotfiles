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

## Quick Start

This is the bootstrap command I run on a new laptop:

```bash
./bootstrap/main.sh install
```

The symlink installer checks that all required sources exist before creating or replacing any links in your home directory.

The backup step replaces its saved macOS app inventory only after it has enumerated the apps and read their metadata successfully. If an inventory already exists, it must be a regular file, not a symlink.

Before copying any files, the restore step stops if a required destination folder is blocked by a non-directory path.

The Homebrew and Mise setup helpers show usage without installing either tool. Dependency setup runs only for an explicit supported action. Homebrew install and upgrade also check for the Brewfile before setting up Homebrew.

The GitHub CLI extension installer reads the last list entry even if the file has no newline at the end.

## Feedback

If you have feedback, suggestions, or improvements, please feel free to open an issue or reach out.

## Contributing

See [CONTRIBUTING.md](https://github.com/jae-labs/dotfiles?tab=contributing-ov-file).

## License

See [LICENSE](LICENSE).

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=jae-labs/dotfiles&type=date&legend=top-left)](https://www.star-history.com/#jae-labs/dotfiles&type=date&legend=top-left)
