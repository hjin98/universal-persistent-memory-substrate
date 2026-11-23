# UPMS Slice 1a-core Increment 13b Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), Opus 5.5. I am the independent "(Claude)" reviewer of `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Repairs.md`, whose hash `db7a65ee573bc5cc4972e15e1304f071dd0afaf5869495494ba050fc414dfedf` I verified.
- **Harness:** Claude Code, read-only subagent. I wrote, created, renamed and deleted no file, and ran no test or program that writes. I used only `sha256sum`, `grep`, `sed` and read-only `git -C .dev/wt13b log/status/diff`. As the coordinator permitted, I read Astra's first review.
- **Date:** 23 November 2026.
- **Subject:** `.dev/wt13b`, branch `upms-increment-13b`, commit `c5a1010`, which follows `77f86d4`. The worktree is clean. The delta touches 8 files, +251/−60.

## 2. Files and hashes checked

Every hash matches the request's table.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b.md` | `b5594e9be4ed9c049a611c8d4478d72c8b57620266c73a4d11aa8328a3d41632` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Claude_Review.md` | `237b94853616772751cec58b7d7086259faa898734d5d71bce8bb8b5b50ef601` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Astra_Review.md` | `335cbfd02061141c4e2b3a122390cc8f50fec30f24ead388469c7f1a384edbde` |
| `.dev/runs/s13br1/brief.md` | `6579e13ee5eef7e9191a8ccb57c459fd362942854d7c0a48105961523b9115e2` |
| `.dev/runs/s13br1/report.md` | `0eed511c5c7157d173a2e6695e92960ae76f44e3960cd385c4d13ea160454931` |
| `.dev/wt13b/src/upms/README.md` | `960841b78f9334de4d9bb2a121b35e33cad4847b3b644d0bba862dd5fdc0db5a` |
| `.dev/wt13b/src/upms/coordination.py` | `ac544e1003ac934fdd46ee2cfd8533bfd5e9c6f2b8b7aa3c72bccd6ff31eea41` |
| `.dev/wt13b/src/upms/history.py` | `62cd7be00826899cd4750031c346ae8c0c91e8fc3a09b06bcc96feff17da6fb8` |
| `.dev/wt13b/src/upms/lifecycle.py` | `92fc89cd6cf19c1f34ed33301a66128ddf989758e2c0fb27281c5d034e9ac8c8` |
| `.dev/wt13b/src/upms/logged.py` | `0cd96e25f4ca6c5cecdea7ee481ccc2a61eeb42225134e963dffe6392032c63a` |
| `.dev/wt13b/tests/README.md` | `064104ea0976800ab715c5dc2f91f877ebb8fa5997e5580a023414cab670b692` |
| `.dev/wt13b/tests/review_mutants.py` | `1b0784da156215a73c946f24afbe438b68d20b1c5df1fc69f4ff70c179f4694f` |
| `.dev/wt13b/tests/test_lifecycle.py` | `710998da1c7ffd12925ae2b7f691f9648014e05a1b45e0a32efd53564d21647a` |
| `.dev/wt13b/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |
| `.dev/wt13b/src/upms/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |
| `.dev/wt13b/src/upms/overview.py` | `c899d5a64d369b45967b64872b44c9573291e4c3ce8bcd89188ae42a137ab953` |
| `.dev/wt13b/src/upms/db/migrations/0014_lifecycle.sql` | `9c0d5c4088ef594d254e6ee8eb52beb1f0e919ce64e883be3b8312b53b298780` |

## 3. SERIOUS CHALLENGE

**I raise none.**

