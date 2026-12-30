# cross-agent

A shared skill and zero-dependency Python runner that lets **OpenAI Codex CLI**, **Anthropic Claude Code**, and **Google Antigravity (`agy`)** consult each other across model families (**GPT**, **Claude**, **Gemini**) for independent blind reviews, critiques, bounded read-only delegation, and multi-family panels.

Works from any of the three CLIs using your existing local CLI sign-ins—no separate API keys, daemons, or background services required.

## Highlights

- **Model family vs. platform independence:** Distinguishes the underlying model family from the host CLI (for example, running Claude through Antigravity is still the Claude family and is never counted as an independent second opinion alongside Claude Code).
- **Defense-in-depth read-only isolation:** Every outgoing consultation runs as a single text packet over `stdin` (`<= 240 KB`), with per-process macOS `sandbox-exec` restrictions (blocking writes outside scratch/CLI state and blocking reads of private folders such as Documents, Desktop, iCloud, `.ssh`, Mail, and Messages) plus per-CLI tool denial and scrubbed environment variables.
- **Explicit authorization & loop guard:** `plan` previews routes locally; `run` requires an exact `--allow <route>` match per destination. `AGENT_BRIDGE_DEPTH` blocks recursive A → B → A delegation in code.
- **Live catalog discovery & model verification:** `scan` inspects each CLI's live model catalog without sending a prompt, warns on unrelated new model IDs, blocks unreviewed or missing selections, and verifies reported model identities on responses.
- **Privacy-preserving outcome tracking:** Local `runs.jsonl` and `feedback.jsonl` (`0600`) record only metadata and random run IDs—never prompts, evidence, or answers.

## Repository Layout

```text
.
├── cross-agent/
│   ├── SKILL.md                     # Portable skill instructions (Codex, Claude Code, Antigravity)
│   ├── config/models.json           # Editable model tiers, task preferences, and reviewed inventory
│   ├── references/
│   │   ├── routing.md               # Routing rules, full academic verification, splitting, and limits
│   │   └── model-evidence.md        # Dated model rationale and new-release review procedure
│   └── scripts/ask_cli.py           # Shared runner, preflight scanner, doctor, and outcome stats
├── tests/
│   ├── test_cross_agent.py          # Offline unit and macOS sandbox tests
│   └── verification.md              # Local verification notes across all three CLIs
├── agy-terminal.md                  # Antigravity CLI terminal reference
├── claude-terminal.md               # Claude Code CLI terminal reference
└── codex-terminal.md                # Codex CLI terminal reference
```

## Requirements

- **macOS** (uses `/usr/bin/sandbox-exec` for per-process isolation)
- **Python 3.9+** (standard library only)
- One or more signed-in CLIs on `PATH`: `codex`, `claude`, `agy`

## Installation

Clone the repository and symlink `cross-agent/` into the skill directories of the CLIs you use:

```sh
git clone https://github.com/davidadamjeff/cross-agent.git
cd cross-agent

ln -s "$PWD/cross-agent" ~/.codex/skills/cross-agent
ln -s "$PWD/cross-agent" ~/.claude/skills/cross-agent
ln -s "$PWD/cross-agent" ~/.gemini/config/skills/cross-agent
```

## Quick Start

```sh
runner="$PWD/cross-agent/scripts/ask_cli.py"

# 1. Check installed CLIs, sign-in status, catalogs, and AGY quota
python3 "$runner" doctor

# 2. Optional live smoke test (consumes a small amount of subscription quota)
python3 "$runner" doctor --smoke

# 3. Scan live catalogs for new or missing model IDs
python3 "$runner" scan

# 4. Preview a consultation locally (no network call)
python3 "$runner" plan --caller codex --task review --risk normal

# 5. Dispatch an authorized plain-text packet over stdin
python3 "$runner" run --caller codex --task review --risk normal --allow claude < packet.txt

# 6. Record verified outcome locally and inspect aggregate counts
python3 "$runner" feedback <run_id> confirmed
python3 "$runner" stats
```

When calling from Antigravity, always pass `--origin gemini` or `--origin claude` to match the active model family:

```sh
python3 "$runner" plan --caller agy --origin gemini --mode council
```

## Tests

Run the offline test suite (no network calls, no model usage, no user files):

```sh
python3 -B -m unittest discover -s tests -v
```

## Security & Privacy Notes

- External consultations send only the explicit plain-text packet provided on `stdin` to the routes listed via `--allow`.
- The runner requests ephemeral Codex sessions and non-persistent Claude sessions; Antigravity (`agy`) may retain local conversation history.
- The macOS Seatbelt profile restricts filesystem writes and sensitive local reads, but is not complete filesystem or network isolation and does not imply zero-retention processing by external providers.

## License

[MIT](LICENSE)
