# UPMS Slice 1a-core Increment 10b Repairs Review (Astra)

**Reviewer:** OpenAI family, GPT-6-based Codex agent. “Astra” is the requested review designation; the precise backend subtype is not independently attested here.  
**Harness:** Codex; read-only source, diff, record and hash inspection; official Unicode documentation.  
**Date:** 25 November 2026, America/Chicago.  
**Method:** SSDP 7.2.1, bound by implementation workplan candidate 4; software-design skill’s implementation-review procedure.

**Independence:** This is additional, same-family review of GPT-6.2 Sol’s implementation. It does **not** satisfy the outside-implementation-author-family requirement. The review was not blind: I read both previous reviews and the repair brief.

## 1. Subject and checked hashes

Subject: `af1cd504781d5202dea9cd2776f30508c5e819fc..48535e6b8544e1a41b54281b8f133101b874799c`.

All **34 supplied hashes matched**, including at the final recheck. All **25 supplied worktree files matched their Git objects at `48535e6`**. The tracked worktree was clean.

No files were written, created, renamed or deleted. No tests, product programs, database operations or model inference were run.

Prefixes in the tables:

- `A/` = `workplans/active/`
- `W/` = `.dev/wt10b2/`

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md` | `158be2bfc8e686c0b6c2f5d7a6a6af7827365a71e616a92af6c0c369bac68edc` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Claude_Review.md` | `91d5f411f80cdfbaf9ee0e14444572fc53d4ecf8eaea49439dde31366696bc7a` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Astra_Review.md` | `2dac37b4860ff84816d27b33aa297eca2a640ae21210782e19cf4aa2459022a4` |
| `A/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `A/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `.dev/runs/s10br1/brief.md` | `7503f58f3aa00bdd78a5e3c38bcd541f715f89ff7c8f9c42e29f188b046beffd` |
| `.dev/runs/s10br1/report.md` | `c5902f42f69302807b6efec5127a99763a75941718fb2b09feb0b0666f26c4b9` |
| `W/src/upms/README.md` | `96f6bde324cb38168eef4728e62db49f4c470f3321b92138d89f92f7a02829ff` |
| `W/src/upms/chunks.py` | `f76b0b241cc99043928f168b15b7b13415ab5180c823df5d0b1aa6cbc7384784` |
| `W/src/upms/coordination.py` | `1ee42c4404ab9d49dfb69f354bf5f9114912619c31f3867d67dfe4dba0b7f91f` |
| `W/src/upms/daemon.py` | `cf3e8e00d7b6534ad61b6ebcec960ab3c5ad7833ffad4a6ac60edae4af2d9342` |
| `W/src/upms/db/migrate.py` | `4bb54107a6fbfa0590148a72ee83ee62fd43cbb3b3891bfd8d212c2106dc8582` |
| `W/src/upms/db/migrations/0021_embedding_coverage.sql` | `ec2b451858bdf1d2700248731f899572b7acfd6f31cb1ecd4414d59272a05334` |
| `W/src/upms/deletion.py` | `ad4bbe6bebe42b8606680bdc088a8b7a44335f3bf6f7dfe8f3` |
| `W/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` |
| `W/src/upms/index_jobs.py` | `f62d3c1d7bc0b8305e6157e0af3e3d3d7eca792f255933488d259b0d23708164` |
| `W/src/upms/label_index.py` | `b6cb34ed0631cdc23f3b19dc6b6b5a4b01018b2559c411fa1b11a0c98eddca08` |
| `W/src/upms/purge.py` | `9aa85ca5d463e432e0497c2bc97d98c78ba84a3a2c861ba47ee3ba0e187207a7` |
| `W/src/upms/reads.py` | `7bc283140daf77dd47193256c47a3ce62b58ee13a5151536412d0e404283ae2e` |
| `W/src/upms/similarity.py` | `0457f6459b8f7e515dc3812213b356aee8a4ac1754722121e37f3e6a703694a7` |
| `W/src/upms/worker.py` | `e26ccc954f4eae5803084a2d3d0a561c561b4185a4083e377ae2d38cf7bd0df5` |
| `W/tests/README.md` | `0d152e1dd7e504874d7cb8f375c45ca15650c4111304d7e2c6f4584eb4d9bc4f` |
| `W/tests/review_mutants.py` | `3e6ff99315b8b1f6d4d2181c9d43abc83f2b2914fe7082f5af82602912071946` |
| `W/tests/test_increment10b.py` | `28e6da25b619fdd9955b4f16b74f83eb9d444aa9167ce8912a0a4ca9fb188745` |
| `W/tests/test_increment10b_db.py` | `205eccbbba829455e49e8b958baceb9e257c45231d942597d4363e03f02ae69f` |
| `W/tests/test_index.py` | `d381e1e30f9fa048c7fc436853ce4974d7133be32a63b60dbf612ec45e27c559` |
| `W/tests/test_migrate.py` | `f371433d6edbfcb7353b5a611dbbfaec9cf992a194ad10485a9dcd6c752780f6` |
| `W/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` |
| `W/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` |
| `W/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` |
| `W/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` |
| `W/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

