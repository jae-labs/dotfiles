# Bitwarden alias for loading secrets into the environment
bw_load_secrets() {
  local item key

  BW_SESSION_FILE="$HOME/.bw-session"

  if [[ -f "$BW_SESSION_FILE" ]]; then
    export BW_SESSION=$(cat "$BW_SESSION_FILE")
  fi

  # Trigger a sync to ensure we have the latest secrets
  bw sync
  item=$(bw get item "ENV_VARS")

  # read keys from .env, ignore comments/empty lines
  while IFS='=' read -r key _; do
    [[ -z "$key" || "$key" == \#* ]] && continue
    export "$key"=$(echo "$item" | jq -r ".fields[] | select(.name==\"$key\") | .value")
  done < ~/.bw.env
}

# Unlock Bitwarden and save session to file
bw_unlock() {
  export BW_SESSION=$(bw unlock --raw)
  echo "$BW_SESSION" > "$BW_SESSION_FILE"
  chmod 600 "$BW_SESSION_FILE"
}

# Prefer the 1Password SSH agent; it holds the git signing key. Bitwarden is the fallback.
if [[ -S "$HOME/Library/Group Containers/2BUA8C4S2C.com.1password/t/agent.sock" ]]; then
  export SSH_AUTH_SOCK="$HOME/Library/Group Containers/2BUA8C4S2C.com.1password/t/agent.sock"
else
  export SSH_AUTH_SOCK="$HOME/.bitwarden-ssh-agent.sock"
fi
