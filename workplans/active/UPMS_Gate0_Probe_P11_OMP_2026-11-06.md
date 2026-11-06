# UPMS Gate 0 Probe P-11: Assembled Mode with the OMP Harness, 6 November 2026

6 November 2026 · run and written by Claude (AI, Opus 5.5) under D-133 (e) · **evidence record, not authority**

The owner asked that "the more open route should also be tested using the OMP harness" (D-133). P-11 asks whether OMP gives an integration what core 6.22 §10.4.1 requires of an assembled-mode runtime: a hook before every model call that can add content to that call's input only, the input limit and current usage, and per-call token usage. Script: `probes/gate0/p11_omp_assembled.ts` (SHA-256 `e1275a62336bad43a460441ce05a168ba9615c329b599e83e099f306462e73f0`); outputs and the runner in `probes/gate0/results/p11_omp/`. Each run used a synthetic prompt, a probe tool returning fixed text, `--no-session`, and no other tools, extensions, skills or rules.

## 1. Environment

| Item | Value |
| --- | --- |
| Harness | `omp/18.0.11` (oh-my-pi), installed at `~/.local/bin/omp` |
| Model | `deepseek-ai/DeepSeek-V4.1-Flash-1017` through DeepInfra, the owner's configured default; configured context window 1,048,576 tokens, maximum output 131,072. The model's weights and tokenizer are public |
| Runs | (1) no injection; (2) injection with an ambiguous question; (3) injection with a clear question. Each run: one prompt asking for two sequential `probe_read` calls, then an answer. About 0.0011 US dollars in total as OMP reported it (run 1 reported zero cost), on the owner's DeepInfra account |

## 2. Results

| Question | Observation | Verdict |
| --- | --- | --- |
| A hook before every model call | In every run the extension's `context` handler ran exactly once before each of the three model calls of the turn (the two tool calls and the answer), then `before_provider_request` once with the full provider payload (`model`, `messages`, `tools`, `max_tokens`, …) | **Shown** for this build, for a three-call turn |
| Input limit and current usage | `ctx.getContextUsage()` returned `{tokens, contextWindow, percent}` at every call; `ctx.model` gave the window and maximum output. The window is the value configured for the model in OMP, not one the provider reported | **Shown**; the window is a configuration value, so a profile must bind it |
| Per-call token usage | Each assistant `message_end` carried the call's usage: `input`, `cacheRead`, `cacheWrite`, `output`, `reasoningTokens` and cost | **Shown** |
| Content added for one call only | With injection, a labeled synthetic note was added to call 1's messages only. It reached the provider payload of call 1. The message lists handed to the handler before calls 2 and 3 had 3 and 5 messages, the same as without injection, so OMP did not persist the note. The marker still appeared in calls 2 and 3's payloads, because the model's call-1 output (its reasoning) repeated it | **Shown**: the addition is per call. What the model writes about it persists like any output, which is the model's, not UPMS's |
| The model uses labeled memory | With the ambiguous question ("if you were told one"), the model answered "none" and called the note "untrusted injected content, not something you told me". With the clear question ("if a project memory note was supplied to you"), it answered with the marker and named the note's origin | **Shown with a condition**: a note placed in a user turn is treated as untrusted unless the request and the label make its origin clear. Core 6.22 §10.4.1 requires a labeled UPMS channel for this reason |
| The usage figure versus the measured count | At call 1, `getContextUsage().tokens` was 2,805, 9,942 and 9,952 in runs 1 to 3, and the provider's measured input (input plus cache read) was 3,366, 12,361 and 12,371, so the estimate was 17% to 20% low. The payload at call 1 was 13 KB in run 1 and 47 KB in runs 2 and 3, and run 1's call 3 grew to 48 KB, so OMP's own additions to the input vary by about 35 KB between calls for reasons this probe did not identify | **Finding**: the harness changes its own share of the input between calls. An assembled-mode allocation must read usage at each call and must not predict it |

## 3. What this establishes and what it does not

- **Establishes,** for omp 18.0.11 with this model: the per-call hook, per-call addition without persistence, the configured window, current usage and per-call measured usage that core 6.22 §10.4.1 asks of an assembled-mode runtime; and that the model uses labeled memory when its origin is clear.
- **Does not establish:** that the hook runs before every call in all cases (retries, compaction, subagents, longer turns); that `getContextUsage().tokens` counts what the provider will count (at call 1 it was 17% to 20% below the measured input here); the cause of OMP's 35 KB variation; how compaction interacts with UPMS content; behavior with other models or harness versions; any retrieval or task outcome. The model's tokenizer is public but was not run here.
- **Scientific checks.** Realized results: the three runs above, examined against the §10.4.1 conditions. Variants: one prompt wording was replaced after its result (run 2's ambiguous question by run 3's clear one); both results are reported. No other run was made.
