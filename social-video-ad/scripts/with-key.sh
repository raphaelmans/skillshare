#!/bin/sh
# Run a command with ELEVENLABS_API_KEY set, without printing the key.
# Uses the key already in the environment, else reads it from a mise project
# (ELEVENLABS_MISE_DIR, default: the project that holds it in mise.local.toml).
if [ -z "$ELEVENLABS_API_KEY" ]; then
  DIR="${ELEVENLABS_MISE_DIR:-$HOME/Documents/Coding/startups/cravingsph}"
  ELEVENLABS_API_KEY="$(cd "$DIR" 2>/dev/null && mise exec -- printenv ELEVENLABS_API_KEY 2>/dev/null)"
  [ -n "$ELEVENLABS_API_KEY" ] || { echo "with-key: no ELEVENLABS_API_KEY in env or in mise at $DIR" >&2; exit 1; }
  export ELEVENLABS_API_KEY
fi
exec "$@"
