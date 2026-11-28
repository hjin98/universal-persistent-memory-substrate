# UPMS Owner Questions, Set 18: Increment 11a after Astra's round three (28 November 2026)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions and corrections, not decisions

This set follows set 17 (`UPMS_Owner_Questions_17_2026-11-28.md`, sha `4c23be6c…`). It is a new file because set 17 is frozen. Set 17's §5 "Now" and §7 describe a design that `a86cd4a` withdrew. This set gives the design at the 11a tip and the items raised since. Set 17's §1–§4, §6 and §8 stand as written. Nothing here is ratified by implementation or by review.

**Status.**

| Item | State |
| --- | --- |
| 11a branch | `upms-increment-11a` at `4f73e41` (worktree `.dev/wt11a`; not merged). At `4f73e41` the 11a modules ran 76 tests OK and 16 of 16 targeted mutants were killed; a Claude round (not independent) and the whole suite at `4f73e41` follow |
| Claude rounds twelve and thirteen (not independent) | Round twelve: NO-PASS (23c5efe). Round thirteen: PASS, with R13-1 and R13-2 to fix or state (a4f2e38). Both are repaired in `f01af69` |
| Runs at `f01af69` | Whole suite: 957 tests OK. Every `c11a` mutant: 72 of 74 killed by their intended tests. The other two are dispositioned at `8a53773`: one test strengthened, one mutant equivalent |
| Astra, independent round three | NO-PASS (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_3_Astra_Review.md`, 66597e9). Its new F-I11AR3-01 and -02 are repaired at `4f73e41`; its two remaining blockers are owner items (§4) |
| 11b branch | `upms-increment-11b` at `9bbf4ec`; waits for set 17 §6 (the merge) |

## 1. Correction to set 17 §5 (SC-R10-B): the design at the tip

The question in set 17 §5 stands: does the engine cap cover query inference, and is it per build or per request? Its "Now" paragraph is superseded:
- **The design at the tip.**
  - The cap covers inference. The vector is computed inside the window's execution, after the exact routes, from what they left (at most the 1 s foreground limit), so it never starves them.
  - **No query vector is cached.** The 60 s cache was withdrawn, since round twelve found a process-wide cache at odds with core §14.2's plaintext rule.
  - **No proposals-only window exists.** When the cap cuts the inference in the first window, a shrunk window still at the first cursor may serve the proposals (token `q`). Otherwise every later window says that the proposal window evaluated no similarity (`first_window_unevaluated`, token `x`).
- **Unchanged.** Each build, including a reassembled one, still runs under the whole cap, so a reassembled search can spend up to four caps.
- **What this means at orientation (0.2 s).** A search whose exact work plus inference exceeds the cap gets no similarity proposals at all, and says so in every window.
- **New stated limit (R13-1).** A page of a window whose vector was served recomputes the vector under the cap. If the timing changed, the page is refused, and the search must start again (`search_projection_changed`). A page of a window that had no vector replays that window's reason without a new inference (token `v`, a closed set: the cap's cut, a capture in progress, a saturated worker, a model error).
- **Question (in addition to set 17 §5's):** accept R13-1 as a stated limit, or require pages to reproduce a served window's proposals. That would need a request-scoped vector store under core §14.2.

## 2. Correction to set 17 §7: readings proposed since set 16

Proposed for a D4 0.52 note, as recorded in `src/upms/README.md` at `4f73e41`:
- **I-204.** One engine cap per build covers the inference, computed after the exact routes. No query-vector cache. Pages replay a missing vector's reason (token `v`) and recompute a served vector under the cap (R13-1); a page's fingerprint binds the similarity projection, so a page whose recomputed vector differs is refused (F-I11AR3-02). Internal tokens are counted only for an inference that started. Only a timeout within 5 ms of the deadline counts as the cap's stop.
- **I-207.**
  - **Halving.** A budget stop while the first block is evaluated halves the first block and continues at the same cursor (token `b`). A stop in the window's fixed work is not halved.
  - **Proposals.** They are served by the first window, or by a shrunk window still at the first cursor (token `q`). Past the first cursor no window serves proposals; each later window says what the proposal window evaluated: `first_window_unevaluated` (token `x`) when it read no A segment, `first_window_partial` (token `y`) when it read part of the tier, `first_window_only` when it evaluated the tier (F-I11AR3-01). This replaces set 17 §7's "proposals owed to the next window" and "one proposals-only window".
- **I-208.** Readable records whose key the reader cannot read are reported as one counted part, and the coordination count is a lower bound. Unchanged from set 17.
- **I-212.** The `plan_ref` re-issue of set 17 §3. Unchanged.

**Question:** do you accept these readings as the D4 0.52 note's content, subject to set 17 §2–§5 and §1 above?

## 3. Past the first cursor, no similarity (D4 §16, D2 §7.3; I-207)

Rounds ten, eleven and twelve each found a new defect in the machinery that owed similarity proposals to a window past the first cursor. Following SSDP's guidance on recurrence, `a86cd4a` withdrew that machinery rather than repair it a fourth time. The result is a semantic choice the owner should see:
- A search whose first window could not evaluate similarity, for example because of the cap at orientation or a capture in progress, never gets similarity proposals in any later window.
- Every later window says so.

**Question:** accept this as the 1a-core behavior, or require a later route to similarity, for example the caller's re-issue at a larger class (set 17 §3).

## 4. Astra's round three: what blocks 11a now

Astra's independent round three (66597e9) is a NO-PASS on three grounds. Two of them are owner items, so a fourth Astra round can pass only after you rule on them.
- **F-I11AR3-01 (new, blocking), repaired at `4f73e41`.** When the query vector succeeded but no A tier was ready, later windows reported "first window only" and named no omission. Now a proposal window that read no A segment counts as unevaluated for every later window (token `x`). One that read part of the tier counts as partial for them (`first_window_partial`, token `y`), whether or not it served proposals. An evaluated window without proposals is unchanged.
- **F-I11AR3-02 (new, nonblocking), repaired at `4f73e41`.** A page's fingerprint now binds the similarity status, its reason and each exact item's similarity matches. So a page whose recomputed vector failed is refused even when the window served no proposal.
- **F-I11AR2-03, orientation (blocking): set 17 §2 (SC-R10-A) and §3 (`plan_ref`).** Astra sustains the challenge. It measured 1,613 to 1,831 reference tokens for a one-item orientation answer, against orientation's limit of 1,500. It finds the `plan_ref` recovery "materially better" but still a proposed contract extension: "Merely describing the failure as a limit does not close F-I11AR2-03." **Claude's recommendation is unchanged:** option (a) of set 17 §2, counting only memory text as content.
- **F-I11AR2-05, the terminal window (blocking): set 17 §4.** Astra reproduced the case: a fixed per-block segment cost above the cap shrinks the first block to one group and then ends with no continuation. Its bounded repairs:
  - resumable fixed work;
  - an authorized recovery or escalation that keeps the remaining matches reachable;
  - your explicit acceptance of the terminal outcome.

  **Claude's recommendation:** accept the terminal outcome as a stated budget limit for 1a-core, with one next call that escalates the re-issue (set 17 §3) to the next larger class where one exists (D4 §10.6). Resumable fixed work would need segment-level resumption inside an evaluation, which is a D3/D4 change larger than this increment.
- **SC-R10-B (set 17 §5, as corrected in §1).** Astra finds including inference "acceptable pending clarification". It adds that "the per-build interpretation cannot establish a per-request hard-cap claim without an owner ruling."
- **Confirmed by Astra:** F-I11AR2-01, -02 and -04 are repaired for their counterexamples. The `c11a_r7_hidden_count` equivalence holds within its observation model, and the strengthened clamp test is meaningful.

**Question:** rule on set 17 §2, §3 and §4 (and §5). Claude will not ask Astra for a fourth round of 11a before you do.

