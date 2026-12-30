# agy in the terminal

agy is the Antigravity CLI. These notes cover version 1.6.5, installed at `~/.local/bin/agy`, checked 2026-12-30.

Source: agy's built-in help, except where marked **tested**. Slash commands inside an interactive session are not covered, because the terminal help doesn't list them.

## Start a session

| Command | Does |
|---|---|
| `agy` | Interactive session |
| `agy -i "prompt"` | Interactive, starting with a prompt (`--prompt-interactive`) |
| `agy -p "prompt"` | One answer, then exits (`--print`, `--prompt`) |
| `agy -c` | Continue the latest conversation (`--continue`) |
| `agy -r <id>` | Resume a conversation by ID (`--resume`, `--conversation`) |
| `agy --hub` | Web UI on a local port instead of the terminal UI; default 4400, change with `--hub-port` |

## Flags

### Model and agent

| Flag | Does |
|---|---|
| `--model <id>` | Model for this session |
| `--effort <level>` | `none`, `low`, `medium`, `high`, `xhigh`, `max` |
| `--agent <name>` | Agent for this session |
| `--remote-agent` | Run conversations using remote agents; `--project` then names a remote project |

### Permissions

| Flag | Does |
|---|---|
| `--mode <mode>` | `accept-edits`, `auto`, `plan` |
| `--sandbox` | Sandbox with terminal restrictions |
| `--dangerously-skip-permissions` | Approves every tool request without asking |

### Workspace and settings

| Flag | Does |
|---|---|
| `--add-dir <path>` | Add a directory to the workspace; repeatable |
| `--project <id or name>` | Use a project |
| `--new-project` | Create a project for this session |
| `--settings <json or file>` | Settings for this session only, never saved |
| `--log-file <path>` | Override the log file path |

### Scripting with `-p`

| Flag | Does |
|---|---|
| `--output-format <format>` | `text` (default), `json`, `stream-json` |
| `--input-format <format>` | `text` (default), `stream-json`: one NDJSON message per line on stdin, one turn each; requires `--output-format stream-json` |
| `--json-schema <schema or file>` | Enforce structured output |
| `--print-timeout <duration>` | Time limit; default `0s` waits until the turn completes |
| `--disable-slash-commands` | Don't expand slash commands and skills |

### Server and remote

| Flag | Does |
|---|---|
| `--server` | Attach to a running shared server; fails if there is none |
| `--no-server` | Use an embedded server instead of the shared one |
| `--remote-control` | Create a remote connection at startup |

## Subcommands

| Command | Does |
|---|---|
| `agy help <command>` | Help for a subcommand |
| `agy agents` | List agents (same as `agy agent`) |
| `agy agentview [search]` | All conversations; `--needs-you` shows only those waiting on you |
| `agy models` | List models |
| `agy usage` | Account quota; `--json` for JSON |
| `agy login` | Sign in; `--status` checks, `--no-browser` prints a URL instead |
| `agy logout` | Sign out and clear saved credentials |
| `agy update` | Update the CLI |
| `agy changelog` | Release notes |
| `agy install` | Set up PATH and shell; `--dir`, `--skip-path`, `--skip-aliases` |
| `agy acp` | Agent Client Protocol server over stdio |
| `agy mic-serve` | Share this machine's microphone with a CLI on another host; default `127.0.0.1:4713`, change with `--addr` |

### Conversations

| Command | Does |
|---|---|
| `agy conversations list` | Saved conversations and disk usage; `--limit N` (default 20, 0 for all), `--sort size\|age` |
| `agy conversations clean [id...]` | **Deletes** conversations; `--older-than 30d`, `--min-size 50MB`, `--keep-recent N` |
| `agy conversations compact [id...]` | Shrinks idle conversations and keeps backups; `--undo` restores, `--delete-backups` removes the backups |

`clean` and `compact` both take `--dry-run` (preview) and `-y` (skip the confirmation).

### MCP servers

| Command | Does |
|---|---|
| `agy mcp list` | List servers |
| `agy mcp add [flags] <name> <command or URL> [args...]` | Add or update a server |
| `agy mcp remove <name>` | Remove |
| `agy mcp enable <name>` / `agy mcp disable <name>` | Turn on or off |

Flags for `add`: `-e KEY=value`, `-H "Key: Value"`, `-t stdio|http`.

- Flags must come before `<name>`.
- http/https URLs are detected automatically.
- Put `--` before a command or arguments that begin with `-`.

```bash
agy mcp add fs npx -y @modelcontextprotocol/server-filesystem /work
```

### Plugins

`agy plugins` is an alias for `agy plugin`.

| Command | Does |
|---|---|
| `agy plugin list [--json]` | List installed plugins |
| `agy plugin import [source]` | Import plugins from `gemini` or `claude` |
| `agy plugin install <plugin[@marketplace]>` | Install |
| `agy plugin uninstall <name>` | Uninstall |
| `agy plugin enable <name>` / `agy plugin disable <name>` | Turn on or off |
| `agy plugin validate [target]` | Check a plugin without installing it; `--strict` also fails on warnings |

### Remote Control

| Command | Does |
|---|---|
| `agy remote-control start` | Register and start the daemon; it starts at boot unless you pass `--session`; `--name` sets the machine's name |
| `agy remote-control status` | Show status |
| `agy remote-control stop` | Stop and unregister |
| `agy remote-control pair` / `unpair` | Pair or unpair a device (Business) |

### Shared server

It keeps conversations and Agent View alive across terminal sessions.

| Command | Does |
|---|---|
| `agy server start` / `stop` / `status` | Control the background server |
| `agy server restart` | Restart; `--wait` waits for active conversations, `--force` doesn't |
| `agy server run` | Run in the foreground |

Global flags such as `--add-dir` go before `server`.

## Models

**Tested** with `agy models` on 2026-12-30. The list may differ by account and over time.

| Model | ID | Levels |
|---|---|---|
| Gemini Neon | `gemini-4-neon-<level>` | low, medium, high, xhigh |
| Gemini Carbon | `gemini-4-carbon-<level>` | low, medium, high |
| Gemini Helium | `gemini-helium-<level>` | low, medium, high, xhigh |
| Gemini Hydrogen | `gemini-4-hydrogen-<level>` | low, medium, high, xhigh |
| Orchestrator (Neon) | `gemini-pro-orchestrator-neon` | – |
| Orchestrator (Carbon) | `gemini-pro-orchestrator` | – |
| Claude Opus 5.5 | `claude-opus-5-5-<level>` | low, medium, high |
| Claude Sonnet 5.5 | `claude-sonnet-5-5-<level>` | low, medium, high |

## Using agy from Claude Code

**Tested:** Claude Code ran this in the app's Terminal panel, and agy answered `OK`:

```bash
agy -p "Reply with only the word OK" --mode plan
```

`agy login --status` also confirmed that the account is signed in. File edits through agy have not been tested.

Example with a chosen model and JSON output (not tested):

```bash
agy -p "Summarize this project" --mode plan --model gemini-4-neon-high --output-format json
```

When looping over two-word subcommands in zsh, don't write `agy $c`: zsh passes `mcp add` as a single argument, and agy printed its top-level help instead. Use `agy ${=c}`.
