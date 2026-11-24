# UPMS Slice 1a-core Increment 15a Repairs Review (Astra)

## 1. Reviewer and scope

**Reviewer:** Codex, OpenAI GPT-6 family, performing the Astra review role. The precise serving-model variant is not exposed in this session.  
**Harness:** Codex; read-only filesystem and Git inspection.  
**Date:** 24 November 2026 UTC; 23 November 2026 America/Chicago.  
**Governing protocol:** SSDP 7.2.1, specified by implementation workplan candidate 4.

**Decision: PASS for increment 15a within its stated scope, conditional on the outstanding runs and all 27 mutants being killed by their intended tests.** One nonblocking documentation finding remains below.

This is a **same-family review of Sol’s implementation**, additional to the required outside-OpenAI-family review. It does not satisfy that independence requirement.

I examined:

- Baseline: `a1253ea6632df902d535ab96b7b02dc037feee34`.
- Repairs: `a5b11add606d50c19cc62ed769187c105888ab7a`.
- Fixture correction and reviewed HEAD: `6a8e975a4ff7acd115bf64d7a8a22f9dbbf5b012`.

The concluding comparison found no tracked differences from HEAD under `src/upms` or `tests`. I created, modified, renamed and deleted no files. I ran no application programs, tests or mutants. No subagents were used.

## 2. Files and hashes checked

**All 34 supplied hashes matched.** Paths are relative to the repository root.

For compactness:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt15/src/upms/`
- `T/` = `.dev/wt15/tests/`

| File | Verified SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15a.md` | `8b40059ca8368bb6b46fe5b9b8e98a79de94ca82a8a8f76bbeef688193302a49` |
| `W/UPMS_Slice_1a_Core_Increment_15a_Claude_Review.md` | `57a0d7512c3e38e864d53d651b3f341ba66aab0518d87d5f9c8e4b07473e8f71` |
| `W/UPMS_Slice_1a_Core_Increment_15a_Astra_Review.md` | `f7297cf8acbf0e71ba71feefe9e98b62b6ebee57fd94fb63629a06029c17d683` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `.dev/runs/s15ar1/brief.md` | `14ad2be1a0399468eaa8607eccf5b5ad555b9f2e17b0dddbc086e5cf51f28d9b` |
| `.dev/runs/s15ar1/report.md` | `b9c524e977fd765fb30f3fe91cea3af959c0101211ba0eeb3f2bb31dafa1eb2c` |
| `.dev/runs/s15ar1f/brief.md` | `1f78b93795959536e9c391037f101c3e1ecbad7c8f9802f01f8ccd914ca9bee6` |
| `.dev/runs/s15ar1f/report.md` | `8ce0975cc168ad651df69cb7208441bb9e182b9f2a6ea4640ad12c245d66f785` |
| `S/README.md` | `fdb135743b9856fa7356fc1886b620698cf2ec502ea64aa25233546dcf5207d6` |
| `S/archive.py` | `0671005c9d4f902e458bef93a8f91a2d6df37d26923b4ed471cd9664cd8e243e` |
| `S/archive_ops.py` | `1b70aa15890047a79d2c9d3f6ce1aba235dddfe7f1fa01e9025427051870590f` |
| `S/backup.py` | `7d9a1642943e7a5e48f79d57583a0968b10b9f39cf1b684fe51ee241c70df04c` |
| `S/backup_worker.py` | `44575a7191bfeae98119dda0208e4b59196033164aaaec6c7e53d4ac3367acef` |
| `S/daemon.py` | `764aa49ad691695e3cc101368a81850013401694cc27aed45c822d9cdaf6c14a` |
| `S/delivery.py` | `c0ea085bd4be83ee27f7f3e418470c720590f9b0cc5ffd2a7a14dfdfe225fcb3` |
| `S/disable_marker.py` | `ef4674d5eb17648210c1df0520e5903ac95d5aca2dc9dff15a566c8ec82be68f` |
| `S/logged.py` | `d24f572b3243da9d6b9a5f0496a0942d0382cbbfcaa879b9a9607f24e247cdb9` |
| `S/reconcile.py` | `b0aaa1404f657231647b6df898d76a45718abec8b3bde25d291eecc93d5d40a4` |
| `S/replica.py` | `7df7552390f196182375828ee36653bd8da08f3d8d7d6330b3bcefdda218770e` |
| `T/README.md` | `5bacd7d157f0273dfabcf413775685de5b9ff6041382461e27dd3e164b749868` |
| `T/review_mutants.py` | `17441dd28e81b5611fdbb042ef0a27ce8b6d99be9febac6cad862b725272a01a` |
| `T/test_archive_ops.py` | `d558842240fae3a4928c5f397ebba82283e7f6d3c4fa6196ad911ac0842bec28` |
| `T/test_replica.py` | `24b7024b78499f6a5a85714b4ac132ae9494ea5182fa5721b0ea49aecfbbdbf5` |
| `S/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `S/recovery_log.py` | `8d3d0ee36fcf8f71fa94d50edac617ce9fb22b672910234391b791c592b5b737` |
| `S/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` |
| `S/crypto.py` | `b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c` |
| `S/cli.py` | `e0f29452c5fab6da4f6c08fbc0e07e6cc123dcc655716940db2d8366968fd764` |
| `T/base.py` | `137ebbb9cc379dd49f236f07e2ce904244f79a346ed61b2519e3120bc1ab44a6` |
| `T/pgcluster.py` | `8239d99157f922a3d8334942420cbcadaab7525d5c96585107d683a195a87e61` |

Additional authority and evidence identities checked:

| File | SHA-256 |
|---|---|
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `W/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `.dev/logs/wt15_unix3.log` | `3c9971397cdb7783775d17be114ecda9adbb4803da2dd13bf0b7b5aa56a1aec0` |
| `.dev/logs/wt15_suite3.log` — incomplete snapshot | `eee374b65b757c3f1b4dfd6f27fa4f1f25885ba315bf13ecab43346cc83c2972` |

