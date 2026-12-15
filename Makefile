.PHONY: ci lint test

ci: lint test

lint:
	@command -v zsh >/dev/null || { echo "Install zsh before running make lint." >&2; exit 1; }
	bash -o pipefail -c 'git ls-files -z "*.zsh" ".zshrc" | xargs -0 -r -n1 zsh -n'
	bash -o pipefail -c 'git ls-files -z "*.sh" | xargs -0 -r -n1 bash -n'

test:
	python3 -m unittest discover -s tests -v
