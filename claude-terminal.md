# claude in the terminal

claude is Anthropic's Claude Code CLI. These notes cover version 2.1.358, installed with npm at `/opt/homebrew/bin/claude`, checked 2026-12-30. The nested `mcp`, `plugin` and `auto-mode` commands were read in 2.1.206, just before it updated itself.

Source: claude's built-in help, except where marked **tested**. Slash commands inside an interactive session are not covered. See also [agy-terminal.md](agy-terminal.md) and [codex-terminal.md](codex-terminal.md).

## Start a session

| Command | Does |
|---|---|
| `claude` | Interactive session |
| `claude "prompt"` | Interactive, starting with a prompt |
| `claude -p "prompt"` | One answer, then exits (`--print`) |
| `claude -c` | Continue the latest conversation in this folder |
| `claude -r [id or search]` | Resume by ID, or pick from a list |
| `claude --from-pr [number or URL]` | Resume a session linked to a pull request |
| `claude --bg "prompt"` | Start as a background agent |
| `claude agents` | Manage background agents; `--json` prints the active ones |
| `claude --cloud "description"` | Create a cloud session, or attach to one by ID or URL |
| `claude --teleport [session]` | Resume a teleport session |
| `claude --desktop` | Open in the desktop app; add `-c` or `-r <id>` to pick the session |

Add `--fork-session` to `-c` or `-r` to continue in a new copy. `-n <name>` names the session.

## Flags

### Model and agent

| Flag | Does |
|---|---|
| `--model <model>` | Alias (`fable`, `opus`, `sonnet`) or full name |
| `--effort <level>` | `low`, `medium`, `high`, `xhigh`, `max` |
| `--agent <name>` | Agent for this session |
| `--agents <json>` | Define custom agents |
| `--system-prompt <text>` | Replace the system prompt |
| `--append-system-prompt <text>` | Add to the system prompt |

### Permissions

| Flag | Does |
|---|---|
| `--permission-mode <mode>` | `manual`, `plan`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions` |
| `--allowedTools <tools>` | Allow tools, such as `"Bash(git *) Edit"` |
| `--disallowedTools <tools>` | Deny tools |
| `--tools <tools>` | Which built-in tools exist; `""` turns all off |
| `--restricted` | No command-running tools or WebFetch; ignores user, project and local settings files |
| `--dangerously-skip-permissions` | Skips every permission check |

### Workspace and settings

| Flag | Does |
|---|---|
| `--add-dir <dirs>` | Allow access to more folders |
| `-w, --worktree [name]` | Run in a new Git worktree; `--tmux` adds a tmux session |
| `--settings <file or json>` | Load extra settings |
| `--setting-sources <list>` | Which of `user`, `project`, `local` to load |
| `--mcp-config <files or json>` | Load MCP servers; `--strict-mcp-config` ignores all others |
| `--plugin-dir <path>` / `--plugin-url <url>` | Load a plugin for this session only |

### Integrations and troubleshooting

| Flag | Does |
|---|---|
| `--chrome` / `--no-chrome` | Claude in Chrome on or off |
| `--ide` | Connect to the IDE at startup |
| `--remote-control [name]` | Start with Remote Control on |
| `--safe-mode` | Start without any customizations; sign-in and permissions work normally |
| `--bare` | Minimal mode; needs an API key, since it never reads a subscription sign-in |
| `--autocompact <auto or tokens>` | When to compact the conversation; at least 100k tokens |
| `-d, --debug [filter]` | Debug output; `--debug-file <path>` saves it |

### Scripting with `-p`

`-p` skips the workspace trust question, so use it only in folders you trust.

| Flag | Does |
|---|---|
| `--output-format <format>` | `text`, `json`, `stream-json` |
| `--input-format <format>` | `text`, `stream-json` |
| `--json-schema <schema>` | Structured output |
| `--max-budget-usd <amount>` | Spending limit for API calls |
| `--fallback-model <models>` | Used if the main model is overloaded or unavailable |
| `--no-session-persistence` | Don't save the session |
| `--permission-prompts none` | Deny anything that would need a permission prompt |

## Subcommands

| Command | Does |
|---|---|
| `claude auth login` | Sign in with a subscription; `--console` uses API billing |
| `claude auth status` / `claude auth logout` | Check or sign out |
| `claude setup-token` | Create a long-lived token (needs a subscription) |
| `claude doctor` | Check the installation |
| `claude update` | Update |
| `claude install [version]` | Install the native build |
| `claude ultrareview [target]` | Cloud code review of a branch or pull request |
| `claude auto-mode config` / `defaults` / `critique` | Inspect the auto mode rules |
| `claude import [source]` | Import config from another AI coding agent |
| `claude accept-program [path]` | Allow a moved or newly installed program, such as git, to run |
| `claude purge [path]` | **Deletes** a project's Claude Code data on this computer, including transcripts |
| `claude gateway` | Enterprise gateway |

### Background sessions

| Command | Does |
|---|---|
| `claude attach <id or name>` | Open a background session here |
| `claude logs <id or name>` | Show its recent output |
| `claude stop <id>` | Stop it; the conversation is kept |
| `claude respawn [id]` | Restart it on the current version; `--all` for every session |
| `claude rm <id>` | Remove an exited session from the list and delete its worktree; the conversation is kept |

### MCP servers

`claude mcp list`, `get`, `add`, `add-json`, `add-from-claude-desktop`, `remove`, `login`, `logout`, `reset-project-choices`, `serve`

```bash
claude mcp add fs -- npx -y @modelcontextprotocol/server-filesystem /work
```

```bash
claude mcp add --transport http example https://example.com/mcp
```

### Plugins

`claude plugin list`, `details`, `install`, `uninstall`, `enable`, `disable`, `update`, `marketplace`, `validate`, `init`, `eval`, `prune`, `tag`

## Test

**Tested** in the Terminal panel on 2026-12-30:

```bash
claude -p "Reply with only the word OK" --permission-mode plan
```

It answered `OK`, signed in with a claude.ai account. File edits have not been tested.

- If it fails with `OAuth session expired and could not be refreshed`, sign in again with `claude auth login`.
- If the shell says `command not found: claude`, an open session may be updating itself. That happened here, and the command came back when the update finished.

## agy, codex and claude side by side

| Task | agy | codex | claude |
|---|---|---|---|
| One-off prompt | `agy -p "…"` | `codex exec "…"` | `claude -p "…"` |
| Continue the latest | `agy -c` | `codex resume --last` | `claude -c` |
| No file changes | `--mode plan` | `--sandbox read-only` | `--permission-mode plan` |
| JSON output | `--output-format json` | `--json` | `--output-format json` |
| Structured answer | `--json-schema` | `--output-schema <file>` | `--json-schema` |
| All sessions | `agy agentview` | `codex agents` | `claude agents` (background only) |
| Sign-in status | `agy login --status` | `codex login status` | `claude auth status` |
