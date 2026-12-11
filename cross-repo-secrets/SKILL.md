---
name: cross-repo-secrets
description: The standard for storing and loading API keys and tokens on this machine with fnox (age-encrypted, global ~/.config/fnox/config.toml). Use whenever a task needs an API key, token or credential (ElevenLabs, Firecrawl, OpenRouter, Context7, a new SaaS key), when a key is "missing" or "not set", when someone asks where a key lives or how to add, move, rotate or share one between repositories, or when you are tempted to read a key from another project's .env, mise.local.toml or an old session log. Also use before writing a script, skill or MCP config that reads a secret.
---

# Cross-repo secrets (fnox)

API keys live in one place: **global fnox**, `~/.config/fnox/config.toml`. Every value
there is age ciphertext, and the private key is `~/.config/fnox/age.txt`. In zsh,
`eval "$(fnox activate zsh)"` (in `~/.zshrc`) decrypts the keys and exports them to every
interactive shell started after setup, and to whatever that shell launches. A process
started any other way may not have them: an agent session that was already running, or
anything started by launchd, cron, the T3 service or a GUI app. Its environment stays
whatever it was at launch.
fnox and age are installed by mise from the toolchain repo
(`~/Documents/Coding/toolchain/dotfiles/mise/config.toml`).

Why: before this, one key sat in one project's `mise.local.toml` and other repos had to
reach into that project to use it. Another six keys sat in a plaintext `.envrc`. Keeping
one home means any repo, script or agent finds a key the same way, and nothing on disk
is plaintext.

## Decide where a key goes

| The key is used by… | Store it in | Command |
|---|---|---|
| More than one repo, or by agents or tools in general (the default) | global fnox | `fnox set --global KEY` |
| Exactly one repo, and you never want other repos to receive it | that repo's `fnox.toml` (the ciphertext is safe to commit) | `cd repo && fnox init --skip-wizard`, then `fnox set KEY --provider age` |
| One repo, but it differs per environment | a profile in that repo's `fnox.toml` | `fnox set KEY --profile staging --provider age` |

Project or prod secrets (for example `DATABASE_URL`) live in Infisical and are injected
with `infisical run`, not copied into fnox; follow the `infisical-run` skill.

If you aren't sure, choose global. Moving a key from global into a project later is
cheap. A project key that every repo copies is what this convention replaces. A
project `fnox.toml` uses the global `[providers.age]` unless it declares its own. If it
does, that declaration replaces the global one entirely and must repeat the recipient.
Before writing a project key, run `fnox config-files` to check which file the key will
land in. A stray `fnox.toml` in a parent folder would capture it.

Name keys by provider (`OPENROUTER_API_KEY`, `ELEVENLABS_API_KEY`), which is the name
their own SDKs read. When a client reads a generic name instead (for example the OpenAI
SDK pointed at OpenRouter reads `OPENAI_API_KEY`), pass the provider-named key in
explicitly. Don't store a second copy under the generic name. Add a description with
`-d "what it's for"` so `fnox list` stays readable.

## Use a key

- **First check the environment**: `test -n "$KEY"`. If the key is set, use it. If it's
  empty (this agent may have started before the key was added, or outside a terminal),
  use `fnox exec` as below. `exec zsh` can't fix an agent that's already running.
- **Scripts, skills and non-interactive contexts**: wrap the command so the key reaches
  only that process, and fails loudly if it's missing:
  ```sh
  fnox exec --only ELEVENLABS_API_KEY --if-missing error -- python3 vo.py
  ```
  For a skill script, ship a small `with-key.sh` that uses `$KEY` when it's set and
  otherwise does `exec fnox exec --only KEY --if-missing error -- "$@"`.
  `social-video-ad/scripts/with-key.sh` is the reference version.
- **cron, launchd and other minimal environments**: mise shims aren't on PATH there, and
  nothing prompts. Call fnox by its full path, with `--non-interactive`:
  `~/.local/share/mise/shims/fnox exec --non-interactive --only KEY --if-missing error -- /full/path/cmd`.
  On macOS, cron may also need Full Disk Access to read scripts under `~/Documents`.
