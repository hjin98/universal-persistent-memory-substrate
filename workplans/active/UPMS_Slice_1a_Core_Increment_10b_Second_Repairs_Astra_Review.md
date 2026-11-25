# UPMS Slice 1a-core Increment 10b Second Repairs Review (Astra)

## 1. Reviewer, authority and scope

- **Reviewer:** OpenAI GPT-6-family Codex, acting as the requested Astra reviewer. The exact backend model identifier is not exposed to this session.
- **Harness:** Codex with read-only shell commands and Python 3 using `-B`; software-design review skill. No subagents.
- **Date:** 25 November 2026, America/Chicago.
- **Governing protocol:** SSDP **7.2.1**, explicitly assigned by the approved implementation workplan.
- **Subject:** `48535e6..71a0a36`; worktree HEAD verified as `71a0a366e21f928c7fd22195efd0de821ef988f7`.
- **Independence:** Outside Claude’s author family for these repairs. This is not blind review: I read the supplied author explanations and preceding reviews. The inherited implementation and preceding Astra reviews are OpenAI-family work, retaining common-family and anchoring limitations.

**Decision: NO-PASS.** Two concrete implementation defects remain: the new carry list retains decrypted vectors beyond their lease, and transient inference failures permanently suppress otherwise embeddable labels.

No files were written, created, renamed or deleted. No tests, model inference, migrations or other writing programs were run. The subject worktree remained clean.

## 2. Files and hashes checked

Prefixes below are exact:

- `A/` = `workplans/active/`
- `W/` = `.dev/wt10b3/`

All **27 supplied package hashes matched**, both initially and at completion.

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md` | `158be2bfc8e686c0b6c2f5d7a6a6af7827365a71e616a92af6c0c369bac68edc` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Claude_Review.md` | `91d5f411f80cdfbaf9ee0e14444572fc53d4ecf8eaea49439dde31366696bc7a` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Astra_Review.md` | `2dac37b4860ff84816d27b33aa297eca2a640ae21210782e19cf4aa2459022a4` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Repairs.md` | `42a4454310b7a106238133fea034653433a7df4a8093c28e30b2375b3707429e` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Repairs_Claude_Review.md` | `6dbb7ca5dd312e4d900727527136ce9570dccd77789357e1a841f9c8d7d7678d` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Repairs_Astra_Review.md` | `8dcda78a508c6c661ffe148b9e19d99e95c357a5702867f21a4977ace3411ad7` |
| `A/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `A/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `.dev/runs/s10br1/brief.md` | `7503f58f3aa00bdd78a5e3c38bcd541f715f89ff7c8f9c42e29f188b046beffd` |
| `.dev/runs/s10br1/report.md` | `c5902f42f69302807b6efec5127a99763a75941718fb2b09feb0b0666f26c4b9` |
| `W/src/upms/README.md` | `90473a0b3690357ce26bb047b2e8d0a7bdb3275c31a5bbbb134e8ad72813f911` |
| `W/src/upms/coordination.py` | `04113c7e5775799dd0aaa2f760db4ff414df8dd025abff100d70663ccc6eb203` |
| `W/src/upms/db/migrate.py` | `7fcd0507d35d2ad372571d339425596749392dfa007be92d4beb6f6625a3ff9c` |
| `W/src/upms/db/migrations/0022_label_outcomes.sql` | `7976e88ba74469dca882aa09b85a4ac7f8c170939b746ecc11689547f1faaf6e` |
| `W/src/upms/index_jobs.py` | `9fb04992703c9d07898e6248f153dcadef7c09e01e0deb39d348b684cb410053` |
| `W/src/upms/label_index.py` | `570bf6d1dc9c85600ef44f3494b3235c3dd74eba83f0742f3e4dcc531a1242fa` |
| `W/src/upms/worker.py` | `4d737dcf2d77e4a25d611be548f43ea5275b223df59f1b44fb59c45ab84cdbe3` |
| `W/tests/README.md` | `90a9b9e66b03797753177acb455e650ca73fcecc6c00c7c02893d2b48b8f5935` |
| `W/tests/review_mutants.py` | `09ffdbb986d9c06f47f1e3d696edadbfd3af8e7435cfd6739e2072902db16ee4` |
| `W/tests/test_increment10b_db.py` | `c690f07631ffaea843fec4b38d3b97aae4e496c47908c0973bdb6153ce677e50` |
| `W/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` |
| `W/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` |
| `W/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` |
| `W/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` |
| `W/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

Additional hashes computed:

| File | SHA-256 |
|---|---|
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Second_Repairs.md` | `eb6a0fc9bc29a12ac4f7641d9eb7bcd33b8e8662e997f65d72ef7de353d8f36f` |
| `A/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `A/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `A/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `A/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `A/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `A/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `A/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `A/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `A/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `A/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `W/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` |
| `W/src/upms/similarity.py` | `0457f6459b8f7e515dc3812213b356aee8a4ac1754722121e37f3e6a703694a7` |

