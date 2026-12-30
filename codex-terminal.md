# codex in the terminal

codex is OpenAI's Codex CLI. These notes cover version 0.180.0, checked 2026-12-30.

Source: codex's built-in help, except where marked **tested**. Slash commands inside an interactive session are not covered, because the terminal help doesn't list them. See also [agy-terminal.md](agy-terminal.md).

## Start a session

| Command | Does |
|---|---|
| `codex` | Interactive session |
| `codex "prompt"` | Interactive, starting with a prompt |
| `codex exec "prompt"` | Runs without interaction, then exits (alias `codex e`) |
| `codex resume --last` | Continue the latest session; without `--last` you get a picker |
| `codex resume <id or name>` | Continue a specific session |
| `codex fork --last` | Branch off a copy of the latest session |
| `codex agents` | Browse and switch sessions |
| `codex --cloud` | Open the session on Codex Cloud; `--env <id>` picks a saved environment |
| `codex app [path]` | Open the desktop app |

`resume` and `fork` show sessions from the current folder only; add `--all` for every folder. `resume --include-non-interactive` also includes `exec` sessions.

## Flags

### Model

| Flag | Does |
|---|---|
| `-m, --model <id>` | Model |
| `--oss` | Use an open-source provider |
| `--local-provider <name>` | `lmstudio` or `ollama` |
| `-p, --profile <name>` | Add `$CODEX_HOME/<name>.config.toml` on top of your config |

`--effort <level>` is listed for `exec` and `review`, but not for plain `codex`.

### Permissions

| Flag | Does |
|---|---|
| `-s, --sandbox <mode>` | `read-only`, `workspace-write`, `danger-full-access` |
| `-a, --ask-for-approval <policy>` | `on-request` (the model decides when to ask) or `never` |
| `--approve-for-me` | Automatic review handles approvals, in the workspace-write sandbox |
| `--dangerously-bypass-approvals-and-sandbox` | No confirmations and no sandbox |
| `--dangerously-bypass-hook-trust` | Run hooks without saved trust |

### Workspace and input

| Flag | Does |
|---|---|
| `-C, --cd <dir>` | Working folder |
| `--add-dir <dir>` | Another writable folder |
| `--worktree` | Run in a new managed Git worktree |
| `-i, --image <file>` | Attach images to the prompt |
| `--search` | Live web search |

### Other

| Flag | Does |
|---|---|
| `--enable` / `--disable <feature>` | Turn a feature on or off; repeatable |
| `--strict-config` | Fail if `config.toml` has unknown fields |
| `--remote <addr>` | Connect to a remote app server |
| `--no-daemon` | Run without the shared background server |
| `--no-alt-screen` | Keep terminal scrollback |
| `-c, --config <key=value>` | Override a config key (deprecated; prefer a flag or `config.toml`) |

## Scripting with `codex exec`

If you leave out the prompt or use `-`, it is read from stdin. If you give a prompt and also pipe stdin, the piped text is appended to it.

| Flag | Does |
|---|---|
| `--skip-git-repo-check` | Allow running outside a Git repository |
| `--json` | Print events as JSONL |
| `-o, --output-last-message <file>` | Save the final answer to a file |
| `--output-schema <file>` | JSON Schema for the final answer |
| `--effort <level>` | Reasoning effort |
| `--verbosity <level>` | `low`, `medium`, `high` |
| `--reasoning-summary <mode>` | `auto`, `concise`, `detailed`, `none` |
| `--web-search <mode>` | `disabled`, `cached`, `indexed`, `live` |
| `--service-tier <tier>` | For example `fast` or `flex` |
| `--subagents` / `--no-subagents` | Turn subagent tools on or off |
| `--read-memories` / `--no-read-memories` | Use or skip saved memories |
| `--ephemeral` | Don't save the session |
| `--ignore-user-config` | Skip `config.toml`; sign-in still works |
| `--ignore-rules` | Skip execpolicy `.rules` files |
| `--trust` | Trust this project **permanently**, including MCP commands outside the sandbox |

`codex exec` also has `resume`, `fork` and `review` subcommands.

## Subcommands

### Code review

| Command | Does |
|---|---|
| `codex review --uncommitted` | Review staged, unstaged and untracked changes |
| `codex review --base <branch>` | Review against a branch |
| `codex review --commit <sha>` | Review one commit |
| `codex review "instructions"` | Custom review instructions |