**SC-I13B-A01 (V-12's restart oracle).** My disposition is unchanged: it is an evidence wording defect, routed to the evidence owner, not a SERIOUS CHALLENGE.
- Astra sustains it, and I-127 now records both positions accurately.
- The fixture keeps both observation points: neither half before replay, both halves after an ordinary restart.
- It is now stronger. `tests/test_lifecycle.py:445` asserts that the stage survives before the restart (`stage_count() == 1`).
- The new `c13b_redaction_split_transaction` realizes the split-transaction negative case that Astra's bounded resolution asked for.

The owner still has to settle the V-12 wording.

## 4. Disposition of my first-round findings

| Finding | Disposition |
| --- | --- |
| **F-13B-C01** (quota refused barriers) | **Repaired for redaction; over-repaired for correction with a replacement** (see N-1). <br>• The `_quota` calls are gone from `Barrier._event` and `Barrier._coordination` (`lifecycle.py:327`, `:345`, in the old numbering). <br>• `quota_exceeded` is gone from `VOID_REASON` (`logged.py:79`). <br>• I-128 names the step-3 revalidations that keep `capture_rejected → schema`: checkpoint rebuild `_limits`, and rendering edit `parse`/`authorize`. That matches the code. <br>• **Test:** `QuotaBarrier.test_C01_…` checks that a capture is refused at a full quota while redaction, event correction and coordination correction apply. It would fail without the repair, and `c13b_barrier_quota` reintroduces the check. |
| **F-13B-C02** (redaction frame provenance) | **Repaired.** <br>• **The frame:** `lifecycle.py` (the `if copied:` branch) opens the original's sealed frame and reseals it under the replacement's key. It copies every column of `canonical.context_frame` (`0001_canonical.sql:285-299`): `session_id`, `session_unknown`, `frame_time`, `time_zone`, `frame_scope`, `preceding_turn_refs`. Corrections keep the synthesized frame. <br>• **Declarations:** `declarations_state` is the original's, the rows are dropped, and I-122 records it. <br>• **Test:** it is discriminating. The original is written through the MCP session and the redaction goes through the CLI, so a synthesized frame would differ in speaker, session and time. `c13b_redaction_synthesizes_frame` would be killed. |
| **F-13B-C03** (checkpoint redaction refused) | **Recorded** in I-122, and field-level redaction is routed to D4. Accepted. |
| **F-13B-C04** (current revision only) | **Recorded** in I-122, with byte removal from earlier revisions deferred to deletion at increment 14. Accepted as a limit. |
| **F-13B-C05** (proxy mutants) | **Repaired.** <br>• `c13b_stage_expiry` makes `expire_stages` a no-op. The `redact.after_stage` subtest's post-restart `stage_count() == 0` kills it. <br>• `c13b_redaction_split_transaction` publishes the replacement in a committed `internal` transaction before the hook. Before restart, history then shows two revisions and the stage is consumed, so it is killed. <br>• This is the true two-transaction fault, and it also answers Astra's F-I13B-A03. |
| **O-1** (inspection-route release) | Recorded in I-123, including the invariant a future archive transition must keep. Accepted. |
| **O-2** (acknowledgement pending in history) | Recorded in I-124. Accepted as a limit. |
| **O-3** (checkpoint fallback under suppression) | Recorded as I-129 and routed to D4. Accepted. |
| **O-4** (tool-budget margin) | Recorded in I-126: 19 stand-in tokens of margin, with the pinned tokenizer and real-client qualification still to run. Accepted as a limit. |
| **O-5** (eligibility latency) | Recorded as I-130. Accepted as a limit. |

**Astra's first-round findings, as they bear on the request's question 4:**

**F-I13B-A01 is repaired.** `history._body` builds decision fields through the shared `coordination.decision_projection`. That function is a behavior-preserving extraction of the hub's formatter; I compared the old and new `projection_rows`.
- **Where the fields appear:**
  - at `full`, on each revision;
  - at `excerpt`, on both comparison sides (`old_decision`, `new_decision`), including the retraction comparison.
- **Release accounting:** its support goes into `used`.
- **Eligibility:** labels are judged on the inspection route, consistent with I-125.
- **Paths I traced that release decision text:** `full`, `excerpt` and retraction `excerpt`. None releases decision text without the fields. `index` releases no text.

**F-I13B-A02 is repaired.** A `payload_unavailable` result is carried per revision (`availability`) and per comparison side (`old_availability`, `new_availability`). It is distinct from redaction withholding: HIST-1 asserts that no `availability` appears on the redacted row.

## 5. New findings

### N-1 (Medium, blocking): a correction with a replacement now bypasses the scope quota without bound

**Location:** `src/upms/lifecycle.py`, `Barrier._event` (around line 342) and `Barrier._coordination` (around line 325). The quota checks were removed for every barrier write, including the *new content* of a correction's replacement. This follows the repair my first review specified: I wrongly extended the exemption from the barrier itself to the replacement's bytes.

**The two contracts:**
- Core 6.29 §8.6 reserves capacity for the correction *barrier*.
- Core 6.29 §8.6 also says that at quota "new nonessential capture is refused before acknowledgement". D4 §16 says "never accept and drop".

The barrier part of a correction, withholding the old revision, needs no new bytes: a retraction establishes it. A replacement's text is new content, and nothing in the barrier needs it.

**Counterexample:**
1. The scope is at quota, and an agent session holds the default grant (`write_own`).
2. `save_note` is refused `quota_exceeded`.
3. The session instead calls `upms_correct{target_revision: N_k, replacement: <text up to the 1 MiB capture limit>}` on its own note, then again on the new current revision N_{k+1}, and so on. Each replacement keeps the session as its writer (`session_id = actor_session`), so it remains the session's own record.
4. Every call applies.
5. Canonical storage grows by up to 1 MiB per call with no bound. Each old revision is retained as history, and nothing purges it.

Disk admission is not built in this slice (I-31 covers archives only; §16's capture wiring arrives at increment 16). Even once it is, D4 §16 lets barriers continue below the reserve. So nothing bounds this path.

The repaired test (`test_C01_…`, correcting "corrected event" and "corrected commitment" at full quota) and the mutant `c13b_barrier_quota` both encode the over-repair.

Redaction is not affected. Its copy is never larger than its original, and the original goes to the deletion lifecycle. Retraction writes no payload. Suppression and controls carry no payload bytes. **N-1 is the only path by which a write that is not needed for a barrier escapes the quota.** It is not narrow: any session can reach it, in a loop.

**Bounded repair:**
1. Keep the exemption for redaction and retraction.
2. For a correction with a replacement, check the scope quota against the replacement's bytes in `Barrier.prepare`, at step 1, before log admission. `quota_exceeded` is in `committer.TERMINAL`, so the refusal is stored unlogged, as for capture, and §14.1 needs no void class.
3. Record a reading covering two points:
   - at quota, the correction barrier remains available by retraction, and by raising the quota;
   - a concurrent capture can overshoot the quota by at most one replacement between step 1 and step 3.
4. Change `test_C01_…`: at full quota, a replacement correction is refused `quota_exceeded` with nothing logged, while redaction and retraction apply.
5. Make the mutant remove the step-1 check.

If the coordinator reads core §8.6 as reserving capacity for replacement content too, that is a D4 gap: D4 §16 states no bound on barrier content. Route it to D4 rather than leave the path unbounded.

### N-2 (Low, limit to record): the copy's direct ancestry and ingestion identity differ from its original's

**Location:** `src/upms/lifecycle.py`.
- `_publish` adds `release.exposure_edge(txn, revision, session)` for the *redactor's* session.
- `_event` sets `source_message_id`, `source_revision` and `content_hmac` to `None` on the copy.

**How the copy differs** from the original beyond its removed bytes (request §3 item 3):
- **Exposure:** the copy carries the redactor's exposure edge, which overstates influence and is conservative for lineage exclusion. The original's exposure is reachable only through `redaction_of`.
- **Ingestion identity:** the copy has none. It is dropped to respect the unique key.
- **Owner:** `record.owner` is the redactor principal. That is the same human in this single-owner slice.

**Effect in 13b:** none observable. Re-delivery of the source message still deduplicates to the retained original.

**Repair:**
- Record a reading.
- Decide before increment 14 purges originals. A re-delivered source message must not re-capture removed bytes once the original's identity row is gone.
- Prefer copying the original's exposure edge over adding the redactor's.

### N-3 (Low, limit to record): some `full` history bodies are omitted without an in-band marker

**Location:** `src/upms/history.py`, `_body`.
- A revision of kind `rendering` (or control) returns `Body()`: no text, no `availability`.
- A checkpoint body strips its reference lists silently.

**Counterexample:** `get_history{logical_id: <a rendering>, detail: "full"}` returns rows without text, with `status: complete`.

I-124 records "detailed rendering presentation remain later work", but the response does not say so in band. This is the same class of gap as A02, for bodies that are withheld by design rather than unavailable.

**Repair:** mark such rows, for example `body: not_served_in_slice`, and mark stripped checkpoint references as `refs: see get_evidence`. Alternatively, scope HIST-1's `full` claim to events and coordination records.

## 6. Disposition of the revised readings

| Reading | Disposition |
| --- | --- |
| I-122 | **Accepted.** It now states the current-revision rule, the checkpoint refusal, the frame copy and the declaration state. N-2 should be added. |
| I-123 | **Accepted** (O-1). |
| I-124 | **Accepted** (A02, O-2). N-3 should be added. |
| I-125 | **Accepted.** Decisions in history now go through the shared projection, with their support in the release ledger. |
| I-126 | **Accepted as a limit.** |
| I-127 | **Accepted as a record of the reviewers' difference.** The owner decides the V-12 wording. |
| I-128 | **Not accepted as written.** "Correction and redaction draw on the capacity reserved by core §8.6" must be limited to redaction, retraction and the barrier itself; a correction's replacement bytes stay under the quota (N-1). The `capture_rejected → schema` mapping and its named step-3 checks are accepted. |
| I-129, I-130 | **Accepted.** |

## Decision: **NO-PASS** for increment 13b within its stated scope

The decision rests on **N-1** alone: an agent session can write unbounded content past the scope quota through repeated corrections with replacements. N-1 is not better stated as a limit. It leaves a reachable path around core §8.6's quota rule, and the repair is a step-1 check of a few lines, one changed test and one changed mutant. N-2 and N-3 are limits to record.

**What I checked and found sound:**
1. **C02:** the frame copy covers every frame column, the frame is resealed under the replacement's unit key, the declaration state is preserved, and the test discriminates between the two paths.
2. **Removing the quota checks:** they no longer block redactions, retractions or the correction barrier. No non-lifecycle path lost its quota check: capture's `_quota` is untouched in `capture.py`, whose hash is unchanged.
3. **History:**
   - every path that releases decision text carries status, decider, authority, purpose, display and labels, with their support released;
   - unavailable bodies and comparison sides are typed, and distinct from redaction;
   - the index layer releases no text.
4. **Regression:**
   - `projection_rows` gives identical output through `decision_projection`;
   - the anchor of `c13a_r3_unavailable_decision_loses_label` moved correctly with the refactor;
   - `_row` now raises `payload_unavailable` on a missing row. That is non-terminal, so the entry stays pending; before, it was an `AttributeError`;
   - `logged.py` changes by one line;
   - no migration changed.
5. **Mutants:** I traced the seven new or replaced `c13b_` mutants to their intended tests, and each would be killed by its intended assertion. Of the five that inject a defect, `c13b_barrier_quota` encodes N-1's over-repair and must change with it.

Any later PASS stays conditional on the full suite, the Unix run and every mutant being killed by its intended test.

## Closing answers

1. **Material findings.**
   - One blocking: N-1, the quota bypass through correction replacements. It arises from my own first-round repair specification for C01.
   - Two low: N-2 (the copy's exposure edge and ingestion identity) and N-3 (unmarked bodies at `full`).
   - All five of my first-round findings and O-1 to O-5 are repaired or recorded.
   - Astra's A01, A02 and A03 are repaired.
2. **Realized results.** I produced, ran and reproduced none. I reviewed the reported results as documents only:
   - 193 PostgreSQL tests, OK, 5 skipped, over seven modules;
   - 112 offline tests;
   - the anchor preflight, "544 mutant definitions, 0 invalid anchors".

   **Null envelope:** static review of the `77f86d4..c5a1010` delta and its context against core 6.29 §8.6 and §12.5 and D4 §§10.8, 12.1, 12.5, 14.1 and 16. Not examined:
   - live PostgreSQL behavior;
   - the Unix branches;
   - the full suite;
   - mutant execution;
   - disk-reserve enforcement, which is unbuilt;
   - the pinned tokenizer;
   - the real Codex client.
3. **Variants.** I evaluated none. I compared two readings of core §8.6 for correction replacements: quota-exempt versus barrier-only exemption. I chose the second on the text, and routed it to D4 if the coordinator disagrees. No selection rested on results.
4. **Recorded tensions against D1 and D2.**
   - **Relied on:** D1 F-3b (labels on withdrawn citations, now also in history) and F-31 (history never presents a later correction as what was held earlier).
   - **Searched for this round:** the first-round search, which covered:
     - D1 1.22 for F-3b, F-31, correction, redaction, suppression and "tension";
     - D2 1.11 for its lifecycle terms;
     - §6 of Astra's D1 1.22 review;
     - `history/SEMANTIC_EVOLUTION.md` (the D-83 entry);

     plus the D-123 surfaces of D4 §21 that A01 touches.
   - **Found:** no recorded tension defeating these uses. No new D1 or D2 reliance arises in this round.
   - **Not reached:** GitHub issues and owner conversations.
