#!/usr/bin/env bash

# Bootstrap Backup Setup
# Manages macOS application backups and mackup configuration

set -euo pipefail

SCRIPT_DIR="$(dirname "$0")"
DATA_DIR="data"
APPS_FILE="$SCRIPT_DIR/$DATA_DIR/macos-apps.yaml"

print_help() {
  cat <<EOF
Usage: $(basename "$0") <command>

Commands:
  backup    Backup list of /Applications into macos-apps.yaml and run mackup
  help      Show this help message
EOF
}

backup() (
  if [ -L "$APPS_FILE" ]; then
    printf 'Error: Cannot write app inventory: %s is a symlink.\n' "$APPS_FILE" >&2
    return 1
  fi
  if [ -e "$APPS_FILE" ] && [ ! -f "$APPS_FILE" ]; then
    printf 'Error: Cannot write app inventory: %s is not a regular file.\n' "$APPS_FILE" >&2
    return 1
  fi

  local staged_dir staged_file
  staged_dir=$(mktemp -d "$SCRIPT_DIR/$DATA_DIR/.macos-apps.XXXXXX")
  staged_file="$staged_dir/macos-apps.yaml"
  trap 'rm -f -- "$staged_file"; rmdir -- "$staged_dir"' EXIT
  if [ -e "$APPS_FILE" ]; then
    cp -p "$APPS_FILE" "$staged_file"
  fi

  {
    echo "apps:"
    find /Applications -maxdepth 2 -name "*.app" -prune | while read appPath; do
      appName=$(basename "$appPath" .app)
      copyright=$(mdls -name kMDItemCopyright -raw "$appPath")
      [ "$copyright" == "(null)" ] && copyright="Unknown"
      echo "  - name: \"$appName\""
      echo "    copyright: \"$copyright\""
    done
  } >"$staged_file"

  mv "$staged_file" "$APPS_FILE"
  echo "Backed up app list to $APPS_FILE"
  echo "Running mackup to backup app settings..."
  mackup backup --force
)

# Check if command argument is provided
if [ $# -eq 0 ]; then
  print_help
  exit 0
fi

case "$1" in
backup)
  backup
  ;;
help | --help | -h)
  print_help
  ;;
*)
  echo "Unknown command: $1" >&2
  print_help
  exit 1
  ;;
esac