Hash verification establishes identity, not correctness or acceptance. Context files were inspected at relevant interfaces and call sites; this was not a complete review of their unchanged bodies.

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE.**

**SC-I15A-01: partly closed.** I accept the operational disposition as a declared combined-fault limit for this development increment. The D4 wording question remains open.

The revised record correctly distinguishes these facts:

- Detected missing, torn or canonically contradicted local history prevents startup while the remote copy is unavailable.
- A valid shortened prefix can evade that guard.
- An outage disable can then occupy a position already held remotely.
- Re-enable detects the conflicting position and invokes the serving stop.

The new tests target both the detected-loss cases and the undetectable-prefix case. They do not prove local completeness, prevent every fork, or establish recovery from a fork. The documentation now expressly disclaims a completeness proof.

The proposed D4 0.52 sentence remains a proposal. This review neither amends D4 0.51 nor closes the owner’s fault-envelope question. The attribution of *media loss* to the trusted-operator exclusion needs the correction in §5.

## 4. Disposition of first-round findings

“Closed” below means closed by source and test-design review, subject to the execution conditions in §7.

| Finding | Disposition | Basis |
|---|---|---|
| **F-1: markers break exclusivity** | **Closed** | `backup.py:1462` accepts this instance’s exact final and staging marker names through `disable_marker.name_matches`. Archive inventory validation and cleanup remain archive-specific; `reconcile.py:315` excludes markers from untracked archive names. Tests cover adjacent-instance rejection, local and F-REMOTE archival and rotation after publication, and restored inventory scanning. |
| **F-15A-A01: uncertain switch commit** | **Closed** | `logged.py:274` reads the latest committed configuration under the commit lock. Reconciliation runs in the switch’s `finally`, on startup/retry, and before returning committed switch results. `configuration_pending` blocks ordinary canonical transactions if reconciliation cannot finish. Stored outcomes and current preconditions prevent an old switch from reinstating its historical mode. Both directions have discriminating lost-reply tests. |
| **F-15A-A03: marker filename poisoning** | **Closed within the stated interrupted-prefix envelope** | `archive_ops.py:247` stages and verifies bytes, synchronizes local staging, recovers a partial final or staging prefix, and preserves a valid final. The worker accepts staging names. Tests exercise interrupted final publication through local and remote-worker adapters and successful retry. Arbitrary conflicting bytes are deliberately preserved rather than overwritten. |
| **F-2: disabled binding serves before startup resolution** | **Closed** | Every bound replica starts with `startup_replay=True`. Startup propagates the specified failures when inactive; the gate clears only after logged recovery and payload/key recovery return. The new test leaves an unresolved entry, injects a KMS failure, observes failed startup, then resolves it on healthy startup. |
| **F-3: configured mode conflated with protection** | **Closed** | `mode` follows committed configuration. Synchronization, warnings and `would_lose` remain separate. The archive obtains both from its canonical snapshot. Tests check unsynchronized `mode=replica` without claiming replica protection, including the validated archive manifest. |
| **F-4: missing startup refusal evidence** | **Closed as a test-design gap** | The new two-cluster case covers a torn frame, an empty local file and a clean prefix shorter than a recorded canonical operation position; startup fails before serving components are established. Its mutant removes that check. |
| **F-15A-A02: shortened-prefix guard** | **Partly closed; retained limit** | The completeness overclaim is removed. The new case reproduces the concealed remote suffix, local disable and re-enable conflict, and checks subsequent refusal plus preservation of remote frames. It intentionally does not prevent position reuse during the preceding outage. The fault-envelope wording remains subject to §5 and the D4 owner question. |

