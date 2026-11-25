# UPMS Slice 1a-core Increment 10b Seventh Repairs Review (Astra)

## 1. Reviewer, harness and scope

**Reviewer:** OpenAI GPT-6, Codex, acting in the Astra review role.  
**Harness:** Codex API/tool harness; read-only filesystem and Git inspection.  
**Date:** 25 November 2026.  
**Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4.

This review is outside Claude’s author family. The original implementation and earlier Astra reviews share the OpenAI family; shared sources and prior-review anchoring remain common-mode limitations. I did not author this repair or delegate this review.

**Candidate:** `24211c4ce21b264243455b58a3b5c89ae88fb7d2`  
**Baseline:** `0b3771ab5441d16f263709ab5c9bcc4d5adc7fd7`  
**Worktree:** `.dev/wt10b9`, branch `upms-increment-10b9`.  
**Subject:** `0b3771a..24211c4`.

I created, changed, renamed and deleted no files. I ran no product tests, database workloads or model inference.

## 2. Files and hashes checked

Prefixes:

- `A/` = `workplans/active/`
- `W/` = `.dev/wt10b9/`

**All 31 supplied hashes matched initially and at completion.** Every supplied worktree file also matched its bytes in commit `24211c4`. The worktree’s `AGENTS.md` matched the repository-root copy. The worktree was clean when checked.