Hash verification establishes identity, not complete semantic or runtime qualification. Other supporting excerpts and logs discussed below were inspected without claiming a fully hash-bound execution-evidence package.

## 3. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE is established.** The new blockers violate coherent D4 contracts and belong to implementation repair.

| Existing issue | Disposition retained |
|---|---|
| **SC-I10B-01** | D4 rendering-representation question remains open. Skipping an oversized rendering vector repairs the whole-job failure but does not ratify that representation policy. The revised paragraph now describes the implementation accurately. |
| **SC-I10B-02** | Stored-label manifests precede input processing. The caller-label provenance exception remains an owner question; I-196 does not itself amend core §8.4. |
| **SC-I10B-03** | Exact token overlap versus whole-scalar boundaries remains with D4 and the bench owner. Outward rounding is the disclosed implementation reading. |
| **SC-I10B-04** | Production processor-policy limitation and evidence reconciliation remain open. Exclusion of unauthorized inputs is correct; the synthetic positive-tag fixture does not establish production authorization. |
| **0.85 breadth concern** | Remains a D4 calibration concern. This review neither recalibrated the threshold nor established a new D2 defect. |

## 4. Disposition of every round-two finding

“Repaired” means the stated counterexample is addressed by the inspected source, not that its complete contract case or runtime qualification is closed.

| Round-two finding | Disposition |
|---|---|
| **F-C10B-R01 / F-I10BR-A01** | **Original overlong-label starvation repaired; replacement failure policy defective.** A terminal row excludes that revision/binding, allowing later labels to proceed. However, `embedding_inference` includes temporary failures and is also permanently terminal: F-I10B3-A02 below. |
| **F-C10B-R02 / F-I10BR-A02** | **Original recovery defect repaired.** Explicit REBUILD selects canonical inputs without carry. A scheduled MERGE’s carry failure aborts and starts REBUILD. The changed carry implementation introduces F-I10B3-A01 below. |
| **F-C10B-R03** | **Repaired for the stated already-over-cap carried-body case.** The guard precedes manifest insertion, segment-key creation and processing records. It does not preflight the entire delta before commitment; see the bounded-cap limitation below. |
| **F-C10B-R04** | **Original saturation/capture-priority witness repaired; reporting remains incomplete.** The caught foreground refusal is stored and released. Missing or terminally refused stored vectors still disappear without coverage: F-I10B3-A03. |
| **F-I10BR-A03** | **Repaired.** The existing disk-reserve gate executes before caller-label inference. The new test checks zero model calls under exhausted reserve. |
| **F-I10BR-A04** | **Repaired.** SC-I10B-01 and SC-I10B-04 now describe per-vector/per-revision exclusion and publication of the eligible remainder. |

Additional conclusions:

- **Model check:** `local_model.get()` occurs before `begin`; model-load failure therefore commits no label manifest or attempt. Successful loading does not establish that subsequent inference failures are permanent input defects.
- **Revision binding:** terminal suppression is keyed by revision and embedding binding. A genuinely new revision is not excluded by an old revision’s outcome. I did not establish a separate label-correction defect.
- **Migration 22:** the constraint correctly permits either a sealed vector or a non-null reason, and preserves existing vector rows. The defect is the classification of failures, not this exclusivity constraint.
- **Offer identity and paging:** the annotation changes the stored result body, as intended. Request identity remains based on the request; retries return the stored result. Continuations remain bound to the offer, and release validation checks the stored offer. The reported reasons on the inspected refusal paths are content-free codes.
- **Fallback termination:** one `run_scheduled` call has a bounded MERGE → REBUILD → APPEND progression. A REBUILD that exceeds the cap can attempt APPEND; APPEND may refuse when prerequisites or a fitting delta are absent. Repeated polling of an oversized rebuild remains a limitation of the deferred bounded-replacement work, not proof that large-population reconstruction now works.

I-199 should be revised with the next repair: “a label the model cannot take” incorrectly treats every `embedding_inference` failure as permanent, and its unevaluated-criterion description is broader than the implementation.

## 5. New findings

These are **source-derived counterexamples**, not executed reproductions.

### F-I10B3-A01 — High, blocking: MERGE retains decrypted prior vectors beyond their lease

**Location:** [worker.py:238](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt10b3/src/upms/worker.py:238), lines 238–247 and subsequent loops at 249–273; `_LeaseWatchdog.hold`, lines 50–52. Supporting representation: `similarity.py:119–133`.

**Authority:** D4 §9.6 requires every decrypted copy to expire within 60 seconds of the relevant KMS unwrap, including process-memory copies.

**Counterexample:**

