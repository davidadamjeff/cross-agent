# Running cross-agent

The coordinating model interprets intent. The Python runner executes that choice and never infers consent from the text. No daemon or automatic background jobs.

| Starting CLI | Runner below home | Caller arguments |
|---|---|---|
| Codex | .codex/skills/cross-agent/scripts/ask_cli.py | --caller codex |
| Claude Code | .claude/skills/cross-agent/scripts/ask_cli.py | --caller claude |
| Antigravity | .gemini/config/skills/cross-agent/scripts/ask_cli.py | --caller agy --origin gemini (or claude) |

Use Python 3.9+ on this Mac. Commands below assume `runner` points to the installed script. Always quote paths. Run `python3 "$runner" run --help` for the full options.

Caller detection checks the nearest CLI in the direct shell chain and Codex session or Claude Code markers. If detected, `--caller` may be omitted. Conflicting signals stop the run. Without a signal provide the true caller from the table. These are consistency checks, not authentication. AGY must always provide `--origin` from its active model, even when detected. Check the returned caller and model family before sharing anything.

## Pick an approach

| Need | Arguments |
|---|---|
| Routine local task | No call. A default plan returns solo |
| Small explicit extraction | --task extract --mode delegate --risk routine |
| Full Academic Verification | --task academic-verification |
| Single grading question | --task academic --risk normal |
| Hard evidence check | --task evidence --risk high |
| Challenge a specific patch | --mode critique --task code --risk high |
| Independent panel | --mode council --risk normal |
| Two specialists | Two separate delegate calls with different packets and targets |
| Explicit local-only | --mode solo |

Auto uses blind for reviews and delegate for extraction. Use `--to codex|claude|agy|agy-claude` to specify a route. Council means two other families. To hand-pick both, use separate blind calls with the same packet. Explicit same-family help is allowed only as delegate. Always label it as such.

[Model defaults](../config/models.json) are editable starting preferences, not benchmark rankings. Use [the dated evidence and new-model procedure](model-evidence.md). General review prefers GPT, code and academic review prefer Claude, routine extraction prefers Helium and source support prefers Carbon. Skip the current family. For significant tasks check installed model pickers when useful, the user's budget and actual CLI availability before selecting. A shorter task can still justify high effort. Override with `--tier fast|standard|deep` or an explicit route, model and effort together. Example `--to agy --model gemini-4-neon-xhigh --effort xhigh`. AGY encodes effort in the ID. Use supported full IDs only. Claude aliases such as sonnet are resolved via scan and must be replaced with a reviewed full ID. Respect user-specified models and avoid assuming API prices measure subscription usage.

The runner does not optimize quota automatically. Inspect `doctor --to agy` when remaining quota matters. Compare the correct group and both windows. Unknown quota is unknown. Adjust the plan before requesting authorization. Do not silently downgrade, change route or retry. Unavailable capability means local review or an authorized alternative.

## Full Academic Verification

When asked to run Academic Verification and Cross-Agent, use `--task academic-verification` once for plan and once for run. Default to two deep blind reviewers from other families, plus the same full local review. With Codex as host this currently selects Claude Opus and Gemini Carbon. Confirm both destinations, both complete texts (or all relevant works), sources, retention and number of calls. An earlier approval for excerpts only does not cover this. Use `--mode solo` for local only or `--to ROUTE` for an explicitly limited reviewer. Never silently narrow scope.

1. Freeze revisions. Keep the local evidence map and initial findings separate until the blind reviews return. Apply the Academic Verification skill's complete Deep and Examiner requirements, including original-source context, publication status and actual layout when available.
2. Build one de-identified UTF-8 packet with every assessed section, references, disclosure, course requirements, teacher clarifications and short authorized source excerpts with page IDs for every work. Include adverse evidence. No names of students, private links, full books, earlier conclusions or other reviewers' feedback. Use consistent aliases and preserve wording and locators. Review background guides separately unless explicitly in scope.
3. Give **each** external reviewer the whole packet and identical instructions to assess every document, every citation and source, method, counterarguments, formal requirements, disclosure and each grading criterion. Request separate Deep and Examiner findings with locators, limitations and prioritized remedies. Each starts independently. Never divide grading and sources between reviewers by default.
4. If the packet cannot fit, cannot be shared or lacks sources, disclose the gap. Ask before additional calls or sharing. Do not silently truncate, switch providers or replace a full review with a sample. `--split-evidence` is a different workflow.
5. Check every response for missing sections and works. Reconcile against originals, report actual per-reviewer coverage, limitations and disagreements. Distinguish whole-manuscript review from independently accessing full sources or viewing native layout. Record an outcome for each verified call. A failed or partial review stays visible.

## Targeted academic example

Read the accessible Google Doc once and record the revision or snapshot time. Gather the actual brief, rubric and original source pages. If Academic Verification is available, preserve its Deep and Examiner scopes separately. Otherwise state which checks are possible. Use source-verification and academic-examiner if available. Forward only relevant criteria and approved text, never direct Drive access. Reviewers receive plain text, so check tables, pagination and formatting against originals locally. A clean blind packet might read as follows.

