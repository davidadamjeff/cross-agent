# cross-agent

[![Tests](https://github.com/davidadamjeff/cross-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/davidadamjeff/cross-agent/actions/workflows/tests.yml)

**Stop copy-pasting between ChatGPT/Codex, Claude (Code), and Gemini (Antigravity).**

Get blind second opinions, adversarial critiques, bounded read-only research, or full 3-family reviews directly from whichever AI CLI you're already working in—**using your existing subscriptions (ChatGPT, Claude, Gemini), with no API keys, extra billing, or background daemons.**

```text
You (in ChatGPT/Codex, Claude Code, or Gemini/Antigravity)
  └─► cross-agent (sandboxed, read-only, text-packet only)
        ├─► ChatGPT / Codex CLI    (GPT)
        ├─► Claude (Code)          (Claude)
        └─► Gemini (Antigravity)   (Gemini)
```

## Why this exists

If you already pay for ChatGPT, Claude, and Gemini subscriptions, you know the routine: copy a draft, plan, or tricky bug out of one chat, paste it into another, strip out your first model's bias, and stitch the feedback back together.

Most multi-model tools make you configure separate API keys, pay per-token on top of subscriptions you already have, or give secondary models uncontrolled access to your workspace.

**`cross-agent` fixes that with one portable skill and a single zero-dependency Python script:**

- **No more copy-paste:** Trigger independent reviews or read-only delegation from ChatGPT/Codex, Claude (Code), or Gemini (Antigravity) using natural language (e.g. *"get a blind second opinion from Claude"*, *"have Gemini verify these claims against the excerpts"*, *"run a 3-family review"*).
- **Uses your existing subscriptions:** Runs through your signed-in local `codex`, `claude`, and `agy` CLIs—no API keys or separate API spend.
- **True blind review, no majority voting:** By default, reviewers answer without seeing the coordinating model's draft, and disagreements are verified against actual evidence rather than settled by a vote.
- **Real cross-family diversity:** Distinguishes *model family* from *platform* (e.g. Claude via Antigravity is still Claude, never counted as an independent second opinion alongside Claude Code).
- **Read-only by design, not just by prompt:** Every call sends one explicit plain-text packet over `stdin` (`<= 240 KB`), wrapped in macOS `sandbox-exec` restrictions (blocking writes and sensitive local folders like Documents, Desktop, iCloud, `.ssh`, Mail, and Messages) plus per-CLI tool denial and scrubbed env vars.
- **Explicit consent & loop protection:** `plan` previews routes locally; `run` requires an exact `--allow <route>` match per destination. `AGENT_BRIDGE_DEPTH` prevents A → B → A delegation loops in code.
- **Live catalog discovery & local stats:** `scan` checks live CLI catalogs without spending a prompt, verifies reported model IDs, and logs privacy-safe metadata/outcomes locally (`0600`, no prompts or answers stored).

### Why blind multi-family review works in practice

The coordinating CLI checks what requires direct local access—files, tests, PDF layout, reference matching, and original sources—while the external reviewer receives only a clean, de-identified packet without seeing the first model's conclusions. Because each model family has different blind spots, the external review routinely surfaces overbroad claims, counterexamples, or internal inconsistencies that the first model normalized.

`cross-agent` also pairs directly with specialist skills such as [`academic-examiner`](https://github.com/davidadamjeff/academic-examiner) (see `--task academic-verification` in [routing.md](cross-agent/references/routing.md)).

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
├── docs/troubleshooting.md          # Sign-in, quota and sandbox problems
├── AGENTS.md                        # For AI agents that check or change the code
├── CHANGELOG.md
├── agy-terminal.md                  # Antigravity CLI terminal reference
├── claude-terminal.md               # Claude Code CLI terminal reference
└── codex-terminal.md                # Codex CLI terminal reference
```

## Prerequisites

- **Subscriptions & CLIs:** Active subscriptions to **ChatGPT/Codex**, **Claude (Code)**, and/or **Google Gemini AI (Antigravity)** (at least two different families for independent reviews), with their respective CLIs (`codex`, `claude`, `agy`) installed and signed in.
  - *Easy setup:* Ask whichever AI client you already use: `"Install and help me sign in to the CLIs for Codex, Claude Code, and Antigravity (agy)"`.
- **macOS** (uses `/usr/bin/sandbox-exec` for per-process isolation)
- **Python 3.9+** (standard library only)

## Installation

Clone the repository and symlink `cross-agent/` into the skill directories of the CLIs you use (or ask your AI client to clone and symlink `davidadamjeff/cross-agent` for you):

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

GitHub runs them on macOS at every change. If something doesn't work, see [troubleshooting](docs/troubleshooting.md).

## Security & Privacy Notes

- External consultations send only the explicit plain-text packet provided on `stdin` to the routes listed via `--allow`.
- The runner requests ephemeral Codex sessions and non-persistent Claude sessions; Antigravity (`agy`) may retain local conversation history.
- The macOS Seatbelt profile restricts filesystem writes and sensitive local reads, but is not complete filesystem or network isolation and does not imply zero-retention processing by external providers.

## License

[MIT](LICENSE)
