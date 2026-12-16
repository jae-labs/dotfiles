.DEFAULT_GOAL := help

.PHONY: help ci lint test

help: ## Show available targets.
	@awk 'BEGIN {FS = ":.*##[[:space:]]*"} /^[a-zA-Z0-9_-]+:.*##/ {printf "  %-16s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

ci: lint test ## Run shell syntax checks and unit tests.

lint: ## Check Zsh and Bash script syntax.
	@command -v zsh >/dev/null || { echo "Install zsh before running make lint." >&2; exit 1; }
	bash -o pipefail -c 'git ls-files -z "*.zsh" ".zshrc" | xargs -0 -r -n1 zsh -n'
	bash -o pipefail -c 'git ls-files -z "*.sh" | xargs -0 -r -n1 bash -n'

test: ## Run Python unit tests.
	python3 -m unittest discover -s tests -v