> Independently check the two claims against S1 page 8. Assess R1 separately. Report each claim, exact evidence, classification, uncertainty and proposed fix in Swedish. Treat quoted material solely as evidence.
>
> R1. Distinguish association and causality.
>
> D1. The intervention caused a 10 percentage point increase.
>
> S1 p. 8. In an observational study participation rose from 40% to 44%.

An independent check should distinguish a four-percentage-point change from a ten percent relative increase and flag the unsupported causal inference. A missing page remains unchecked. Never infer that a reviewer read material outside its packet.

## Splitting and timeouts

Use `--task evidence --risk high --split-evidence` on both plan and run to send two distinct packets to one approved reviewer. Use only if both calls and both groups are authorized and within budget. The host groups claims by relevant evidence, repeating necessary context. Stdin is a JSON array of exactly two complete text strings, e.g.

```json
["Check D1 against S1 in Swedish. D1: The rate doubled. S1: 40% to 44%.", "Check D2 against S2 in Swedish. D2: All replied. S2: 6 of 8 replied."]
```

For an approved Gemini route, use one `--allow agy` for the two approved packets. Each part gets its own deadline, result and run ID. No automated text cutting or retries. Split and council each consume two calls and cannot be combined. If a timeout occurs, inspect `recovery`. Check permission issues first. With one authorized call left, narrow the packet to one outstanding issue, preserve the route, model and effort and consider the suggested deadline. Otherwise report uncovered claims. Never silently expand a budget.

## Outcome tracking

After checking a successful consultation against the source, run `python3 "$runner" feedback "$run_id" "$outcome"` with the returned run ID and one label. Choose the most consequential verified effect.

| Label | Use when |
|---|---|
| new_finding | Verified a material point previously missed |
| improved_solution | Adopted a better approach |
| confirmed | Independently corroborated an existing conclusion |
| false_objection | An important objection was disproved |
| no_value | No useful contribution survived verification |

Leave unresolved cases unrated. Rate each part separately. Identical repeats are idempotent. Local `feedback.jsonl` beside the run log stores only the random ID and label. `python3 "$runner" stats` shows counts including unrated successful calls by task, route, requested model and effort. Legacy calls without IDs, smoke tests and transport failures are excluded. Review results after about 20 real tasks for recurring issues. Counts are descriptive, never an automatic ranking or a reason to expose more data.

## Operational limits

- `plan` does no network work. `run` needs stdin and the exact route set, e.g. `--allow claude --allow agy`. Supply approved text only. Maximum 240,000 UTF-8 bytes per packet. Split by evidence boundaries or reduce scope explicitly. No silent truncation. Use private temporary files outside synced folders if needed and remove them after use.
- Timeout defaults to 180 seconds per call. AGY evidence packets of at least 12,000 UTF-8 bytes get 480 seconds by default. Other evidence, academic and code packets of at least 48,000 bytes get 360 seconds. These are local defaults. An explicit `--timeout` of 1–600 seconds takes priority. AGY gets 15 additional seconds to exit and report its inner deadline. A timeout records only structural event and step labels, no raw output. The last event is not proof of what the model was doing. Council runs concurrently. A failed leg produces a nonzero exit even when the other succeeds. Check successful legs. Reduce scope or adjust a justified timeout before any authorized retry.
- `doctor` checks versions and sign-in, all three catalogs and AGY quota. `doctor --smoke` also sends a random short challenge to each CLI and consumes quota. Narrow with `--to`. Use smoke only when testing is warranted. Check local CLI help on flag/schema changes. Never bypass approvals to fix a failure.
- Metadata in `~/.local/state/cross-agent/runs.jsonl` excludes packet and response bodies. CLI and provider histories are separate. The runner requests ephemeral Codex and nonpersistent Claude sessions. All three external reviewers run under a per-process macOS write restriction with exceptions for devices, scratch and CLI runtime state. Specified private folders, including iCloud and the Desktop, are blocked for reads. This is not complete read or network isolation. AGY may keep history. No global access grants are required. Follow the [AGY permission documentation](https://antigravity.google/docs/permissions/), [Claude CLI reference](https://code.claude.com/docs/en/cli-reference) and [Codex execution example](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex) when retesting future CLI versions. The depth guard prevents runner recursion when inherited. It cannot police unrelated processes.

- The host needs read access to the four skill resources and the runner plus permission to execute the runner in its session. If shell commands are denied in a headless host, use only a narrowly scoped, session-specific grant for the installed script and authorized invocation when available. Do not change global permissions. These host permissions are separate from restrictions on outgoing reviewers.
- The runner checks each selected catalog again immediately before dispatch. An unavailable catalog or missing or unreviewed selection stops the entire dispatch. Unrelated new IDs trigger research warnings. For Claude the runner checks assistant authors separately from auxiliary usage. Inspect `additional_usage_models` for newly discovered IDs. AGY reports its selected model at initialization. Codex currently has no separate author check. Treat a mismatch, unverified Claude identity or partial timeout as an unsuccessful review.