1. A MERGE reads a healthy prior segment under its prior-key lease.
2. The new list comprehension accumulates every surviving decrypted `(locator, vector)` pair in `carried`. Each NumPy vector retains its plaintext backing bytes.
3. The following loop seals those vectors into the replacement builder.
4. `watchdog.hold()` at line 247 removes the prior lease from watchdog coverage, but `carried` remains a live local variable. There is no deletion or enclosing helper-frame exit.
5. The job proceeds through several new inputs. Their individual leases can remain valid while their cumulative processing exceeds the prior lease’s deadline—for example, two successive input-processing intervals of 40 seconds each.
6. More than 60 seconds after the prior unwrap, the entire last carried segment’s decrypted vector list remains reachable in `_seal_a`. The watchdog now tracks later leases or no lease, so it does not enforce that retained copy’s deadline.

This does not depend on a corrupt body, an over-cap population or a single stalled call. A healthy, fitting MERGE with sufficiently long subsequent work suffices. No measured throughput claim is needed.

**Bounded repair:** Stream verification and re-encryption within a lease-scoped helper, preserving `embedding_carry` classification and abort-on-failure. Release plaintext vectors, backing bytes and prior-key references before removing their lease from watchdog coverage. Reacquiring a key must not extend the lifetime of an already decrypted copy.

Add a controlled-clock regression that carries a prior segment, continues through later units past the old deadline, and verifies that no prior plaintext remains live. Existing carry/rebuild tests do not exercise this lifetime.

### F-I10B3-A02 — Medium, blocking: one temporary inference failure permanently disables a healthy label

**Location:** [label_index.py:75](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt10b3/src/upms/label_index.py:75), `TERMINAL_REASONS`; lines 133–147, terminal recording; lines 57–62, pending selection. Failure classification: `embedding.py:100–121`.

**Authority:** D4 §12.1’s label-embedding criterion and the repair’s required recovery behavior.

**Counterexample:**

1. Create an ordinary, eligible, fitting label under the correctly loaded model.
2. During its first background inference, a temporary allocation failure occurs—for example, `MemoryError` while allocating an input array or performing inference.
3. `Model.embed` catches the exception and returns `payload_unavailable{reason: embedding_inference}`.
4. `run_once` treats that reason as terminal and commits both a failed processing outcome and an `a_label` reason row.
5. Memory pressure clears. The unchanged label and model can now be evaluated.
6. `_pending` nevertheless excludes the revision/binding forever. Subsequent polls cannot retry it. The A-segment REBUILD path does not clear or rebuild this label outcome.

The implementation has exchanged one unbounded-retry problem for permanent suppression after a recoverable failure. During a temporary resource failure, several healthy labels could acquire this disposition.

**Bounded repair:** Distinguish permanent input refusals from runtime failures. Keep deterministic input-length refusal terminal for its revision/binding. Give transient inference failures bounded backoff and fair queue progression, with a defined retry or recovery path that does not require changing canonical label content. Record the outcome honestly without making “this attempt failed” mean “this input can never succeed.”

Add a test where the first inference fails transiently, a later key progresses, and the original label succeeds after recovery. The new overlong-label test covers only permanent input refusal.

### F-I10B3-A03 — Low, nonblocking: missing stored vectors still suppress the criterion without reporting it

**Location:** [coordination.py:471](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt10b3/src/upms/coordination.py:471), lines 471–486; `label_index.py:180–185`.

**Counterexample:**

1. An eligible, readable open key has no stored vector yet, or has a terminal reason row.
2. `label_index.load` returns `()`, discarding the distinction between pending, refused and available-with-no-match.
3. A caller requests an offer against that population. If all candidate vectors are absent, the foreground inference branch is skipped entirely.
4. `_prepare_offer` returns an empty semantic-match set and `None` for unevaluated criteria.
5. The stored and released offer omits `criteria_unevaluated`, although the embedding comparison was unavailable.

The same gap occurs when a request names a stored key whose source vector is unavailable.

**Bounded repair:** Carry availability status alongside stored vectors and report an aggregate content-free incomplete-criterion reason for the caller-readable comparison population. Do not expose hidden keys or counts. Add pending-vector and terminal-outcome fixtures, including a mixed available/unavailable population.

## 6. Tests, mutants and evidence limits

I inspected the complete repair diff, its six new tests/mutants, the re-anchored mutants, and surrounding admission, publication, recovery, serialization and migration paths.

A read-only AST/source check found:

- **53 `c10b` mutant definitions**;
- every replacement anchor occurs exactly once in the current target source;
- every named intended test exists;
- six new `c10b_r2_` definitions.

These checks establish applicability of mutation definitions, **not behavioral kills**.

The six new fixtures discriminate their narrow intended changes: terminal handling of an overlong label, saturation reporting, disk admission, full REBUILD inference, corrupt-body fallback and early refusal of an already-over-cap carry population. They do not test the three findings above. The over-cap test checks processing-row count and incumbent preservation; it does not directly observe KMS calls.