The first review’s limits are dispositioned as follows:

| Limit | Disposition |
|---|---|
| **L-1** | Recorded accurately in I-157: queueing before lock acquisition is outside the append deadline. |
| **L-2** | Recorded in I-157: restart during a copy-only outage keeps memory service closed until recovery or local resolution after disable. |
| **L-3** | Recorded in I-157: whole-log transfers must fit the fixture deadline; no scale qualification follows. |
| **L-4** | Recorded in I-156: disabled-replica WAL retention has no fixture cap or reserve accounting. |
| **L-5** | Recorded in I-158: the disable reaches the remote log only on later resynchronization. |
| **L-6** | **Open, explicitly deferred to 15b.** Disabled secondary copies still require deletion-status and custody accounting. |

## 5. New finding

### F-15AR2-A01 — Low, nonblocking: media loss is attributed too broadly to the trusted-operator exclusion

**Location:** `.dev/wt15/src/upms/README.md:437`, SC-I15A-01 disposition, specifically “Such loss lies outside the trusted-operator boundary of §14.4 step 2.”

**Owning boundary:** D4 documentation and the outstanding D4 fault-envelope question.

**Concrete counterexample:** A storage fault removes an authenticated suffix exactly at a frame boundary while the operator has neither rolled back the volume nor restored an old copy. With the remote unavailable, the resulting prefix follows the trajectory exercised by `test_BK6_frame_boundary_media_loss_stops_serving_on_position_conflict`: control-only startup, local disable, and a conflict detected upon re-enable.

D4 §14.4 step 2 explicitly excludes an operator’s volume rollback as a continuity witness. That does not, by itself, establish that accidental media loss is excluded by the same trust assumption. The current sentence combines the two causes and overstates what its citation establishes.

**Bounded repair:** Distinguish them:

> Operator rollback is outside the stated trust assumption. Clean suffix loss caused by media damage remains a declared combined-fault limit pending the D4 owner’s fault-envelope decision; the guard cannot prove its absence.

Retain the counterexample, detection behavior and open owner question. No new witness mechanism is required by this finding.

**Why nonblocking here:** The implementation’s behavior and the clean-suffix limitation are exposed, and the owner question remains explicit. This finding corrects the justification for the limit; it does not establish a new implementation failure within the intact-local-log operating envelope.

## 6. Regression, tests and fixture assessment

**No additional concrete implementation regression was established in the inspected repair paths.**

With **no replica bound**, startup retains the local reconciliation and recovery path. The new configuration reconciliation calls in request/replay paths are guarded by replica presence; the daemon starts its replica retry thread only for a bound replica. The unconditional assignment at the end of `Instance.retry_replica` therefore does not affect the inspected pilot call paths.

Marker final and staging names cannot match the archive filename grammar. Archive discovery, inventory creation and rotation continue to operate on archive identities. The new reconciliation filter prevents marker names from becoming residual archive copies.

The switch tests inject failure **after a separate connection observes the durable configuration revision and before runtime mode changes**. They check immediate obligations, same-identity retry, background resolution, subsequent commits and old receipts after newer switches. This is appropriate boundary injection for A01, although it is not a real transport-level COMMIT-reply-loss experiment.

The marker tests exercise recoverable partial publication and preserve the valid final’s inode locally. The F-REMOTE path uses the separate worker with rclone’s local backend. It does not establish cloud-provider crash semantics or durability.

