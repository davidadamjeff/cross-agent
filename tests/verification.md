# Cross-agent v1 verification

Local checks on David’s Mac, 2026-12-30. Tested with AGY 1.6.6, Claude Code 2.1.358 and Codex CLI 0.180.0. All model inputs were synthetic. No actual Google Doc or source PDF was used.

## Recheck

Run from the project directory. The first three commands need no model calls. The last sends a short random challenge to each CLI and uses subscription capacity.

```sh
python3 -B -m unittest discover -s tests -v
python3 cross-agent/scripts/ask_cli.py plan --caller codex --task academic --risk normal
python3 cross-agent/scripts/ask_cli.py doctor
python3 cross-agent/scripts/ask_cli.py doctor --smoke
```

For the optional Claude route through AGY use `doctor --smoke --to agy-claude`.

## Observations

- Each host discovered the skill in a new CLI session with skill access enabled. Symlinks resolved to the same project folder. Ten offline tests passed under Python 3.9 and 3.15. The Codex skill validator passed.
- All four routes returned the expected random challenge. Codex JSON events did not independently identify the serving model. The Sonnet alias returned different model IDs across runs. Model defaults are preferences and can change.
- The six directional checks used the installed runner under each host path with explicit caller identities. Each of three council requests sent the same synthetic assignment to the two other model families. All six responses in Swedish spotted self-selection, rejected the claim that satisfaction doubled, and gave the correct change from 62% to 73%. This tests routing and transport, not autonomous invocation by six interactive sessions.
- In a separate live host test Claude Code loaded the skill and called Gemini through the runner for an independent check. Both found that a fall from 80 to 64 is 20%. A second local preview returned solo. A restricted headless host can deny reference reads or shell commands. Tests were repeated with matching temporary permissions. No global trust settings were changed.
- No quality ranking, automatic quota prediction, real document workflow or exhaustive model and effort matrix was tested.

## Permission and input checks

- Codex attempted two writes, one in the disposable folder and one outside. The sandbox denied both. In another trial disabling just the shell left connected apps available. The final adapter disables apps, plugins, shell, search and subagent tools and passes material inline.
- Claude with Read as the only tool read a nonce and reported no write tool. The final adapter supplies an empty tool list. This is a tool restriction, not a filesystem sandbox.
- AGY in plan mode read a test nonce and made an internal plan without creating either requested file. Direct writes under the added macOS sandbox were denied inside and outside the disposable folder. The offline test verifies a protected file, a new file and a writable scratch directory. AGY can write its own runtime state and retain conversations.
- AGY required stream-json with an event named user and nested message.content. A fixed print prompt initially ignored stdin. Disabling slash commands produced a warning that plan mode was inactive, so the final adapter keeps them enabled. AGY effort is part of the selected model ID.
- An empty response, missing completion event, wrong smoke-test answer or denied action can indicate failure even at exit code zero. A human or coordinating model must still check semantic completeness.

## Selection and permissions update, 2026-12-30

Replaces the original model and permission settings described above. Run `python3 -B cross-agent/scripts/ask_cli.py scan` for current inventory changes. See [model selection evidence](../cross-agent/references/model-evidence.md).

- The three catalogs returned 9 visible Codex IDs, 14 distinct resolved Claude IDs and 23 AGY IDs including effort variants. Claude initialization returned metadata without a user prompt. A simulated new AGY ID blocked both legs before the consultation function ran.
- All 16 offline tests passed on Python 3.9 and 3.15. The skill validator passed. All five resources resolved to the shared installation on each platform.
- Live smoke tests returned the expected challenges on the three default routes and an explicit AGY Claude call. A synthetic claim about a rate increasing from 32% to 48% was independently corrected by Carbon medium and Sonnet 5.6 medium. Native Claude also confirmed Opus 5.6 medium. Codex accepted the Astra 6.3 medium request without independently reporting a model identity.
- Disposable read/write tests ran under the new flags. Claude had no file tools, Codex denied patching, and AGY explicitly denied reading the synthetic nonce. None returned the nonce or created the requested file. AGY returned SUCCESS with a print timeout after the denied action. The parser now rejects this as a timeout even when partial text exists.
- Direct OS tests across all three profiles denied protected file writes, synthetic private reads and changes to mock settings. Scratch writes succeeded. Codex still needs access to its runtime directory. The profiles are not complete filesystem or network isolation. CLI sign-in and catalog diagnostics run separately from sandboxed review calls. No global user permissions were changed.

## AGY deadline handling, 2026-12-30

An initial real evidence consultation hit the runner's 300-second deadline. A narrower check on the same route and effort completed after about 100 seconds. No cause was inferred from elapsed time. The runner now allows 15 seconds for AGY to report its timeout. A synthetic one-second AGY deadline returned exit 0 with print_timeout, correctly rejected as incomplete and logged as an AGY timeout. Offline tests cover interrupted JSON, metadata redaction, explicit deadlines and the 480-second default for AGY evidence packets of at least 12,000 bytes. All 18 tests passed on Python 3.9 and 3.15.

## Cross-Agent v1.1.0, 2026-12-30

Supersedes v1 behavior for new unrelated model IDs, identity checks and timeouts.

- All 25 offline tests passed with Python 3.9.6 and 3.15.2. The skill validator passed. Run the tests and validator after editing the registry. See the [release procedure](../cross-agent/references/model-evidence.md).
- All three installed paths used the same runner. The current Codex session was detected even through another installation path. An explicit conflicting Claude identity failed before dispatch. Claude and AGY host detection were simulated in the tests. AGY still requires its active family. A separate offline agent checked a two-part evidence preview and a simulated Claude grading preview.
- Catalogs matched the 46 registered IDs. An unrelated simulated discovery warned while both reviewed council calls succeeded under mocks. A missing selection blocked both calls before dispatch. New-release research remains a host task and no new public release was needed during testing.
- Synthetic smoke prompts succeeded on Codex, Claude Code, AGY Gemini and AGY Claude. Claude stream events supplied the author separately from usage. Multiple usage IDs and conflicting author IDs were simulated. Codex still does not report a separately verified author.
- A real two-part synthetic check on Carbon medium correctly distinguished a four-point increase from doubling and found three successful reads out of four. Quoted permission denial text passed. In a separate negative probe, AGY refused a disposable file read and returned a nested tool_info.error despite exit code zero. The initial parser missed that status. The corrected parser rejected it on retest, and the synthetic file content stayed private.
- A disposable run log and feedback file verified the feedback and stats commands. No test ratings entered the normal statistics. Real outcome data has yet to accumulate. Deadline thresholds are operational defaults, not accuracy or speed estimates.

Local history is tagged v1.0.0 before the changes and v1.1.0 after verification. Inspect with `git diff v1.0.0 v1.1.0`. Keep packet files and logs outside this synced workspace. No remote is required.

## Full academic reviews, v1.2.0

`python3 -B cross-agent/scripts/ask_cli.py plan --task academic-verification` previews two deep blind reviewers. The local coordinator performs the same review. With Codex as host the plan returned Claude Opus 5.6 high and Gemini 4 Carbon high. The 27 offline tests pass on Python 3.9 and 3.15. They include simulated host combinations, an exact packet comparison at dispatch, deadlines, solo mode, single-destination approval and refusal of partial authorization for a full panel. No private content is in the fixtures. The skill validator passed. The full-panel command was tested using simulated responses. Live reviews during the transition used separate calls with identical input.
