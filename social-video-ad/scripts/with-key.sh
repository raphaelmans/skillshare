#!/bin/sh
# Run a command with ELEVENLABS_API_KEY set, without printing the key.
# Uses the key already in the environment (the fnox shell hook exports it),
# else asks global fnox for it. See the cross-repo-secrets skill.
if [ -n "$ELEVENLABS_API_KEY" ]; then exec "$@"; fi
FNOX="$(command -v fnox 2>/dev/null || echo "$HOME/.local/share/mise/shims/fnox")"
[ -x "$FNOX" ] || { echo "with-key: fnox not found; install it with mise (see cross-repo-secrets)" >&2; exit 1; }
exec "$FNOX" exec --non-interactive --only ELEVENLABS_API_KEY --if-missing error -- "$@"
