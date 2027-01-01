# Changelog

The newest version is first. How each version was checked is in [tests/verification.md](tests/verification.md).

## v1.2.1

- First public version, with a README and the MIT license
- Tests run on GitHub at every change
- A [troubleshooting page](docs/troubleshooting.md), and [AGENTS.md](AGENTS.md) for AI agents

## v1.2.0

- `--task academic-verification` sends the same complete packet to two other model families, for independent full reviews

## v1.1.0

- The runner works out which CLI it was started from, and stops if that doesn't match `--caller`
- The model that answered is checked against the one that was asked for, where the CLI reports it
- A new model in a catalog gives a warning. A selected model that is missing stops the whole panel before anything is sent
- `feedback` and `stats` keep track of how useful reviews were, without saving prompts or answers
- `--split-evidence` sends a large evidence check as two packets
- An action that `agy` refused is found also when `agy` exits without an error

## v1.0.0

- One runner for Codex, Claude Code and Antigravity, with `plan`, `run`, `scan` and `doctor`
- Every call runs under macOS `sandbox-exec`, without tools, and only to routes named with `--allow`
- `agy` gets 15 extra seconds to report its own timeout
