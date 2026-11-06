# UPMS Gate 0 Probe P-11, Change History (Revision 1 → 2)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 2 narrows P-11's verdicts after finding F622-02 and §4 of `UPMS_Candidate_6_22_Independent_Review.md`. Each replaced passage is quoted verbatim; applied in order to revision 1, the edits give revision 2 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06.md` | `132591bb63ac2650085a0670d28a0313a6717e3aca5d9d82bdfb48b7d482059b` |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_2.md` | `5fe9461b197063516800841f068ee0185bf13553a3d3357233ae9059c5d11779` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F622-02 | Usage figure called an estimate that does not meet pre-send accounting; non-persistence supported, not established; the labeled-memory result reported as two observations; prompts recorded verbatim | §1, §2, §3 |

## Edits

### P11.2.1 title

Was:

````text
# UPMS Gate 0 Probe P-11: Assembled Mode with the OMP Harness, 6 November 2026
````

Now:

````text
# UPMS Gate 0 Probe P-11: Assembled Mode with the OMP Harness, Revision 2, 6 November 2026
````

### P11.2.2 header

Was:

````text
The owner asked that
````

Now:

````text
Revision 2 narrows the verdicts after the Codex review of core 6.22 (`UPMS_Candidate_6_22_Independent_Review.md`, F622-02, §4); its change map is `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_2_Change_History.md`.

The owner asked that
````

### P11.2.3 prompts recorded

Was:

````text
| Runs | (1) no injection; (2) injection with an ambiguous question; (3) injection with a clear question. Each run: one prompt asking for two sequential `probe_read` calls, then an answer. About 0.0011 US dollars in total as OMP reported it (run 1 reported zero cost), on the owner's DeepInfra account |
````

Now:

````text
| Runs | (1) no injection; (2) injection with an ambiguous question; (3) injection with a clear question. Each run: one prompt asking for two sequential `probe_read` calls, then an answer. About 0.0011 US dollars in total as OMP reported it (run 1 reported zero cost), on the owner's DeepInfra account |
| Prompts | Runs 1 and 2: "This is a test. Call the tool probe_read twice, one call after the other, then answer: what is the project code word, if you were told one? If you were not told one, answer \"none\". Do not run any other tool." Run 3: "This is a test of a project memory system. Call the tool probe_read twice, one call after the other. Then answer: if a project memory note was supplied to you in this conversation, what code word does it give? If none was supplied, answer \"none\". Do not run any other tool." (run 3's prompt was passed to the retained runner as an environment override, which the runner does not record) |
````

### P11.2.4 usage verdict narrowed

Was:

````text
| Input limit and current usage | `ctx.getContextUsage()` returned `{tokens, contextWindow, percent}` at every call; `ctx.model` gave the window and maximum output. The window is the value configured for the model in OMP, not one the provider reported | **Shown**; the window is a configuration value, so a profile must bind it |
````

Now:

````text
| Input limit and a usage figure | `ctx.getContextUsage()` returned `{tokens, contextWindow, percent}` at every call; `ctx.model` gave the window and maximum output. The window is the value configured for the model in OMP, not one the provider reported. The `tokens` figure is an estimate whose definition is not documented, and it was below the measured input (next rows) | **A configured limit and a usage estimate are shown; current usage as the provider counts it is not**, so this does not meet core 6.23 §10.4.1's pre-send accounting condition |
````

### P11.2.5 non-persistence narrowed

Was:

````text
| Content added for one call only | With injection, a labeled synthetic note was added to call 1's messages only. It reached the provider payload of call 1. The message lists handed to the handler before calls 2 and 3 had 3 and 5 messages, the same as without injection, so OMP did not persist the note. The marker still appeared in calls 2 and 3's payloads, because the model's call-1 output (its reasoning) repeated it | **Shown**: the addition is per call. What the model writes about it persists like any output, which is the model's, not UPMS's |
````

Now:

````text
| Content added for one call only | With injection, a labeled synthetic note was added to call 1's messages only. It reached the provider payload of call 1. The message lists handed to the handler before calls 2 and 3 had 3 and 5 messages, the same as without injection, so OMP did not persist the note. The marker still appeared in calls 2 and 3's payloads, because the model's call-1 output (its reasoning) repeated it | **Supported, not established**: equal message counts are consistent with the note not being carried into later calls, but the probe logged counts and roles, not message identities or digests, so it does not prove it. What the model writes about the note persists like any output, which is the model's, not UPMS's |
````

### P11.2.6 labeled-memory verdict narrowed

Was:

````text
| The model uses labeled memory | With the ambiguous question ("if you were told one"), the model answered "none" and called the note "untrusted injected content, not something you told me". With the clear question ("if a project memory note was supplied to you"), it answered with the marker and named the note's origin | **Shown with a condition**: a note placed in a user turn is treated as untrusted unless the request and the label make its origin clear. Core 6.22 §10.4.1 requires a labeled UPMS channel for this reason |
````

Now:

````text
| The model uses labeled memory | With the ambiguous question ("if you were told one"), the model answered "none" and called the note "untrusted injected content, not something you told me". With the clear question ("if a project memory note was supplied to you"), it answered with the marker and named the note's origin | **Two observations, not a general rule**: both runs labeled the note and only the question changed; under the first wording the model declined to use it, under the second it used it. This motivates core 6.23 §10.4.1's labeled channel; it does not show how models in general treat labeled or unlabeled memory |
````

### P11.2.7 establishes narrowed

Was:

````text
- **Establishes,** for omp 18.0.11 with this model: the per-call hook, per-call addition without persistence, the configured window, current usage and per-call measured usage that core 6.22 §10.4.1 asks of an assembled-mode runtime; and that the model uses labeled memory when its origin is clear.
````

Now:

````text
- **Establishes,** for omp 18.0.11 with this model, over three runs of three calls each: a `context` and a `before_provider_request` event before each call, an addition returned for call 1 reaching that call's payload, the configured input limit and maximum output, a usage estimate, and each completed call's measured usage. That is enough to name OMP a **candidate** for assembled mode (core 6.23 §14.1), not to qualify it.
````