- **A repo's own scripts**: commit a small wrapper or mise task
  (`run = "fnox exec --only KEY -- python3 main.py"`). The code reads `os.environ["KEY"]`.
  Don't add a `.env` or `load_dotenv()` for keys that live in fnox. A `.env.example` that
  lists names only is fine.
- **Config files** (`.mcp.json`, opencode, codex): reference the variable, such as
  `${KEY}`, `{env:KEY}` or `env_vars = ["KEY"]`. Never paste the value.

If a key seems to be missing, run `fnox list` (names only) and `fnox check --all`. A shell
that was opened before the key was added needs `exec zsh` or a new terminal. Don't go
looking in other projects' `.env` or `mise.local.toml` files or in old session logs. If
the key isn't in fnox, ask the person to add it.

## Add or rotate a key

When the person has the value, they run this themselves in a terminal, because only the
hidden prompt keeps the value out of chat, argv and shell history:

```sh
fnox set --global KEY -d "what it's for"   # hidden prompt; also rotates an existing key
exec zsh                                    # reload, or open a new terminal
```

Use a real terminal window. fnox shows the hidden prompt only on a TTY, and otherwise
reads stdin, so an agent's `!` passthrough may store an empty value. Afterwards, confirm
the key is set: `fnox exec --only KEY -- sh -c 'test -n "$KEY" && echo set'`. Don't ask
the person to paste a key into chat. If they paste one anyway, treat it as leaked: have
them issue a new key and store that one.

**Migrating a key that already sits in a file** (a project `.env`, `mise.local.toml` or
`.envrc`): pipe the value from its source straight into fnox, so it never reaches the
transcript:

```sh
(cd /path/to/project && mise exec -- sh -c 'printf %s "$KEY"') | fnox set --global KEY
```

Then prove that the value round-trips by comparing hashes, not values. After that,
remove the old copy and record where the key moved.

```sh
a=$(cd /path/to/project && mise exec -- sh -c 'printf %s "$KEY"' | shasum -a 256)
b=$(fnox exec --only KEY -- sh -c 'printf %s "$KEY"' | shasum -a 256)
[ "$a" = "$b" ] && echo match
```

## Never print a secret

Most leaks are accidents during inspection. Before any command touches a file or command
that might hold a value, make sure nothing it outputs includes that value:

- Don't `cat`, `sed`, `grep` or `head` a file that holds secrets, even with a
  redaction regex. Formats vary (`KEY = "…"`, `KEY = { value = "…" }`, `export KEY=…`)
  and a regex that misses one prints the key in full (this happened during the migration).
  To see what's in a file, list only the key names with a parser that drops values, or
  use `fnox list`, which shows names and shortened ciphertext, never plaintext.
- Don't use `fnox get`, `fnox export`, `fnox env --json` or `fnox list --values` in an
  agent session. They print plaintext. `fnox env --json --describe` and `fnox check`
  are value-free.
- To verify a key, test that it's present (`test -n "$KEY"`), compare hashes, or make
  an authenticated request and check the HTTP status (ElevenLabs: `GET /v1/user/subscription`,
  where 200 means it works). A key with limited permissions can get 401 on an admin
  endpoint even though it works for the requests it's meant for.
- If a value does get printed, say so plainly, then ask the person to rotate the key
  (`fnox set --global KEY` with a new value from the provider's dashboard).

## Machine setup and recovery

- Every value depends on `~/.config/fnox/age.txt`. Back it up in a password manager.
  If it's lost, all keys must be issued again.
- New machine: run `mise install` from the toolchain repo, restore `age.txt` (chmod 600),
  copy `~/.config/fnox/config.toml`, keep the `fnox activate zsh` line in `~/.zshrc`
  after `mise activate`, then run `fnox check --all`.
- `fnox doctor` diagnoses config, provider and profile problems without resolving values.

## Reference

- Full playbook (why, decision table, onboarding a new key): Notion, "Cross-repo API keys
  (fnox)" in the Playbooks.
- fnox's own skill: `~/.local/share/mise/installs/fnox/*/.mise-packslip/repo/skills/fnox/SKILL.md`.
- Docs: https://fnox.jdx.dev (the age provider, shell integration, configuration).
