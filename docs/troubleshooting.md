# Troubleshooting

Start with the built-in check. It sends no prompts:

```sh
python3 cross-agent/scripts/ask_cli.py doctor
```

Add `--to codex`, `--to claude` or `--to agy` to check only one. Every result has a `status`.

## Sign-in

| Status | What to do |
|---|---|
| `missing_cli` | The CLI isn't installed, or isn't in the `PATH` of the program that started the runner |
| `auth` | Sign in again: `codex login`, `claude auth login` or `agy login` |
| `check_output_changed` | The CLI was probably updated and answers in a new way. Check the sign-in with the CLI's own command |
| `probe_failed` | The CLI didn't answer within 15 seconds. Try again, then start the CLI by itself |

API keys in environment variables are not passed on. Only the CLI's own sign-in counts.

## Quota

- `quota` means that the subscription's limit is used up. Wait, or choose another route with `--to`. The runner never switches by itself.
- `doctor --to agy` shows what is left, as `remaining_percent`. For Codex and Claude, look in the CLI or the app.
- `doctor --smoke` and `run` use quota. `doctor`, `plan` and `scan` don't send a prompt.

## Sandbox

- **`macOS sandbox-exec required`**: the runner only works on macOS.
- **`cli_error` with `exit_code` 71**: the program that started the runner is already in a sandbox, and macOS doesn't allow one inside another. Run the same command in a normal terminal window, or let the host run it outside its sandbox.
- **`permission`**: the reviewer tried to use a tool or read a file. It only gets the packet, so put everything it needs in there.

## Other

- **`timeout`**: look at `recovery` in the answer. A smaller question helps more than a longer `--timeout`.
- **`selected_model_unavailable`** or **`research_required`**: the models have changed. Follow [model-evidence.md](../cross-agent/references/model-evidence.md).
- **`authorization must match planned routes exactly`**: run `plan` with the same arguments, and give one `--allow` for each route it shows.
- **`recursive cross-agent call blocked`**: a reviewer tried to ask another reviewer. This is on purpose.