### Saved sessions

| Command | Does |
|---|---|
| `codex archive <id or name>` / `codex unarchive <id or name>` | Archive or restore |
| `codex delete <id or name>` | **Permanently deletes**; `--force` skips the prompt and needs a UUID |
| `codex queue --thread <id or name> --message "text"` | Queue a message for a session; `--resume` tries to resume it |
| `codex migrate-rollouts` | Report old sessions that can be migrated; `--apply` migrates them |

### Account and maintenance

| Command | Does |
|---|---|
| `codex login` | Sign in; also `--device-auth`, `--with-api-key` (reads the key from stdin) |
| `codex login status` | Show sign-in status |
| `codex logout` | Remove saved credentials |
| `codex update` | Update; may interrupt active work if the background server restarts |
| `codex doctor` | Check install, config, sign-in and runtime; `--summary`, `--json` |
| `codex features list` | List features; `enable` and `disable` write to `config.toml` |
| `codex completion zsh` | Shell completion script |
| `codex debug models` | Model catalog as JSON |
| `codex sandbox <command>` | Run a command in Codex's sandbox; `--log-denials` shows what was blocked |

### MCP servers

`codex mcp list`, `get`, `add`, `remove`, `login`, `logout`

```bash
codex mcp add fs -- npx -y @modelcontextprotocol/server-filesystem /work
```

```bash
codex mcp add api --url https://example.com/mcp
```

`--env KEY=value` works only with local (stdio) servers. `--bearer-token-env-var <VAR>` works only with URL servers.

### Plugins

`codex plugin list`, `add`, `remove`, `marketplace`

### Remote and server (experimental)

| Command | Does |
|---|---|
| `codex remote-control start` / `stop` / `pair` | Remote control; `pair` prints a short-lived code |
| `codex app-server` | App server and related tools |
| `codex exec-server` | Standalone exec server |
| `codex migrate-nfs-db` | Convert SQLite databases stored on NFS |

## Models

**Tested** with `codex debug models` on 2026-12-30. The list may change; entries marked hidden in the catalog are left out.

| ID | Effort levels |
|---|---|
| `gpt-6.3-astra` | low, medium, high, xhigh, max, ultra, persistent |
| `gpt-6.2-astra` | low, medium, high, xhigh, max, ultra |
| `gpt-6.2-sol` | low, medium, high, xhigh, max, ultra |
| `gpt-6.1-terra` | low, medium, high, xhigh, max, ultra |
| `gpt-6.1-sol` | low, medium, high, xhigh, max, ultra |
| `gpt-6-astra` | low, medium, high, xhigh, max, ultra |
| `gpt-6-sol` | low, medium, high, xhigh, max, ultra |
| `gpt-6-luna` | low, medium, high, xhigh, max |
| `gpt-5.6-luna` | low, medium, high, xhigh, max |

The test below ran on `gpt-6.2-sol` with medium effort, with no model chosen.

## Using codex from Claude Code

**Tested:** Claude Code ran this in the app's Terminal panel, and codex answered `OK`:

```bash
codex exec --skip-git-repo-check --sandbox read-only "Reply with only the word OK"
```

- This folder is not a Git repository, so the test used `--skip-git-repo-check`.
- `codex login status` reported a ChatGPT sign-in.
- The `SessionStart` and `UserPromptSubmit` hooks both failed during the test. Codex still answered. Cause: the context-mode plugin's files changed after its hooks were approved, so Codex blocks them with `plugin contents changed; hook approval required`. Fixed 2026-12-30 by renewing the approval of all four hooks in `~/.codex/config.toml`; all four then completed in a new test. Expect the same after future plugin updates: approve them again in an interactive `codex` session (`/hooks`, not tested).
- Codex warned that the unfinished feature `chronicle` is enabled.
- File edits through codex have not been tested.

## codex and agy side by side

| Task | codex | agy |
|---|---|---|
| One-off prompt | `codex exec "…"` | `agy -p "…"` |
| Continue the latest | `codex resume --last` | `agy -c` |
| No file changes | `--sandbox read-only` | `--mode plan` |
| JSON output | `--json` (JSONL events) | `--output-format json` |
| Structured answer | `--output-schema <file>` | `--json-schema <schema or file>` |
| List models | `codex debug models` | `agy models` |
| All sessions | `codex agents` | `agy agentview` |