**Correction to the table’s deletion entry:** its full checked SHA-256 is `ad4bbe6bebe42b8606680bdc088a8b7cd3bead3eeb8b7a44335f3bf6f7dfe8f3`.

Additional governing files checked:

| File | SHA-256 |
|---|---|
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
| `A/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |

Supporting source excerpts, historical reviews and development logs were inspected without claiming a complete immutable evidence-package verification.

## 2. SERIOUS CHALLENGES

No new upstream SERIOUS CHALLENGE is established. The previous challenges retain these dispositions.

| Challenge | Disposition |
|---|---|
| **SC-I10B-01** | **Sustained, D4.** Per-chunk omission repairs the whole-job failure, but does not decide what the required rendering representation means when its exact input exceeds the model limit. I-197 describes an interim behavior, not ratified conformance to the unconditional rendering-vector requirement. |
| **SC-I10B-02** | **Stored-input defect repaired; caller-input contract remains open.** `label_index.run_once` commits the stored-label manifest and uncertain attempt before opening and embedding the label. Caller-label inference still has no committed manifest. I-196 correctly routes its provenance to D4; “request content” does not itself establish an exception to core §8.4. The earlier disagreement over this reading is not resolved by this implementation. |
| **SC-I10B-03** | **Exact-overlap contradiction remains with D4 and the bench owner.** The whole-scalar witness still cannot realize exactly 32 tokens. I-198 records the outward-rounding reading, but no ratification of revised wording was supplied. This is a disclosed contract boundary, not evidence of exact-32 conformance. |
| **SC-I10B-04** | **Production-policy limit, with an evidence-contract inconsistency.** Excluding unauthorized tagged input is correct under core §7.4. Evidence T111 and F1-man’s positive embedding branch require an authorized tag rule or an explicit synthetic-fixture scope. I-198 now names T111. No contradiction in core’s confidentiality rule, or D1/D2 impossibility, follows. |

The reported `dog`/`database` result remains a **D4 calibration concern**, not a demonstrated faulty threshold comparison or D2 defect. No calibration was performed in this review.

## 3. Disposition of every round-one finding

“Repaired” below means the original source-derived counterexample is addressed within this review’s coverage. It does not close a complete contract case or substitute for the requested runs.

| Finding | Disposition | Basis |
|---|---|---|
| **F-I10B-A01** | **Repaired** | Incoming tags are checked before `request_vector`; stored-vector loading independently checks processor tags and policy. Commit rechecks eligibility. |
| **F-I10B-A02** | **Repaired** | `a_cleanup` schedules cleanup even without a published segment; correction purge removes unpublished bodies and retires their keys under the A worker exclusion. |
| **F-I10B-A03** | **Original witness repaired; full conformance unverified** | SB5’s significant-character mapping handles both sides of `a\u0308.B`; version 2 checks the pinned property-data package. |
| **F-I10B-A04** | **Original lane/commit-lock defect repaired; admission incomplete** | Inference occurs before `_write`, enters the ordinary lane and has a bounded caller wait. F-I10BR-A03 below identifies the remaining disk-admission bypass. |
| **F-C10B-01** | **Repaired for A construction** | Ineligible revisions and dependent renderings are excluded, recorded in manifest coverage and retained in `a_unprocessed`; eligible inputs can publish. |
| **F-C10B-02** | **Repaired** | Model loading occurs at startup; stored-label inference is background work; caller inference runs outside the canonical transaction. |
| **F-C10B-03** | **Partially repaired** | Healthy same-version vectors are carried; new-vector size is projected before inference; scheduled full replacements can fall back to APPEND. Recovery from unusable prior bodies regresses: F-I10BR-A02. |
| **F-C10B-04** | **Repaired** | Same disposition as F-I10B-A01. |
| **F-C10B-05** | **Repaired** | `_blocks` preserves the table kind separately from the intervening blank-line flag. Fixtures cover EOF and following blank lines. |
| **F-C10B-06** | **Repaired within the stated branches** | Fixtures put renderings in later APPEND segments and separately discriminate source-correction and edit-link-deletion selection. |
| **F-C10B-07** | **Implementation failure repaired, pending SC-I10B-01** | Oversized rendered chunks are skipped individually and recorded with revision, chunk number and reason; other vectors publish. |
| **F-C10B-08** | **Repaired** | Version 1 no longer sends the channel field. |
| **F-C10B-09** | **Repaired for the identified model-substitution risk** | Eligibility uses `upms.e5@<model SHA-256>`; an old bare binding grants no eligibility. |
| **F-C10B-10** | **Repaired locally** | The SB4 comment and setext limitation are explicit. Separate stale challenge descriptions remain: F-I10BR-A04. |

The SB5 assessment was checked against the ordered Unicode 18 sentence rules, including the paragraph-separator exception. This establishes repair of the inspected witnesses, not general conformance. [Unicode 18 UAX #29, sentence-boundary rules](https://www.unicode.org/reports/tr29/tr29-49.html#Sentence_Boundary_Rules).

## 4. New findings

These are source-derived counterexamples, not newly executed reproductions.

### F-I10BR-A01 — High: one permanently failing label starves later label jobs across the tenant

**Location:** `W/src/upms/label_index.py:57–62`, `95–123`, `135–138`; `W/src/upms/daemon.py:1735–1740`. Input acceptance: `W/src/upms/coordination.py:95–104`, `_new_key`.

**Counterexample:**

1. In an eligible scope, create an open coordination key whose label is 256 repetitions of `㌕`. The raw label satisfies `_string`’s 256-character bound.
2. This uses the package’s recorded multi-token-scalar witness: normalization expands the label, and its model input exceeds 512 tokens.
3. Create another ordinary open key afterward.
4. `_pending` selects the first key by commit position with `LIMIT 1`.
5. The job commits a manifest and uncertain attempt. `model.query` then raises `embedding_input_too_long`.
6. No `a_label` row or durable failure disposition is recorded. The daemon logs the exception and retries.
7. The next iteration selects the same oldest key. The later key is never reached.

The queue is tenant-wide, so a failing key in one eligible scope can starve keys in other scopes. Repeated attempts also keep adding canonical manifests and uncertain records until another gate intervenes.

The tokenizer witness is reused from the supplied package; I did not independently run this label through the model. The queue’s starvation behavior follows directly for any persistent per-key failure.

**Bounded repair:** Record terminal per-input failures with explicit coverage and prevent immediate reselection under the unchanged revision and embedding binding. Continue to later eligible keys. Define bounded retries for transient failures. Do not silently truncate labels or alter their embedding semantics. Add a two-key regression proving that an unembeddable oldest label does not prevent the second key from receiving a vector.

### F-I10BR-A02 — Medium, blocking: REBUILD cannot recover from a corrupt prior A body

**Location:** `W/src/upms/index_jobs.py:473–486`; `W/src/upms/worker.py:225–236`; `W/src/upms/similarity.py:96–139`.

**Authority:** D4 §9.5 and annex R1 require serving structures to be rebuildable from fidelity.

**Counterexample:**

1. Publish a valid A segment while retaining its canonical text and unit keys.
2. Corrupt one byte of its stored `postings`, leaving the row, summary and statistics present and non-null.
3. Request `rebuild --tier A`.
4. `_begin_a` defines `complete` by the presence of those body rows. It therefore selects the corrupt segment for carry-forward and selects only inputs above its high watermark for inference.
5. `similarity.vectors` detects the body-digest mismatch and raises `payload_unavailable{embedding_segment}`.
6. The new attempt aborts. The prior corrupt segment remains the next rebuild’s carry source.
7. Repeated rebuild requests fail identically. `run_scheduled` has a fallback only for `embedding_segment_full`.

This is safe corruption detection, but no longer a functioning rebuild path. A missing live prior segment key produces the analogous failure even though the fidelity inputs remain available.

**Bounded repair:** Treat carry-forward as an optimization whose failure can start a fresh, properly manifested reconstruction from fidelity. Validate reusable bodies and keys, or abort the failed attempt and retry without the unusable carry population. Preserve healthy-vector reuse where sound; never bypass authentication. Add corrupt-body and unavailable-prior-key rebuild regressions.

### F-I10BR-A03 — Medium, blocking: foreground label inference still bypasses disk-reserve admission

**Location:** `W/src/upms/coordination.py:441–479`; `W/src/upms/embedding.py:177–207`; `W/src/upms/resources.py:Processing.enter`.

**Authority:** D4 §16 stops nonessential embedding when allocation or host reserve is exhausted.

**Counterexample:**

1. Load the configured model and successfully embed an eligible stored key.
2. Let the disk admission state become `disk_reserve`, with the ordinary processing lane free.
3. Submit a valid first offer with a new, untagged label.
4. `_prepare_offer` finds the stored candidate vectors and calls `request_vector`.
5. `request_vector` checks only the processing lane. Neither it nor the preceding path calls `committer.disk.require`.
6. E5 receives the label despite the reserve state that refuses background embedding.

Commit-time validation cannot undo an inference already performed. The new saturation test exercises occupied lanes, not this admission dimension.

**Bounded repair:** Apply the existing disk-reserve gate before foreground inference, alongside processing admission. Preserve the documented non-embedding fallback. Add a real foreground-path test with a prepared candidate vector and exhausted reserve, asserting zero model calls.

### F-I10BR-A04 — Low, nonblocking: challenge descriptions contradict the repaired behavior

**Location:** `W/src/upms/README.md:524` and `530`, compared with I-193, I-197 and I-198.

**Counterexample:** A reader following SC-I10B-01 is told that an oversized rendering fails the build and preserves the old set. The repaired worker skips that vector and publishes the rest. SC-I10B-04 still says a tagged input defers A before an attempt; the repaired job commits an exclusion-bearing manifest and can publish eligible inputs.

**Bounded repair:** Reconcile these implementation descriptions in a new revision. Preserve the unresolved owner questions and synthetic-evidence limitations.

## 5. Readings I-196 to I-198

- **I-196:** Accurately describes the new caller wait, cancellation signal, lane lifetime and commit-time eligibility checks. It leaves provenance with D4, correctly. It does not establish complete admission because of F-I10BR-A03. The stall test demonstrates a cancellation signal and caller progress; it does not establish that every native stall terminates within one second.
- **I-197:** Accurately describes per-chunk skipping and completed-output coverage. It remains an interim treatment awaiting the rendering-representation ruling.
- **I-198:** Accurately preserves the overlap reading, synthetic positive-tag branch and T111 obligation. Neither the exact-overlap wording nor production positive-tag authorization is thereby ratified. Its adjacent historical descriptions need the correction in F-I10BR-A04.

## 6. Evidence and regression limits

I inspected the changed production paths, their focused tests and mutation definitions, including E1 publication compatibility, A carry-forward, correction/deletion selection, purge cleanup, label manifests, `reads` coverage, worker dispatch and daemon admission.

The inspected development evidence includes:

- `W/.dev/wip/s10br1/regression-verified.log`: **85 tests, OK**.
- `verified-mutations/assertion-map.md`: reports **51/51** intended behavioral kills—47 `c10b_` mutants and four regression mutants.
- `watermark-mutations/assertion-map.md`: reports the five affected rerun kills.
- The repair report’s disclosure of successive checkpoints and incomplete whole-suite verification.

These are author-produced development results. I reviewed their summaries and relevant test/assertion paths, not every raw mutant traceback or their complete execution custody.

At inspection, `.dev/logs/wt10b2_unix1.log` had **no final suite result**. The requested complete-suite and subsequent class-scoped mutation conditions therefore remain **unverified here**. Historical shard reports explicitly marked “not evidence” were not credited.

The current tests do not exercise the three blocking trajectories above. Full Unicode/Markdown conformance, the independent reference chunker, retrieval assembly, timed sweep share, real workload purge and host qualification remain outside this review’s realized evidence.

## 7. Decision

**NO-PASS for increment 10b within its stated scope at `48535e6`.**

The decision rests on concrete implementation counterexamples:

1. a persistent oldest-label failure prevents later label processing;
2. carry-forward prevents rebuilding a corrupt A serving structure from intact fidelity;
3. foreground E5 invocation bypasses the disk-reserve gate.

These are bounded implementation defects, not merely unmeasured performance limits. Completing the existing suite and mutants would not resolve them without discriminating coverage.

No contract case closes, no implementation is accepted, and no owner ruling, merge or deployment is authorized by this review.

## 8. Required disclosures

**Material findings.** F-I10BR-A01 to A03 are material implementation findings; A04 is documentary inconsistency. No new scientific or numerical result was established. No subagents were used.

**Realized results and null envelope.** I produced no executable results and ran no tests or inference. I reviewed existing development results and prepared this review evidence. Materiality was assessed against confidentiality, processing availability, fidelity-based recovery, resource admission and truthful evidence reporting. Unexamined areas include complete raw-run custody, production workloads, empirical latency/recall, exhaustive conformance and native cancellation behavior beyond the supplied fixture.

**Variants.** My documentary comparison covered two implementation states: `af1cd50` and `48535e6`. I also inspected evidence describing 51 distinct mutation variants and five overlapping reruns; the latter are not five additional variants. The implementer reports seven successive repair checkpoints. I did not independently reconstruct that complete search history, select an implementation, tune parameters or use held-out data.

**Recorded tensions against D1/D2.** I searched local active and archived workplans and semantic history using the D1/D2 owner names, predecessor revisions, F-39/F-44, relevant review identifiers, chunking, bench selection and sweep obligations. I inspected the current ratifications, the core-6.25 closure ledger, D1-1.22 review, retrieval-repair reviews, 16b review and current readings. No external issue tracker was queried; this is a local-record search, not an exhaustive tension audit.

Relevant recorded entries retained without re-dispositioning them:

| Record and native asserter | Recorded binding and status |
|---|---|
| D1-1.22 Astra review; OpenAI/Codex reviewer | F-D122-01 is nonblocking predecessor-label debt. Claude’s owner-ratification record carries it to the next D1 revision. |
| Core-6.25 closure ledger; Astra | SC618-02 and SC619-01 are recorded closed through D2 cost/budget repairs; SC-D2110-01 through unit separation. F625-01 remains owner-decided editorial debt under D-135, bound to D2 1.11. |
| D4-0.40 and 0.41 retrieval reviews; Astra | F-A39-03 was first narrowed/open, then recorded closed with SC-A40-01 and F-A40-01 through bench plan 1.2. These are documentary dispositions, not measured retrieval wins. |
| Increment-16b Astra review and current implementation readings | SC-I16B-01 remains an implementation/evidence limit against D2 §8, D4 §16 and X6. Timed sweep qualification remains open; no upstream impossibility is established. |
| Language-tagging cost finding, 19 November; Claude Opus 5.5 | Recorded open against capture behavior and latency qualification. Synthetic single-host timings are not reassessed here and are not evidence for 10b’s performance. |
| Both first-round 10b reviews and repaired readings | SC-I10B-01 to 04 retain the differing and pending dispositions described above. No new D1/D2 defect follows from the reviewed repair diff. |

The new findings are reported here as requested; repository persistence is intentionally left to the authorized review custodian.