Hash verification establishes identity. Substantive inspection concentrated on the repair, preparation/commit/release paths, test discrimination, applicable authority and carried findings.

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md` | `158be2bfc8e686c0b6c2f5d7a6a6af7827365a71e616a92af6c0c369bac68edc` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Claude_Review.md` | `91d5f411f80cdfbaf9ee0e14444572fc53d4ecf8eaea49439dde31366696bc7a` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Astra_Review.md` | `2dac37b4860ff84816d27b33aa297eca2a640ae21210782e19cf4aa2459022a4` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Repairs.md` | `42a4454310b7a106238133fea034653433a7df4a8093c28e30b2375b3707429e` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Repairs_Claude_Review.md` | `6dbb7ca5dd312e4d900727527136ce9570dccd77789357e1a841f9c8d7d7678d` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Repairs_Astra_Review.md` | `8dcda78a508c6c661ffe148b9e19d99e95c357a5702867f21a4977ace3411ad7` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Second_Repairs.md` | `eb6a0fc9bc29a12ac4f7641d9eb7bcd33b8e8662e997f65d72ef7de353d8f36f` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Second_Repairs_Astra_Review.md` | `e3c3605d6ac5babd1fb240d19f4c1639b71ff960418cd5bb938abc0ed06704d7` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Third_Repairs.md` | `dfb563decdc1bd514e703c7daf4456f0cc9df74199224480aaad88a662847118` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Third_Repairs_Astra_Review.md` | `f169aae592e3998d5404dad00e17c1f30c8e1a4505ebbb87d7aeeba9a7b856b8` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Fourth_Repairs.md` | `2f0395c52648c9208694caa00e1e6b461c7c5ca8ecb29f5045de82f960b00d7b` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Fourth_Repairs_Astra_Review.md` | `c62f0d55223d3bac959a889d765914d01b6de0234615a1d95aa33f3417902e10` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Fifth_Repairs.md` | `dce826cccbd1cb93b9d22e056ddb5023a95f511b7bc891fe62bcaeb74e102171` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Fifth_Repairs_Astra_Review.md` | `fe57fc1b33e3aa8e368daa49ea020a10484ede7289d5091aae2d0c7260aa95a6` |
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Sixth_Repairs.md` | `ace08c7843590e5a9a030ed73d3bf567adb5066a46d806b8cdcb2657d25dfbcb` |
| `A/UPMS_Slice_1a_Core_Increment_10b_Sixth_Repairs_Astra_Review.md` | `db6f97f2c48a743a468338f1c2aefefe6bf7d59c60788193d93a3264bf3a2a30` |
| `A/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `A/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/src/upms/README.md` | `f52f7edf17d98c476a89be8c94b75a37c982770bdec1b1ca6c72c3c24cd13df2` |
| `W/src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` |
| `W/tests/README.md` | `229369a698556eb5890d5f8bacf11b2570788560a98601a36dc4e32ea73440d9` |
| `W/tests/review_mutants.py` | `9b5af5130b2988372da1ff36e19bbdf657322f961c283d3adb3a46b30ddae958` |
| `W/tests/test_increment10b_db.py` | `2d34ad3aa722acbaade738555590d09c38e5a1f03ddea7aa5c57bb2f52359a82` |
| `W/src/upms/label_index.py` | `93b31b30da3b99c92b5d2956c07d22088598aaf56be07cdb779f007b0ffcfce4` |
| `W/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` |
| `W/src/upms/delivery.py` | `aed574ead19c40ce5fac8af04a846d83a9257e90f3aae04838af04c9109ee6d9` |
| `W/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` |
| `W/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` |
| `W/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

Additional identities checked:

| File | SHA-256 |
|---|---|
| `A/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Seventh_Repairs.md` | `db6fe8642ec7ac328738886c3937f96b0099436260ec409b0a346938f1a8f6df` |
| `A/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `A/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `A/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `A/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `A/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `A/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `A/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `A/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `A/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `A/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `W/src/upms/daemon.py` | `cf3e8e00d7b6534ad61b6ebcec960ab3c5ad7833ffad4a6ac60edae4af2d9342` |
| `W/src/upms/reads.py` | `7bc283140daf77dd47193256c47a3ce62b58ee13a5151536412d0e404283ae2e` |
| `W/src/upms/errors.py` | `80bbb40a017bffcae647d6f6e4f8d3fff9914413b53b56e0351de7c5bed5d50d` |
| `W/src/upms/authz.py` | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| `.dev/logs/wt10b9_focused.log` | `23f1267f502bf12acbfaed6c24c4fd97b4722b76f4adb702d321f13eec7e2c1b` |

Other supporting excerpts and the live whole-suite log were inspected without claiming a complete immutable execution-evidence package.

## 3. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE is established.** The blocking finding below concerns test discrimination, not an established defect in the repaired product control flow.

Existing questions retain their dispositions:

| Issue | Retained disposition |
|---|---|
| SC-I10B-01 | Oversized rendering representation remains a D4 owner question. |
| SC-I10B-02 | Stored-label provenance is implemented; transient caller-label provenance remains an owner question. |
| SC-I10B-03 | Exact overlap versus whole-scalar boundaries remains with D4 and the bench owner. |
| SC-I10B-04 | Production processor-policy and positive-tag evidence limitations remain open. |
| 0.85 breadth concern | D4 calibration concern; no replacement threshold or new D2 defect established here. |

This review does not resolve earlier reviewer disagreements or ratify interim readings I-196–I-198.

## 4. F-I10B7-A01 and carried findings

### Product repair

**F-I10B7-A01’s stated product counterexample is repaired by the inspected source. Its regression-evidence closure is not established.**

At `coordination.py:490–501`, candidate-enumeration failure now propagates. `record()` calls `_prepare_offer` at line 571 before entering `_write` at line 641. Consequently, this exception cannot commit an offer containing an erased semantic set.

The relevant cases are:

| Case | Inspected behavior |
|---|---|
| Candidate or registry is unauthorized when enumerated | `_open_rows` / `load_key` excludes it before opening its registry payload. |
| Authorized candidate’s registry fails during preparation | The error propagates; no offer/result/idempotency outcome is stored for this request. |
| Candidate becomes ineligible after successful preparation | Commit enumerates the current eligible population; stale membership alone cannot add it. |
| Registry failure first occurs during commit enumeration | `_offer` propagates it. `payload_unavailable` is nonterminal, so the transaction rolls back without storing a replayable refusal. |
| Candidate becomes ineligible before release | `offer_items` filters the stored IDs; release validation recomputes the projection. |
| Candidate payload fails during release | Delivery fails rather than publishing a successful page with silently erased matches. |

A stored-vector failure remains local to that key: `label_index.load` returns an empty vector tuple for it. It does not clear healthy candidates’ vectors. Population-dependent coverage remains recomputed through `_vectors_incomplete`.

**Refusal and retry.** Preparation uses read-only snapshots and transient request inference. The new exception occurs before the request enters the committer. A later attempt therefore prepares afresh. However, the outward refusal still receives the normal size-only accounting entry; see F-I10B8-A02.

**Refusal disclosure.** The inspected registry failure exposes a reason class such as `integrity` or `key`, without candidate identity, label or count. Both coordination-record and registry readability are checked before the failing open. I found no stable-eligibility counterexample in which an unauthorized candidate triggers that registry refusal. This is not an executed proof of concurrent revocation or deletion behavior. Ordinary permission narrowing also has the read-start semantics stated in core §6.7; it must not be silently treated as a deletion fence.

### Carried findings

| Finding | Disposition |
|---|---|
| F-I10B6-A01 — candidate failure resets request facts | Earlier repair preserved: request inference and its reason are settled before candidate enumeration. |
| F-I10B6-C01 — inference gated on population | Earlier repair preserved: label inference does not depend on candidate presence. |
| F-I10B5-A01 — historical flag presence | Earlier repair preserved: current coverage is not gated on historical flag presence; an empty comparison population does not flag the named key alone. |
| F-I10B4-A02 — diagnostic surviving loss of access | Earlier diagnostic repair preserved through current-population recomputation and release validation. |
| F-I10B4-A01 — backoff overflow | Bounded exponent and saturated attempt counter remain unchanged. |
| F-I10B3-A01/A02 | Retain the recorded repairs for carried-plaintext lifetime and transient retry; this round changes neither implementation. |
| F-I10B3-A03 / F-C10B-R04 | Missing-vector and request-refusal reporting remain implemented. |
| Other round-one and round-two findings | Retain the successor reviews’ bounded dispositions. This was not a fresh complete review or execution of chunking, purge, manifests, carry and rebuilding. |

No carried product regression was established in this diff. Full Unicode/reference-chunker evidence, bounded replacement and timing work assigned to 16c, production tag authorization, increment-11 retrieval and increment-20 qualification remain outside this closure.

## 5. New findings

### F-I10B8-A01 — Medium, blocking: the new regression accepts the baseline fallback because commit encounters the same persistent fault

**Locations:**

- `W/tests/test_increment10b_db.py:1113–1128`, especially the `_open` patch surrounding the entire `send` and withdrawal only after it returns.
- `W/tests/review_mutants.py:3857–3860`, `c10b_r8_failing_candidate_erases_matches`.
- Supporting control flow: `W/src/upms/coordination.py:519`, `:571`, `:641`; `W/src/upms/committer.py:60–66`, `:530–534`.

**Concrete counterexample — source-derived, not executed:**

Apply the new mutant, restoring the whole-set-empty fallback. Equivalently, run the new test against baseline `0b3771a`, assuming its healthy control setup succeeds.

1. The test establishes the healthy embedding-only match.
2. It creates the failing candidate.
3. Its patched `_open` raises whenever that registry is opened throughout the complete `send`.
4. Mutated preparation encounters the failure and returns `(frozenset(), None, True)`.
5. Unlike the repaired preparation, execution now reaches `_write`.
6. `_offer` enumerates candidates again at line 519. The failing candidate is still open, and the patch is still active.
7. The same registry open raises `payload_unavailable` again.
8. `payload_unavailable` is absent from `TERMINAL`. The committer rolls back rather than recording an idempotent outcome.
9. The daemon returns the same refusal code the test expects.
10. Only afterward does the test withdraw the candidate.
11. Retrying the same request prepares afresh on both implementations and finds the healthy match. Both record-ID/count equality assertions can pass.

| Test observation | Repaired candidate | Baseline / new mutant |
|---|---|---|
| Initial failing request | `payload_unavailable` during preparation | `payload_unavailable` during commit enumeration |
| Replayable request result | None | None |
| Retry after withdrawal | Healthy match restored | Healthy match restored |
| Existing assertions distinguish them | No | No |

The test checks refusal and retry behavior already available through the later failure boundary. It does **not** establish that preparation failure cannot be converted into a successful empty semantic set when the failing candidate leaves before commit.

**Expected baseline/mutant outcome:** the intended test should pass under the restored fallback, absent unrelated failures. This is a static survival prediction, not a claimed observed mutant run.

**Bounded repair:**

Keep the product change. Change the test’s interleaving:

- Wrap `_prepare_offer`.
- In the wrapper’s `finally`, withdraw the failing candidate immediately after native preparation exits, whether it returns or raises.
- Keep successful request inference and the continuously readable embedding-only match.
- Retain both label and named-key branches.

Then the repaired preparation still raises. The mutant returns an empty set, but commit no longer encounters the failed candidate; it produces a successful offer omitting the healthy match, so the refusal assertion fails. Assert separately that no request-bound offer/idempotency result survives the repaired refusal.

Run the corrected control and this mutant before treating the full mutant condition as satisfied.

**D-147 classification:** this is a concrete evidence-discrimination defect, not merely missing revocation coverage. The supplied mutant changes the targeted behavior without changing the tested observations.

### F-I10B8-A02 — Low, nonblocking: “before anything commits” overstates the outward refusal’s persistence behavior

**Locations:** `W/src/upms/README.md:520` (I-199); `W/tests/test_increment10b_db.py:1120`; seventh-repairs request §1.

**Concrete counterexample:** the repaired preparation raises, but the daemon subsequently executes:

`_refusal` → `Delivery.acknowledge` → `_size_only` → `release.account`.

`release.account` commits a `size_only` release row before returning the refusal. This is required accounting under D4 §13.1. It is not an offer or request-idempotency result and does not cause refusal replay.

**Bounded repair:** say:

> No offer or request-bound result/idempotency outcome is committed. The refusal receives the ordinary size-only accounting entry, and a retry prepares afresh.

Do not change the accounting implementation to satisfy the broader wording.

## 6. Tests, mutants and decision

I statically inspected all **63 `c10b` mutant definitions** using AST/literal parsing and in-memory substitutions:

- every replacement anchor occurred exactly once;
- every mutated Python source parsed;
- every intended test method existed.

These checks establish applicability, not behavioral kills. F-I10B8-A01 survives those mechanical checks.

The retained round-seven saturation test still exercises request-reason independence: saturation returns before candidate enumeration. It cannot substitute for a successful-inference test that discriminates the empty-set fallback.

| Evidence | Status |
|---|---|
| Focused log at the supplied candidate | Inspected: 34 tests, `OK`, exit 0. |
| Whole suite at `24211c4` | Inspected live log; no terminal summary at final inspection. |
| All 63 intended behavioral kills | Not verified. The new intended test has the discrimination defect above. |
| Baseline comparison | Source-derived prediction only; not executed. |
| Diff whitespace check | Passed. |

**NO-PASS for increment 10b within its stated scope at `24211c4`.**

The product repair addresses F-I10B7-A01’s stated mechanism. The blocker is **F-I10B8-A01**: the new test permits the baseline/new mutant to refuse at a later boundary and then pass the same retry assertions. Therefore the requested discriminating regression and intended behavioral kill are not established.

This decision does not assert that the repaired product still erases healthy matches. It requires a bounded test repair and its evidence. Whole-suite success and all 63 intended behavioral kills remain necessary conditions.

No contract case closes, no pending owner ruling is decided, and no implementation acceptance, deployment or qualification is granted.

## 7. Required disclosures

**Material findings.** F-I10B8-A01 is the material blocking finding. F-I10B8-A02 is a nonblocking documentation correction. I established no new scientific or numerical defect.

**Realized results and null envelope.** I produced hash, Git-identity and static mutation-applicability observations; reviewed existing development output; and prepared this technical review record. I ran no product workload. Materiality was assessed against offer correctness, current eligibility, retry persistence, release accounting and whether the regression discriminates its claimed defect.

This review does not establish an executed baseline reproduction or mutant survival, whole-suite success, intended mutant kills, production concurrency, deletion/revocation race qualification, native-memory lifetime, retrieval quality, complete Unicode conformance, timed sweep share or host qualification. No retention/projection implementation changed.

**Variants.** I compared two committed product states, `0b3771a` and `24211c4`, and statically checked 63 mutant variants. The new mutant restores the relevant baseline behavior; it is not an additional independent behavioral hypothesis. I reasoned through label and named-key requests and persistent-fault versus between-phase-removal trajectories. None was executed by me. I selected no model, threshold or implementation using measured outcomes and reused no held-out data. Earlier author trials were available through supplied records; their complete inventory was not reconstructed.

**Recorded tensions against D1/D2.** I searched local active/archive workplans and semantic history using D1 1.22 and D2 1.11 owner identities, F-39/F-44, and recorded finding identifiers. I followed relevant predecessor references through ratifications, reviews and the core-6.25 closure ledger, and searched local issue/tension/finding filenames. No external native issue tracker was queried; remote-only issues and unpublished discussions remain outside coverage.

| Record and attributed asserter | Binding and recorded disposition retained |
|---|---|
| D1 1.22 review, Astra; ratification, owner decision recorded by Claude | F-D122-01 remains nonblocking predecessor-label editorial debt. F-39 does not enable author-aware retrieval without an accepted D2 realization. |
| Core-6.25 closure ledger, Astra | SC618-02 and SC619-01 are recorded closed through D2 cost/budget corrections; SC-D2110-01 through unit separation. These are recorded dispositions, not new closures here. |
| D2 1.11 ratification and closure ledger | F625-01 remains owner-decided editorial debt under D-135; the defining equation governs the defective unit cell. |
| Increment-16b reviews, Sol concern and Claude/Astra dispositions | SC-I16B-01 retains its implementation/evidence limitation against D2 §8. X6 timing remains unestablished; bounded scheduling and accounting remain assigned to 16c. |
| Supplied increment-10b reviews, Sol/Claude/Astra | SC-I10B-01–04 and the calibration concern retain the pending or limited dispositions in §3. |

No new D1/D2 contradiction was established. The NO-PASS rests on the concrete test-discrimination counterexample and the request’s explicit mutant condition.

This message is the requested review record. Filesystem persistence remains with the authorized custodian. Memory informed review discipline only; current identities and behavior were checked afresh.

