# UPMS Slice 1a-core Increment 13b Second Repairs Review (Astra)

## 1. Reviewer and binding

**Reviewer:** Astra, OpenAI GPT-6 family, through the Codex harness.  
**Date:** 23 November 2026.  
**Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4.

This is the **additional, same-family review**. Sol and I share the OpenAI family; this does not satisfy independent, outside-family review. I read both second-round reviews and the repair briefs and reports.

**Subject:** `.dev/wt13b`, branch `upms-increment-13b`.  
**Candidate:** `88294491752529c9584b3557e2e3f939efb2d296`.  
**Parent:** `c5a1010c4c09d4dfeb6dcfb8e9d7a06c0d01f24d`.

The worktree is clean. The six changed files match the candidate commit. I wrote, created, renamed and deleted no files, ran no tests, and launched no agents. My anchor check parsed source and applied replacement strings only in memory.

**Decision: NO-PASS.** SC-I13B-A01 remains unresolved. Additionally, the replacement quota repair does not enforce its stated overshoot bound when several corrections accumulate during a log-copy outage.

## 2. Files and hashes checked

All **19 supplied hashes matched**.

Abbreviations:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt13b/src/upms/`
- `T/` = `.dev/wt13b/tests/`

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Repairs.md` | `db7a65ee573bc5cc4972e15e1304f071dd0afaf5869495494ba050fc414dfedf` |
| `W/UPMS_Slice_1a_Core_Increment_13b_Repairs_Claude_Review.md` | `e8e7f79c19d222faa35ffe52814080d49a5de50736030c6303fbcdce289f5795` |
| `W/UPMS_Slice_1a_Core_Increment_13b_Repairs_Astra_Review.md` | `ee527923e7f1ca2c39b9b445e881137adba3774ec393d065164517328eaf786a` |
| `.dev/runs/s13br2/brief.md` | `d2377dc1990386f459dfbf69d57b61d0034eaf3071da0679f96f7ccf173b5f79` |
| `.dev/runs/s13br2/report.md` | `93afc673b3acae7c23cc61d957aeb22db7a2278d16976791e4d8515a6ff2a3e1` |
| `.dev/runs/s13br2b/brief.md` | `0f40d4ed108cb8209921ddcc6e8a25d226c06fd1e9527d19cddb305507727382` |
| `.dev/runs/s13br2b/report.md` | `cc0c6ba01dac2d3c697ffac17390d6f78b5aa4ffe86ce5553d782e17ec0c4d30` |
| `S/README.md` | `e62ee856fc74c3339ef5dd2208e0f7d85788e5933867ccb3bee84ce1ccc44c90` |
| `S/history.py` | `456e725fc66525b71f33440d740f5929cc6ce429d99f1d06bc03e13e051d4bc2` |
| `S/lifecycle.py` | `601ea643d9384c7fac052f734b5cbb1f219f88e990cf61a38b0b96cfe27671ab` |
| `T/README.md` | `d6c572550074f94ff579b8239be17172c58cbdd4689501deb0e85916df3a096e` |
| `T/review_mutants.py` | `e67118f59cd954623e40e63a4eb5b1c8d26d045eac31309c0c1c1055b1c6b147` |
| `T/test_lifecycle.py` | `6872f3b185cc15f74d284c98c69635cdcc023ff3b332d9cb63dffc1cb9c9300a` |
| `S/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |
| `S/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` |
| `S/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |

Additional supporting files hashed and inspected:

