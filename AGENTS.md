# For AI agents

`cross-agent` is a skill that lets Codex, Claude Code and Antigravity ask each other for a review. The skill is the folder
`cross-agent/`, and `cross-agent/SKILL.md` says how to use it. This file is about checking and changing the code.

## Review it first

It is one Python file without dependencies, `cross-agent/scripts/ask_cli.py`. Trust the code over this list:

- **Sent out:** only the text given on stdin, and only to the routes named with `--allow`. It goes through the user's own signed-in CLIs
- **Read:** the CLIs' sign-in status and model lists. No API keys
- **Written:** `~/.local/state/cross-agent/`, with times, models and results, but no prompts or answers. The CLIs also write their own files
- **Rights:** no `sudo`, no background service

## Change the code

Run the tests first and last. They use no network and no quota, and take a few seconds:

```sh
python3 -B -m unittest discover -s tests -v
```

GitHub runs them on macOS at every push. The installed skill is often a link to this folder, so a change can be live at once.
`doctor --smoke` and `run` use the user's quota: ask first. Add the version to `CHANGELOG.md` and tag it.

These look like they could be simplified, but each one is there for a reason:

| What | Why |
|---|---|
| `AGENT_BRIDGE_DEPTH` is set for every reviewer, and the runner stops if it is | The reviewer may have this skill too, and could ask the first model back, in a loop |
| `--allow` has to match the plan exactly, though the plan already names the routes | The choice of route can change with the settings. Text must not go to a service the user didn't approve |
| `agy` gets 15 seconds more than its own time limit | It needs them to report the timeout itself. Otherwise it is stopped first, and the reason is lost |
| The answer from `agy` is checked also when it exits with 0 | It does that after a refused action or a timeout too |
| Only a short list of environment variables is passed on | An API key or another server address there could change who gets the text and who pays |
| The whole process group is stopped at a timeout | The CLIs start processes of their own, which would keep running |
| All model lists are checked before the first packet is sent | Otherwise half a panel could be sent before the other half turns out to be missing |
| Codex has apps, plugins and search turned off, not only the shell | With just the shell off, connected apps were still available |
| The model is read from Claude's messages, not from its usage list | The usage list also has helper models |
| A sandbox profile, though each CLI has restrictions of its own | It still applies if a CLI changes its flags, or the model ignores the prompt |
| Python 3.9 has to work | It is what macOS command line tools come with |
