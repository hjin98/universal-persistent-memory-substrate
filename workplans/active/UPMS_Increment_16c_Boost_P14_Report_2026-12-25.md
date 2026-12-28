# P14 · Deletion barrier · 25 December 2026

Implementation for independent review under SSDP 7.2.1. Input `UPMS_Increment_16c_Boost_P4_Sol_Review_2026-12-25.md` (SHA-256 `debaaa95f1ba7c14e99b634afd87b5dccd89b1c44098ff4e7512317de04ab285`). Verified the D-209 through D-212 and D-214 through D-216 hashes for D4 0.85, evidence 1.89 and amendments 1–6. No acceptance decision.

## SERIOUS CHALLENGE · Two D4 decisions

- **F-B5-01.** A readable rendering purged with its source defeats the cancellation hour. Proposed for §12.6 and R-12: “For an explicit deletion, a scope is wholly deleted if every live revision there readable by the requester at evaluation is in the exact purge set, including copies purged with a named source, while the size threshold counts only explicitly named revisions.” Classification remains open.
- **Hidden frontier.** Adding 1,000 private copies hid a readable citation with truncation false. All 1,001 units remained bound. §12.6 lists readable effects, §16 bounds discovery and X5 requires coverage of cuts. None fixes which units spend the preview budget or how to signal a private cut. The T84 expected failure exercises the omission. Proposed §12.6: “Charge the 1,000 places in the preview only to readable entries, including readable targets, bind the full purge set independently, always disclose the traversal limit and treatment of unreached derivatives as affected, and flag truncation only when a readable effect is known to have been omitted.” Traversal and disclosure need an owner ruling.

## Barrier work

**F-B5-02.** One SQL statement groups direct, A source and edit-link hits and E2 citations by revision. It retains every matching tier and fetches positions by identity before the full shared join. Ordered distinct segment and scope pairs, fence and schema are preserved. **F-B5-03.** T168 adds 350 private events, a survivor past two fetches and a tier, range and continuation oracle. Original work was 45,165 record fetches against a limit below 750. P14 passed.

I produced, ran and reviewed synthetic PostgreSQL results for two stores seeded by size. Each has all four hit types and 30 mixed segments. Old and new ordered pairs agreed on all 44 selections across both statistics states, including overlap and duplicate inputs.

| Extra records | Statistics | Original ms | P14 ms | Record fetches, original → P14 |
| ---: | --- | ---: | ---: | ---: |
| 10,000 | Fresh inserts | 147.31 | 2.84 | 156,832 → 5 |
| 10,000 | Analyzed | 127.08 | 2.60 | 156,832 → 5 |
| 100,000 | Fresh inserts | 1,790.34 | 12.81 | 1,743,920 → 5 |
| 100,000 | Analyzed | 1,053.13 | 12.88 | 1,743,920 → 5 |

Single old-then-new client executions per cell, shared host. At 100k the candidate still read 33,334 renderings and 66,668 declarations. Segment reads rose from 24 to 120 before ANALYZE and stayed at 30 afterwards. Null envelope limited to these synthetic fixtures, pair checks, plans and assertions. No full-hour, concurrency-tail or real-data qualification.

## Checks and limits

Deletion ran 45 cases with 43 passes, F-B5-01 skipped and T84 expected to fail. Both proposals were also run explicitly. The independent survivor passed. The sole readable rendering produced `serving_blocked` instead of `scheduled`. All 84 rebuild cases, the 100,000-unit barrier and the 1,000-event scheduling case passed. Default T168 requested eight deletions in 1.80 s and purged them in 19.82 s.

Five behavioral variants: original, candidate and three single-edit descendants. Six source builds counting an alias change. No tuning, agents or independent review. Adapted the old A anchor and qualified the citation column. `--check-anchors` passed all 2,420. Isolated copies killed `p14_all_records` (12,080 fetches), `p14_no_link` (missing pair) and `p14_first_fetch_only` (wrong delay).

The pinned environment was one level higher. Early socket overflow, a misquoted scratch alias that let fixtures use system temporary storage, a model path containing parent components and a malformed retry selector required relaunches. A physical scratch path fixed the routing fixture failures (69 passed).

D1 1.22 F-46, F-49 and F-53, D-209, local decisions, P4 and amendments were checked for private counts and omissions, destructive target errors and D2 exact-selection conflicts. The omission challenges F-46. F-53 raises a confirmation tension for private copies explicitly bound under §12.6. D-209 concerns waiting spans. D2 1.18 and D-208 were unavailable beyond local references. No recorded conflict found for the rewrite. The excluded skill location left the supplied protocol instructions as the working guide.

**Runs.** 1,144 distinct test names in 35 modules, including retries. The initial batch recorded 205 errors including setup. Every blocked class ran on retry. The standby startup timed out in combined runs and passed alone. Four other assertions remain red.

- Both X25 queue-order failures and RL1 refusing to disable a lost replica during recovery match F-T1-01/02. The in-process order failure reproduced with the original statement.
- V42 received English at 1.0 instead of undetermined at 0.75 on both versions. F01 discovery pagination hit `budget_limited` in a batch and passed alone on both versions.
- Skipped X31(d) second UID, full W18 growth and predecessor records without an export. One compatibility-ABI subcase could not trap its syscall. No socket skip. Fixture sentinels reported zero real-host probes.

## Changed files · SHA-256

- `src/upms/deletion.py` `36cbab2b64829bdb1afd5712ea6b9ef052bc115037127ad06f8609647f8efe00`
- `tests/test_deletion.py` `38c60e0ecbe85f55dadd560bf05519ab03b0a6c5dcf6bbdeabc7c97a2fdf8cae`
- `tests/review_mutants.py` `a651d4d1f15a8dba687a6e085042ad1ff5cf37a8fdc4012e9072bc839d8af082`