| File | SHA-256 |
| --- | --- |
| `S/logged.py` | `0cd96e25f4ca6c5cecdea7ee481ccc2a61eeb42225134e963dffe6392032c63a` |
| `S/recovery_log.py` | `d2dcf0a110869c380f633c92351bcedc7d58d1543e36e629d85986af357cf493` |
| `S/checkpoint.py` | `a616a4dfb55a800e1a10a7d014f25d1b3c1d486f9c56513b95565bdbc33572bc` |
| `T/test_logged.py` | `4c1577ef6a6ee365ad3cc7416e4a12d6a5a81c9fad9406a4c7f7ebe4514e4e15` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `W/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |

## 3. SERIOUS CHALLENGE

### SC-I13B-A01 — Sustained

**Owner:** D4 evidence specification, reconciled with D4 recovery semantics.

**Locations:** evidence 1.53 V-12, line 237, and C-12.5-4, line 1004; D4 0.51 §14.2; `T/test_lifecycle.py:482–505`; I-127.

The counterexample remains:

1. The protected stage and authenticated operation entry survive.
2. Interruption between replacement insertion and barrier insertion rolls back the canonical transaction.
3. Neither half is canonical before replay.
4. Ordinary startup finds no outcome row and unchanged preconditions.
5. D4 §14.2 requires execution and decision, installing both halves together.

V-12 instead requires neither half after restart. The fixture explicitly expects both after ordinary recovery.

The implementation follows the recovery contract. Referral to the owner has not reconciled the contradictory evidence oracle. The bounded resolution remains to distinguish pre-replay rollback from completed recovery while retaining the split-transaction negative case.

**No new upstream SERIOUS CHALLENGE is raised.** The quota finding below concerns failure to realize the proposed bounded admission rule.

## 4. Disposition of previous findings and second repairs

| Finding | Disposition |
| --- | --- |
| **F-I13B-A01 — Unqualified decision history** | **Source repair retained.** Full history and both excerpt sides still use `decision_projection` and account for its support. The new marker branches do not bypass this logic. Runtime confirmation remains outstanding here. |
| **F-I13B-A02 — Silent unavailable payloads** | **Source repair retained.** Per-revision and comparison-side availability markers remain. Deliberate redaction withholding stays distinguishable from missing payload. |
| **F-I13B-A03 — Proxy mutants** | **Previous source-level disposition retained.** Stage-expiry and split-transaction mutations still change the claimed behavior. Intended kills remain required. |
| **SC-I13B-A01** | **Sustained**, as above. |
| **Claude N-1 — Replacement quota bypass** | **Partially repaired.** Ordinary replacement admission now checks quota before staging/logging, but pending corrections can reuse the same headroom. See F-I13B-R2-A01. |
| **Claude N-2 — Redaction copy identity** | **Exposure repaired in source and covered by a discriminating fixture.** Ingestion identity remains explicitly deferred to increment 14. |
| **Claude N-3 — Unmarked history omissions** | **Markers implemented and tested.** The checkpoint marker names a route that does not supply those references; see the nonblocking limit F-I13B-R2-A02. |

### Quota and stored refusal

`lifecycle.py:184–186` checks replacement quota before `Prepared` returns. `logged.py:194–213` catches the terminal refusal before staging or log admission and routes it through `_refuse_unlogged`; `committer.py` includes `quota_exceeded` among terminal errors.

The repair counts:

- event and rendering payloads as UTF-8 bytes;
- coordination replacements as the complete serialized replacement document;
- checkpoints with space for the maximum bigint-width watermark.

Redaction and retraction take different branches and do not call `_quota`. Suppression also does not acquire a quota check. I found no quota-induced refusal of these restriction paths.

The revised test checks event, coordination and checkpoint refusals, identical retry, changed-argument conflict, unchanged log entries, and three stored void rows without log positions. Querying operation `correction` is consistent with the actual logged-operation identity. The test-only fix is justified.

This fixture does **not** cover pending admissions, concurrent capture, or rendering replacement admission.

### Redaction exposure

`lifecycle.py:329–336` copies the original `exposed_to_session_releases` parent references, preserving their group and cutoff. Corrections retain their actor exposure path; the redaction control retains its own actor provenance.

`test_lifecycle.py:448–479` uses an MCP-authored original and CLI redactor, then compares the original and replacement exposure edges. Dropping the copied edge breaks the assertion. The ingestion-identity obligation is accurately recorded in I-131 and remains unimplemented.

## 5. New findings

### F-I13B-R2-A01 — Medium, blocking: pending corrections reuse quota headroom

**Locations:**

- `S/lifecycle.py:184–186`: quota checked only during preparation.
- `S/capture.py:171–183`: usage counts canonical payloads, excluding pending replacements.
- `S/logged.py:194–235`: preparation and append precede flushing and resolution of earlier pending operations.
- `S/logged.py:323–327, 348–366`: pending operations subsequently apply without repeating preparation.
- `S/lifecycle.py:272–287`: application checks target state but not quota.
- `S/README.md:370`, I-128: the one-replacement overshoot claim.

**Concrete counterexample — no concurrent threads are needed:**

1. A scope contains three distinct, current, writable notes. Its measured usage is `U`; set its quota to `U + B`, with `B = 1,024` bytes.
2. The online replica is enabled. Make only the recovery-log copy unavailable; canonical storage and staging remain available.
3. Submit one correction for each note, with distinct request identities and a replacement of exactly `B` bytes.
4. Each preparation sees canonical usage `U`, so `U + B <= quota` passes. Each stage and local operation entry survive; flushing fails with `recovery_log_unavailable{pending}`. No replacement becomes canonical yet.
5. Restore the log copy and retry the last request. `_resolve_before` applies the earlier requests, then `_resolve` applies the last.
6. The targets are distinct, so each expected revision still holds. All three replacements commit.
7. Usage becomes `U + 3B`: **the overshoot is `2B`, exceeding the stated one-replacement bound**.

With more distinct targets, the excess scales with the pending replacements. Ordinary capture can also consume remaining headroom during the outage.

The process-local `_lock` serializes calls but is released when an outage returns. It does not restrict the number of durable pending admissions. `recovery_log.py:365–371` expressly supports later entries queuing behind an unavailable copy; `test_logged.py:267–281` already exercises multiple pending entries.

**Why this blocks:** the second repair claims to replace the unrestricted bypass with quota admission and a bounded race. That bound fails in a supported outage/retry path. The full-quota fixture and quota-removal mutant do not discriminate this defect.

**Bounded repair:** enforce the claimed outstanding-admission bound using the existing pending-log state. Resolve prior pending replacement admissions before checking and admitting another replacement; while they cannot resolve, defer the new replacement before staging and appending it. Preserve redaction/retraction availability and stored-refusal semantics. Add a real-path outage fixture with distinct targets, retries/recovery, and an intervening capture, plus a mutant that bypasses this admission discipline.

A broader allowance for multiple pending replacements would require an explicit revised owner-approved bound and accounting rule. Changing only I-128 to acknowledge unrestricted backlog growth would not close N-1 under the supplied conservative reading.

### F-I13B-R2-A02 — Low, nonblocking limit: checkpoint marker names an unavailable reference route

**Locations:** `S/history.py:215–224, 245–290`; `T/test_lifecycle.py:332–353`; I-124.

**Concrete counterexample:** use the new N-3 fixture’s checkpoint, which contains `artifact_refs: [source]` and a confirmed-work `evidence_refs: [source]`, with no corresponding referent declaration. Full history removes both lists and returns `refs: see get_evidence`.

Calling `get_evidence` on that checkpoint does not recover those lists. `_evidence` enumerates spans, declarations, ancestry, prior revisions and renderings. It never reads the checkpoint document or its reference lists. Capture does not materialize those lists as ancestry edges.

The new test asserts the marker and omission but never follows the advertised route.

**Bounded repair:** use a truthful omission marker that does not promise `get_evidence` supplies these lists, and update I-124 and the fixture. If retaining the route promise, implement an authorized, release-accounted checkpoint-reference projection and test it end to end.

**Disposition under D-147:** this is better treated as a display/inspectability limit than as an additional blocker. Omission is now visible; no reference disclosure or payload loss is established. The route claim nevertheless needs correction.

## 6. Revised readings

| Reading | Disposition |
| --- | --- |
| **I-124** | Body markers accurately describe rendering/control omission. Checkpoint reference omission is visible, but the `get_evidence` direction is unsupported: F-I13B-R2-A02. |
| **I-128** | Byte accounting and terminal unlogged refusal match the source. **The one-admitted-replacement bound is false:** F-I13B-R2-A01. The §16 policy question remains with the owner. |
| **I-131** | Supported for exposure copying. The ingestion-identity omission and increment-14 obligation are accurately recorded; neither is closed by this review. |
| **I-127** | Still accurately records the reviewers’ disagreement; it does not resolve SC-I13B-A01. |
| **I-122, I-123, I-125, I-126, I-129, I-130** | Prior bounded dispositions retained. This delta supplies no new qualification or closure of their deferred obligations. |

I revise my previous broad quota-exemption assessment: the conservative distinction between replacement content and restriction capacity is a reasonable proposal for the owner to settle. I do not ratify it through implementation review. Even assuming the owner adopts it, the current implementation does not realize I-128’s stated bound.

## 7. Evidence and decision

The read-only AST/anchor check found:

- **547 mutation definitions**;
- **37 `c13b_` definitions**;
- **zero invalid sequential replacement anchors**.

I inspected the changed quota mutant, exposure mutant and two marker mutants against their intended assertions. Anchor validity and static discrimination do not establish actual kills.

The reported **194 PostgreSQL tests, OK, five skipped**, **112 offline tests**, and compilation results remain supplied evidence. I did not reproduce them or verify raw execution logs. The full suite, Unix run and intended mutant kills remain outstanding.

**NO-PASS for increment 13b within its stated scope.**

There are two decisive counterexamples:

1. **SC-I13B-A01:** surviving-stage ordinary recovery must install both halves under D4 §14.2 while V-12 requires neither.
2. **F-I13B-R2-A01:** multiple pending corrections reuse quota headroom and exceed the newly stated overshoot bound.

**Apart from SC-I13B-A01 and the §16 reading, an implementation blocker remains: F-I13B-R2-A01.** Favorable owner rulings on the two referred questions alone therefore do not make this candidate pass. The quota repair and its discriminating evidence are still needed, followed by the required full-suite, Unix and mutant runs. Every required mutant must be killed by its intended semantic test on a passing control run.

This review grants no implementation acceptance, integration or deployment authority, and closes no complete qualification case.

## 8. Disclosures

**Material findings.** SC-I13B-A01 remains unresolved. F-I13B-R2-A01 is a new implementation blocker; F-I13B-R2-A02 is a low, nonblocking display limit. No empirical scientific finding was produced.

**Realized results and null envelope.** I produced hash and in-memory anchor-check results, reviewed supplied software-test summaries and one failure traceback, and prepared this review evidence. I ran no application, database test, mutant or scientific workload. The examined envelope covers the six-file delta, relevant admission/recovery paths, history projection, exposure copying, fixtures, mutation definitions and bound contracts. It excludes live outage execution, concurrency measurements, PostgreSQL and Unix behavior, full regression, disk-reserve enforcement, purge, physical crash durability and real-client qualification. Materiality was judged against the quota, recovery, provenance and truthful-projection claims.

**Variants.** Yes, statically: I compared the parent and repaired candidate, considered both quota readings, and inspected the four changed/new mutation definitions. The mechanical anchor check applied all 547 definitions separately in memory; these were not executed trials. I selected no implementation survivor, tuned no parameters and used no held-out data. Earlier development and execution history is known only through the supplied records; no total trial count is claimed.

**Recorded tensions against D1/D2.** For the retained history judgment, I checked D1 1.22 F-3b and F-31 and searched D2 1.11 for lifecycle-related provisions. The new quota finding rests on core §8.6, D4 §§14.2/16 and I-128, without a new numerical-method judgment.

I searched local active/archived workplans and semantic history for the relevant finding identifiers, lifecycle claims and quota/pending terms, then inspected the D1 review, D1/D2 ratifications, core 6.25 closure ledger and D-182. This included recorded predecessor references; it was not a complete historical audit.

Relevant retained entries are:

- **F625-01:** the Astra ledger records owner-decided D2 1.11 unit-cell editorial debt; ratification D-135 retains the correct definition and schedules the edit; D-182 carries the debt.
- **F-D122-01:** the Astra D1 review records nonblocking predecessor-label debt; D1 ratification carries it; D-182 retains it.
- **SC-P6-01:** the ledger and D2/core ratification record authority-level owner disposition with operational evidence still owed; D-182 schedules runtime evidence at Gate 1a-core.

These are the records’ stated dispositions, not new closures by me. Reviews/ledger identify Astra as asserter; ratification and decision records identify owner decisions recorded by Claude. Original owner conversations were not authenticated.

The native GitHub issue query failed with `error connecting to api.github.com`. Native issues, unmatched terminology and uninspected historical records remain coverage limits. No additional D1/D2 tension defeating the narrow retained history judgments was established.

**Persistence:** this final message is the requested review record. No repository artifact was written; filing it remains with the coordinator.