**The fixture correction is sound within the documented single-tenant profile.** `ReplicaDbCase` allocates a database per class, while the former class accumulated tenants across methods. Moving the archive round trip into its own class removes that cross-test population. The repaired test explicitly asserts one tenant, captures a payload, validates the archive and its payload identity, then checks both targets through rotation. It preserves the product checks. F-I7-01’s mixed-tenant archive limitation remains a product limitation; this change does not repair or qualify it.

I inspected all 27 `c15a_` mutant definitions and their intended assertions. A separate read-only AST inspection, without importing or executing repository modules, confirmed:

- **654 mutant definitions**
- **27 `c15a_` definitions**
- **0 invalid anchors**

The mutations target the stated failure mechanisms. Anchor validity does not establish a kill, and a setup error, skip, unrelated failure or timeout is not an intended-test kill.

**Execution evidence reviewed:** `wt15_unix3.log` ends with **255 tests, OK, 1 skipped, exit 0**, consistent with the request. The inspected TCP log snapshot had no completion result. I did not verify a completed 27-mutant kill record. The Unix and TCP populations overlap and must not be added as independent coverage.

## 7. Decision

**PASS for increment 15a at `6a8e975a4ff7acd115bf64d7a8a22f9dbbf5b012`, within the stated core-only scope, conditional on:**

1. Completion of the required regression runs against the reviewed candidate, with relevant skips accounted for.
2. Every one of the **27 `c15a_` mutants** being killed by its intended test, against a passing control.
3. The separately required outside-OpenAI-family review.

This decision covers the inspected repairs to marker ownership/publication, switch recovery, startup resolution and configured-versus-effective protection, together with their test designs and the fixture correction.

F-15AR2-A01 is nonblocking documentation debt. SC-I15A-01’s D4 owner question and A02’s clean-suffix limit remain explicit. The 15a/15b split remains acceptable as development sequencing: no full replica-protection claim, complete evidence-case closure, payload-mirror acceptance, physical-secondary qualification, P-2/P-3/P-10 result, deployment or owner acceptance follows.

## 8. Review disclosures

**Material findings:** F-15AR2-A01 above; the retained SC-I15A-01/A02 fault-envelope limitation; and outstanding execution evidence. No new scientific or numerical-method defect was established.

**Realized results and null envelope:** I produced no runtime results and ran no tests. I reviewed source, test and mutant definitions, author reports and a retained synthetic Unix test result, and prepared this review record. Materiality was assessed against acknowledged durability, authenticated continuity, configuration authority, marker preservation and truthful protection. Empirically unexamined areas include actual COMMIT transport failure, power loss, concurrent fault schedules, cloud-provider behavior, full mutation results, payload-mirror recovery, physical secondary failure, OpenBao and qualification workloads.

**Variants:** Yes. I compared three source states—baseline, repairs and fixture correction—and inspected 27 proposed mutant variants. None was executed by me, and I selected no experimental survivor. The fixture correction followed an observed failure. No held-out data were used in this review. The implementation’s complete earlier trial history was not reconstructed; reported offline mutant runs are author evidence, not additional runs by this reviewer.

**Recorded tensions against D1/D2:** I searched local authority, ratification, review and closure records by D1 1.22/D2 1.11 identities, predecessor references, finding identifiers and relevant headings; inspected D1 §§14–15, D2 §14, the core 6.25 findings ledger, Gate 0’s carried-debt record and `history/SEMANTIC_EVOLUTION.md`.

The directly relevant recorded debts remain:

- **F-D122-01**, asserted by Codex/Astra against D1 1.22 §0.1: historical predecessor-label ambiguity; its ratification carries it to the next D1 revision.
- **F625-01**, asserted by Codex against D2 1.11 §2: omitted model-token units in a grouped cell; D-135 classifies it as editorial debt. The ledger records **owner-decided**, with the defining equation governing.
- **SC-D2110-01**, the preceding mixed-unit concern: the core 6.25 ledger records **closed** for the revised method, retaining F625-01 separately.

The inspected D1 review also retains the historical person-guard, proxy and sealed-identity dispositions; this review does not independently re-close their original records. D1 §15 and D2 §14’s open questions remain open. No newly recorded tension defeating these bounded replica repairs was identified in the searched local material.

Native issues and original owner conversations were not queried; the historical corpus was not exhaustively reviewed. These are search limits, not evidence of absence. Recorded asserters are the documents’ content-stated identities, not identities inferred from the Git account.

