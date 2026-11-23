# UPMS Slice 1a-core Increment 8b: Development Checks I-1 and I-2 (a) Through Codex

22 November 2026 · run and recorded by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · a development record, not qualification: evidence 1.53 §5's integration cases I-1 and I-2 close as qualification at increment 20 (workplan candidate 4, §4.1)

## What ran

The harness is `tests/devcheck_codex.py`, at the SHA-256 given in the increment 8b review request. It ran in the owner's terminal, which allows Unix-domain sockets, against the increment 8b source as submitted for review: the tree whose SHA-256 under the mutant runner's rule (`tree_digest` in `tests/review_mutants.py`) is `cdef31d487b1d0aa23ea676e6a7e6e39c6921a01dde3c820badd60e7eb66c938`, the same tree as the c8b mutant run. It:
- provisioned a fresh instance with `upms init` under `/tmp`, removed again at the end;
- started `upmsd` with the stand-in sizer (`UPMS_TEST_SIZER=stand-in`), since the pinned tokenizer file is absent (reading I-74);
- ran `codex exec` with `upms-mcp` as its only MCP server.

The Codex configuration was:
- **build and model:** `codex-cli 0.166.0`, model `gpt-6.2-sol` at reasoning effort `low`;
- **user configuration:** not loaded (`--ignore-user-config`);
- **approval:** the UPMS tools approved in advance (`mcp_servers.upms.default_tools_approval_mode = "approve"`, `approval_policy = "never"`);
- **sandbox:** read-only.

## Results

The record is `tests/devcheck_result_increment_8b.json` (SHA-256 `268829dd2e7c8404a0f657d6bf5e97f8e03ea6aba192834b0ef9ed226a39008c`), from the run of 04:18:17 to 04:18:58 UTC on 23 November.

**I-1, session identity under the conservative grouping (D-177): pass as a development check.**
- **The runs:**
  - Codex run A saved a note and expanded it;
  - run A was resumed (`codex exec resume`, the same Codex thread) and saved a second note;
  - a separate run B, another thread, saved a third.
- **Sessions and notes:** each run started its own `upms-mcp`, which opened one UPMS session. The three sessions are all in the owner's one context-sharing group, `all-sessions-of:<owner>`. Each note carries one `exposed_to_session_releases` edge naming that group.
- **Releases:** run A's expansion recorded one content release. Each of the three acknowledgements recorded a size-only entry.
- **Integration identity:** Codex identified itself at `initialize` as `codex-mcp-client 0.166.0`, recorded as each session's integration.

**I-2 (a), release before send: pass as a development check.** `upmsd` was restarted with `UPMS_TEST_FAILPOINTS=release.before_commit=fail`, and Codex was asked to expand run A's note.
- **What Codex saw:** exactly one `upms_expand` call, whose tool result was the single text item `{"error":"release_unavailable"}`. Codex's final message was that text.
- **No leak:** the note's text appears nowhere in Codex's event stream.
- **No release:** the count of content releases was 1 before the call and 1 after.
- **The failpoint:** `upmsd`'s log shows `failpoints_armed names=release.before_commit` and `failpoint name=release.before_commit`.

Codex's raw event streams stay in the author's untracked run directory. Their SHA-256s:

| Stream | SHA-256 |
| --- | --- |
| run A | `42620378cdc2d95db2e312a48bbea7f8031355bf3a83a4755a103e9cc91b306b` |
| run A resumed | `385fc610719a11b1b38ce81e0c9d5463df007b507622ac20488f64a1b8e720cb` |
| run B | `53d463fc59c09cb55e9db044246f9de49afec23626d297a9920939e55209eac1` |
| I-2 (a) | `0fd3b9b3747811995cfb3c20a77f61668824307ed246e9bd0d1109930434e422` |

## Attempts

There were three attempts; this record reports the third.

- **First, 22 November, 14:47:02 to 14:47:38 UTC (failed on the harness).**
  - **Tool approval:** it ran under `approval_policy = "never"` without approving the UPMS tools in advance, and Codex declined every UPMS tool call as needing approval. Its three sessions were in the one group, and no note was written.
  - **Query order:** the harness then queried the database after `upmsd`, which had started the cluster, had stopped it.
  - **Repairs:** the second attempt adds the per-server approval setting and queries while `upmsd` runs. No product code changed between the first and second attempts.
- **Second, 22 November, 14:49:22 to 14:50:14 UTC (passed on earlier code).** Both checks passed, with the same outcomes as below. That code predates two later changes, so this record does not rest on it:
  - the repair of migration 7's kind CHECK, which had dropped the backup and restore kinds;
  - 8a's review repairs.
- **Third, 23 November (reported here).** It ran on the final source, with the harness unchanged since the second attempt. Its outcomes match the second's: the same tool calls, groupings, release counts and I-2 (a) result.

## Limits

- **Sizes:** they are the stand-in's (`stand-in/regex-v1`), not `o200k_base`'s. No size claim follows from this run.
- **Scope:** one Codex build and one model. Only the conservative binding was exercised; under it every session is in one group whatever Codex's own identity does. Compaction and forks were not exercised. `codex exec resume` continued the Codex thread but started a new `upms-mcp`, so a new UPMS session: the conservative rule's expected behavior, not a test of per-session identity.
- **Not here:** I-2 (b) needs a barrier-committing operation and is increment 13's.

## Scientific checks

- **Findings:** none material to D1 or D2.
- **Realized results:** this run produced the realized results above. Its null envelope covers:
  - I-1's grouping and exposure edges;
  - I-2 (a)'s tool result, event stream, release count and failpoint.

  It does not cover sizes, latency, the model's behavior beyond the tool calls, or any retrieval quality.
- **Variants:** three attempts, as above. The first two differ in the harness, and the choice between them was whether the tool calls reached UPMS. The third differs from the second only in the product code, and the reported attempt is the latest on the final code, not a choice by outcome. There was no held-out data.
