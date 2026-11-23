# UPMS Slice 1a-core Increment 8b: Development Checks I-1 and I-2 (a), Rerun on the Repaired Source

23 November 2026 · run and recorded by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · a development record, not qualification: evidence 1.53 §5's integration cases I-1 and I-2 close as qualification at increment 20 (workplan candidate 4, §4.1)

This record reruns the checks of `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_2026-11-22.md` (the first record, unchanged) on the source repaired after Astra's first review of increment 8b. It reports one attempt.

## What ran

The harness `tests/devcheck_codex.py` is unchanged since the first record (SHA-256 `a12cb1d1c97ed86997d6a9ef834ccd4ad9f61aed67ea48f44066c9ef8bd83428`). It ran in the owner's terminal, at the lowest CPU priority, against the repaired source. Under the mutant runner's rule (`tree_digest` in `tests/review_mutants.py`) that tree's SHA-256 is `73616564946d2a0941bf4df6f8a46043b0c32b89771676414995f713082913ee`, the same tree the repaired c8b mutant run, the suite and the Unix-socket run used.

The setup, the Codex configuration and the questions put to Codex are the first record's:
- `codex-cli 0.166.0`, model `gpt-6.2-sol` at reasoning effort `low`;
- user configuration not loaded;
- the UPMS tools approved in advance, `approval_policy = "never"`;
- a read-only sandbox;
- `upmsd` with the stand-in sizer (`stand-in/regex-v1`).

## Results

The record is `tests/devcheck_result_increment_8b_repair1.json` (SHA-256 `df61b1ac9ed553e135d96c8b3ba94ac9287636eea5393d4dd3d908ac0d35d057`), from the run of 06:35:30 to 06:36:44 UTC on 23 November.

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

**What the repairs change in what Codex received.** In run A, `upms_expand`'s tool result has three text items: the envelope (with `content_parts: ["memory_result", "rendering"]`), the `MemoryResult` JSON and the rendering. In the first record it had two. The JSON's `continuation_token` is `null`, since the note fits. Codex completed the run on the three items. The outcomes of I-1 and I-2 (a) are otherwise the first record's.

Codex's raw event streams stay in the author's untracked run directory. Their SHA-256s:

| Stream | SHA-256 |
| --- | --- |
| run A | `c401f000138c61cbdefe6f2afbabe52417d36429a2f67a95cf0dc52e1e29b97a` |
| run A resumed | `8829d0c8e7fbd3ebfadffb5a25a184746ca4d7cb1ed7fdfed690762826ad252f` |
| run B | `6c78ae06ec5528b2371c7431afba1dd644051b41585a461b4c6595f86af37c8b` |
| I-2 (a) | `e3018f26c1a20cd9be1149f7a4e8bf4222e61ddf9050245a2d805f0164fecc42` |

## Limits

The first record's limits hold unchanged:
- **Sizes:** the stand-in's, not `o200k_base`'s.
- **Codex:** one build and one model.
- **Grouping:** only the conservative grouping.
- **Not exercised:** compaction and forks.
- **`codex exec resume`:** it started a new UPMS session.
- **Not here:** I-2 (b) is increment 13's.

The repaired behavior these checks do not reach is covered by the suite's tests and mutants, not by Codex:
- containment;
- record classes beyond M;
- refusals of malformed arguments;
- the unbound process handle.

## Scientific checks

- **Findings:** none material to D1 or D2.
- **Realized results:** this run produced the results above. Its null envelope covers:
  - I-1's grouping and exposure edges;
  - I-2 (a)'s tool result, event stream, release count and failpoint;
  - the shape of run A's expansion result.

  It does not cover sizes, latency, the model's behavior beyond the tool calls, or retrieval quality.
- **Variants:** one attempt on this source, reported whatever its outcome; there was no selection and no held-out data. The first record's three attempts are disclosed there.
