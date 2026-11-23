# UPMS Slice 1a-core Increment 8b: Development Checks I-1 and I-2 (a), Rerun on the Second Repairs

23 November 2026 · run and recorded by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · a development record, not qualification: evidence 1.53 §5's integration cases I-1 and I-2 close as qualification at increment 20 (workplan candidate 4, §4.1)

This record reruns the checks of `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_2026-11-22.md` on the source repaired after Astra's second review of increment 8b. That first record and the first rerun (`workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_Repair1_2026-11-23.md`) are unchanged. This record reports one attempt.

## What ran

The harness `tests/devcheck_codex.py` is unchanged since the first record (SHA-256 `a12cb1d1c97ed86997d6a9ef834ccd4ad9f61aed67ea48f44066c9ef8bd83428`). It ran in the owner's terminal, at the lowest CPU priority, against the source of the second repairs. Under the mutant runner's rule (`tree_digest` in `tests/review_mutants.py`) that tree's SHA-256 is `a533d84ef0869c96a8d279880a401fd49f05b0e544f4b2af45367e821fe285ae`. The second repairs' c8b mutant run, the suite and the Unix-socket run used the same tree.

The setup, the Codex configuration and the questions put to Codex are the first record's:
- `codex-cli 0.166.0`, model `gpt-6.2-sol` at reasoning effort `low`;
- user configuration not loaded;
- the UPMS tools approved in advance, `approval_policy = "never"`;
- a read-only sandbox;
- `upmsd` with the stand-in sizer (`stand-in/regex-v1`).

## Results

The record is `tests/devcheck_result_increment_8b_repair2.json` (SHA-256 `4290866846d6196d8135123a5d9f4a8e6de6f63420556e84f9fc6cb52717f60c`), from the run of 09:14:44 to 09:15:26 UTC on 23 November.

**I-1, session identity under the conservative grouping (D-177): pass as a development check.**
- **The runs:** as in the first record:
  - Codex run A saved a note and expanded it (`upms_save_note`, `upms_expand`);
  - run A resumed, on the same Codex thread, saved a second note;
  - run B, another thread, saved a third.
- **Sessions and grouping:** three UPMS sessions, each with the integration `codex-mcp-client 0.166.0`, all in the owner's one group `all-sessions-of:<owner>`.
- **Exposure edges:** each note carries one edge naming that group, at positions 5, 13 and 17.
- **Releases:** one content release and three size-only entries.

**I-2 (a), release before send: pass as a development check.** With `release.before_commit=fail` armed:
- **What Codex saw:** exactly one `upms_expand` call, whose tool result was the single text item `{"error":"release_unavailable"}`, also Codex's final message.
- **No leak:** the note's text is absent from Codex's event stream.
- **No release:** content releases were 1 before and 1 after.
- **The failpoint:** `upmsd`'s log records it armed and fired.

**What the second repairs change in what Codex received.** Run A's `upms_expand` tool result still has three text items: the envelope (with `content_parts: ["memory_result", "rendering"]`), the `MemoryResult` JSON and the rendering. The JSON now carries the fields of the repaired result:
- `consequence_class: recall`;
- `budget`, with `requested_tokens` `null` (Codex gave no `max_content`), `selected_tokens` `{value: 119, unit: reference_tokens, status: exact}` and no omissions;
- `coverage`'s ten dimensions.

Its `continuation_token` is `null`, since the note fits. Codex completed the run on the three items. Otherwise the outcomes of I-1 and I-2 (a) are the first record's.

Codex's raw event streams stay in the author's untracked run directory. Their SHA-256s:

| Stream | SHA-256 |
| --- | --- |
| run A | `9a591af8151414696d30316d5cca21e878895e53dc4ca1da4c8ed39c8ad7ba4c` |
| run A resumed | `f5df3a083c22ed6e825cc8ebd4df2cd950e4290d897945cd168c9125109a4111` |
| run B | `c64063324462e6e1ed8ce95a0aff02dc7fd1723f0936bfd7e68c14cbfe14e680` |
| I-2 (a) | `0c3b1e108b911cb36cf1969b4911267a9bd2a3a50f666af5459276c5b42f93e9` |

## Limits

The first record's limits hold unchanged:
- **Sizes:** the stand-in's, not `o200k_base`'s.
- **Codex:** one build and one model.
- **Grouping:** only the conservative grouping.
- **Not exercised:** compaction and forks.
- **`codex exec resume`:** it started a new UPMS session.
- **Not here:** I-2 (b) is increment 13's.

These checks do not reach the second repairs' other behavior; the suite's tests and mutants cover it, not Codex:
- the send-control boundary of F-I8BR-01: a failed `begin_send` or `end_send`, and an operation code outside I-78's set;
- the positional `op` of F-I8BR-02;
- a cut result's `budget.omissions` and continuation.

## Scientific checks

- **Findings:** none material to D1 or D2.
- **Realized results:** this run produced the results above. Its null envelope covers:
  - I-1's grouping and exposure edges;
  - I-2 (a)'s tool result, event stream, release count and failpoint;
  - the shape of run A's expansion result.

  It does not cover sizes, latency, the model's behavior beyond the tool calls, or retrieval quality.
- **Variants:** one attempt on this source, reported whatever its outcome; there was no selection and no held-out data. The first record discloses its three attempts.
