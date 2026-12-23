#!/bin/sh
# git-ssh-sign: Wrapper script for Git SSH commit signing.
# Prefer the configured SSH agent when it exposes the requested signing key.
# Otherwise, try the 1Password agent, a local Bitwarden agent, then the
# installed 1Password signer.

OP_SSH_SIGN="/Applications/1Password.app/Contents/MacOS/op-ssh-sign"
ONEPASSWORD_SOCK="$HOME/Library/Group Containers/2BUA8C4S2C.com.1password/t/agent.sock"
BITWARDEN_SOCK="$HOME/.bitwarden-ssh-agent.sock"
BITWARDEN_STORE_SOCK="$HOME/Library/Containers/com.bitwarden.desktop/Data/.bitwarden-ssh-agent.sock"

key_file=
signing=
previous=
for arg do
    if [ "$previous" = "-f" ]; then
        key_file=$arg
    fi
    if [ "$previous" = "-Y" ] && [ "$arg" = "sign" ]; then
        signing=1
    fi
    previous=$arg
done

# Public-key signing requires the corresponding private key in an agent.
# Leave private-key files and other ssh-keygen operations unchanged.
if [ -n "$signing" ] && [ -n "$key_file" ] && [ -r "$key_file" ]; then
    read -r key_type key_data _ < "$key_file"
    case "$key_type" in
        ssh-*|ecdsa-*|sk-*)
            if [ -n "$key_data" ]; then
                agent_has_key() {
                    SSH_AUTH_SOCK="$1" ssh-add -L 2>/dev/null |
                        awk -v type="$key_type" -v key="$key_data" \
                            '$1 == type && $2 == key { found = 1 } END { exit !found }'
                }

                if [ -n "${SSH_AUTH_SOCK:-}" ] && agent_has_key "$SSH_AUTH_SOCK"; then
                    exec ssh-keygen "$@"
                fi
                # Preserve the existing 1Password preference when no agent is set.
                if [ -z "${SSH_AUTH_SOCK:-}" ] && [ -x "$OP_SSH_SIGN" ]; then
                    exec "$OP_SSH_SIGN" "$@"
                fi
                for socket in "$ONEPASSWORD_SOCK" "$BITWARDEN_SOCK" "$BITWARDEN_STORE_SOCK"; do
                    if [ -S "$socket" ] && agent_has_key "$socket"; then
                        SSH_AUTH_SOCK="$socket"
                        export SSH_AUTH_SOCK
                        exec ssh-keygen "$@"
                    fi
                done
                # op-ssh-sign talks to 1Password directly, e.g. when its agent socket is off.
                if [ -x "$OP_SSH_SIGN" ]; then
                    exec "$OP_SSH_SIGN" "$@"
                fi
                echo "git-ssh-sign: no configured SSH agent, 1Password agent or Bitwarden agent exposes the requested signing key" >&2
                exit 1
            fi
            ;;
    esac
fi

if [ -n "${SSH_AUTH_SOCK:-}" ]; then
    exec ssh-keygen "$@"
elif [ -x "$OP_SSH_SIGN" ]; then
    exec "$OP_SSH_SIGN" "$@"
elif [ -S "$BITWARDEN_SOCK" ]; then
    SSH_AUTH_SOCK="$BITWARDEN_SOCK"
    export SSH_AUTH_SOCK
elif [ -S "$BITWARDEN_STORE_SOCK" ]; then
    SSH_AUTH_SOCK="$BITWARDEN_STORE_SOCK"
    export SSH_AUTH_SOCK
fi

exec ssh-keygen "$@"
