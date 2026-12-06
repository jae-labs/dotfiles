#!/usr/bin/env bash
# The organization action does not yet support Rust. Use the same pinned CLI,
# query suite and comparator; do not upload either revision's database or SARIF.
set -euo pipefail
LANGUAGE=rust
umask 077
scan_dir=$(mktemp -d "$RUNNER_TEMP/codeql-delta.XXXXXX")
trap 'rm -rf -- "$scan_dir"' EXIT
archive="$scan_dir/bundle.tar.zst"
curl -fsSL --retry 2 --max-time 180 \
  -o "$archive" https://github.com/github/codeql-action/releases/download/codeql-bundle-v2.27.6/codeql-bundle-linux64.tar.zst
printf '%s  %s\n' ebdb5704296af9751b378a03b24fe1f7ede5727455905bb64a9a82939beb1b4b "$archive" | sha256sum --check --status
tar --zstd -xf "$archive" -C "$scan_dir"
cli="$scan_dir/codeql/codeql"
for side in base candidate; do
  src="$GITHUB_WORKSPACE/codeql-$side"
  # This is an editor syntax fixture, not a Cargo application. Supply only
  # rust-analyzer project metadata in the temporary checkout for extraction.
  # Never silently synthesize a project for unfamiliar source layouts.
  git -C "$src" ls-files -z -- '*.rs' > "$scan_dir/rust-files"
  mapfile -d '' -t files < "$scan_dir/rust-files"
  if [[ ${#files[@]} == 1 && ${files[0]} == .config/nvim/testing/sample.rs && ! -e "$src/rust-project.json" && ! -L "$src/rust-project.json" && ! -e "$src/Cargo.toml" ]]; then
    [[ -f "$src/${files[0]}" && ! -L "$src/${files[0]}" ]]
    printf '%s\n' '{"crates":[{"root_module":".config/nvim/testing/sample.rs","edition":"2021","deps":[]}]}' > "$src/rust-project.json"
  fi
  if ! "$cli" database create "$scan_dir/$side-db" --language="$LANGUAGE" \
      --source-root="$GITHUB_WORKSPACE/codeql-$side" --threads=2 --build-mode=none > "$scan_dir/create.log" 2>&1 ||
     ! "$cli" database analyze "$scan_dir/$side-db" \
      "codeql/$LANGUAGE-queries:codeql-suites/$LANGUAGE-code-scanning.qls" \
      --format=sarifv2.1.0 --output="$scan_dir/$side.sarif" --threads=2 > "$scan_dir/analyze.log" 2>&1; then
    echo "::error::CodeQL analysis did not complete for $side ($LANGUAGE)."
    exit 1
  fi
  # A nominally successful no-code analysis must not satisfy the gate.
  python3 - "$scan_dir/$side-db/src.zip" "$src" <<'PY'
import os
import subprocess
import sys
import zipfile

archive, root = sys.argv[1:]
sources = subprocess.check_output(["git", "-C", root, "ls-files", "-z", "--", "*.rs"])
with zipfile.ZipFile(archive) as indexed:
    paths = {name.lstrip("/") for name in indexed.namelist()}
    for path in sources.split(b"\0"):
        if path and not any(p == os.fsdecode(path) or p.endswith("/" + os.fsdecode(path)) for p in paths):
            sys.exit("Tracked Rust input missing from the CodeQL source archive")
PY
done
node "$GITHUB_WORKSPACE/codeql-policy/.github/actions/codeql-delta/compare-codeql.mjs" "$scan_dir/base.sarif" "$scan_dir/candidate.sarif"