Existing execution evidence inspected:

| Evidence | What it establishes |
|---|---|
| `.dev/logs/wt10b3_focused.log` | Reports 46 tests with the old `== 2` REBUILD assertion failing. Its source snapshot therefore predates the final repaired assertion; it is not a clean final-candidate result. |
| `.dev/logs/wt10b3_carry.log` | Reports three tests, OK. I did not independently reconstruct complete run custody. |
| `.dev/logs/wt10b3_unix1.log` | Had no final test-count, OK/FAILED or exit marker at my final inspection. |
| `.dev/logs/m10b3.only` | Lists 53 selected mutants; it is not a result record. |

The required whole-suite pass and all 53 intended behavioral kills remain **unverified here**. Even successful completion would not close the new counterexamples without discriminating repairs and coverage.

The previously disclosed 128 MiB single-body limit remains material. An incoming delta can cause refusal after commitment, and an oversized full REBUILD can remain pending across polls. I classify general bounded multi-segment replacement as the stated **16c limitation**, rather than manufacturing another upstream impossibility claim.

## 7. Decision

**NO-PASS for increment 10b within its stated scope at `71a0a36`.**

The decision rests on:

1. **F-I10B3-A01:** a healthy MERGE retains decrypted prior vectors beyond the governing plaintext lifetime;
2. **F-I10B3-A02:** a temporary inference failure permanently prevents a healthy label from being embedded.

Both are bounded implementation defects. Neither is merely an unmeasured performance limit. F-I10B3-A03 is an additional reporting defect.

No contract case closes, implementation acceptance is not granted, and pending owner rulings remain pending.

## 8. Required disclosures

**Material findings.** F-I10B3-A01 and A02 are material implementation findings; A03 is a coverage-reporting finding. No new scientific or numerical result was established. No agents were delegated work.

**Realized results and null envelope.** I produced static hash, source-anchor and repository-state observations; ran no product workloads; and reviewed existing development-result logs and reports. This record is technical review evidence. Materiality was assessed against confidentiality, recoverability, processing availability and truthful reporting.

The review does not establish runtime reproduction of the new witnesses, complete suite/mutant custody, actual plaintext-memory measurements, native-runtime recovery, production concurrency, retrieval quality, full Unicode conformance, bounded large-population replacement, timed sweep share or host qualification.

**Variants.** My source comparison covered two committed implementation states, `48535e6` and `71a0a36`. I examined 53 mutation definitions, with detailed repair-specific review of the six new variants; none was executed. I also examined a reported failed fixture version and its corrected successor. I selected no model, threshold or implementation by measured performance and used no held-out data. Earlier author-run history remains report-derived and was not reconstructed as a complete trial inventory.

**Recorded tensions against D1/D2.** I searched local active and archived workplans and semantic history using current D1 1.22/D2 1.11 identities, F-39/F-44, review identifiers, predecessor references, retrieval/bench and sweep terms. I inspected the relevant ratifications, D1 review, core-6.25 closure entries, retrieval-repair dispositions, 16b review entries and language-tagging finding. This was a bounded search; search hits were not all fully read. No external issue tracker was queried.

The following entries are retained as recorded, without independently re-closing them. Asserters are those attributed in their contents:

| Record / asserter | Binding and recorded entries |
|---|---|
| D1-1.22 Astra review; OpenAI/Codex | F-D122-01: nonblocking historical-predecessor label debt. D1 ratification, recorded by Claude, carries it to the next revision. |
| Core-6.25 closure ledger; Astra | SC618-02 and SC619-01 recorded closed through D2 cost/budget repairs; SC-D2110-01 recorded closed through unit separation. F625-01 remains owner-decided editorial debt under D-135, bound to D2 1.11. |
| D4-0.40/0.41 retrieval reviews; Astra | F-A39-03 was narrowed/open, then recorded closed with SC-A40-01 and F-A40-01 through bench-plan repairs. These are documentary dispositions, not measured retrieval wins. |
| Increment-16b reviews and readings; Sol, Claude and Astra | SC-I16B-01 remains an implementation/evidence limit against D2 §8 and X6; bounded work and timed-share accounting remain owed to 16c. |
| Language-tagging cost finding, 19 November; Claude Opus 5.5 | Open against its bound capture implementation, D4 0.48 capture clauses and core 6.29 latency targets. Its synthetic timings do not qualify 10b. |
| Supplied 10b reviews and current readings | SC-I10B-01 through 04 and the calibration concern retain the pending or limited dispositions in §3. |

No new contradiction in D1 or D2 was established by this repair review. The blockers rest directly on D4 implementation obligations.

This final message is the requested review record; filesystem persistence is left to the authorized custodian. Memory was used only for review discipline, with current authority and candidate identities checked afresh.

