.PHONY: ci

ci:
	@command -v zsh >/dev/null 2>&1 || (sudo apt-get update && sudo apt-get install -y zsh)
	git ls-files -z '*.zsh' '.zshrc' | xargs -0 -r -n1 zsh -n
	git ls-files -z '*.sh' | xargs -0 -r -n1 bash -n
	python3 -m unittest discover -s tests -v
