# UPMS Slice 1a-core Increment 6a Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The requested invocation names GPT-6 Astra (`gpt-6-astra`); the exact deployment identifier is not independently attested here.  
**Harness:** Codex, read-only repository inspection; no subagents.  
**Date:** 20 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-design independent implementation-review skill used.

This is outside-family review of the stated Claude-authored package. It is not blind and shares model-family and documentary dependencies with earlier Astra reviews. Counterexamples below are source-derived, not executed.

## 1. Files and hashes

All **24 supplied hashes matched at entry and completion**.

Observed HEAD: `cdf4dda46256bc3e5d0b74ec6cd1179448671a92`. Implementation changes were compared with predecessor `06ec3cb`.

Paths are repository-relative; `active/` means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `63ca3044d46227f28511484a49fe9b969d57791cac31832e9218f941f8ebcc22` |
| `active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `active/UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `active/UPMS_Slice_1a_Core_Increment_6_Fifth_Repairs_Astra_Review.md` | `4e02acbc9c50dfc78e55341dc20b86a7415a180ad3f2fae2e8543c760c9aef55` |
| `src/upms/README.md` | `31eb6bc8eec0b47f6306b0bef4a2e6561f5d5510eb5cd5eb15f4e97f281fb1eb` |
| `src/upms/credentials.py` | `587ae6b21a2076f5356174d66c04219bfa30bc4288bb50db8081af61bab8877b` |
| `src/upms/db/migrations/0004_credentials.sql` | `d67bc5a04c7d7a8601462625348e86e7b984a70794bbcfd80e1c1a2a9553fe17` |
| `src/upms/db/migrate.py` | `3e63151d24527b43ade64855c5c4d756fa1f7225d9d7f069568dad044bfc1d76` |
| `src/upms/restore.py` | `870da714d083571c6cec733626057a4fd446057015512b7c85e8baa649392f38` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` |
| `src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` |
| `tests/test_credentials.py` | `0cb5e6f18b34d7182e3fd49a63869160efdbecbc46ab4c94432d3e9965efd9f8` |
| `tests/test_restore.py` | `21acceb19fbfb28a4e536f89b7d26dc16ccd23514316cf9a3b30860b6683694b` |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |
| `tests/README.md` | `0b693a84371ac5f1efdee13b18e1141eb219850daf3c6864099ca1c9cf4c9a1d` |
| `tests/review_mutants.py` | `c1c0d55886a8eadd9c6d58c1d2d22a6fa06a64ecd2a6e0dffb831830980afaf5` |
| `tests/review_mutants_result_increment_6a.md` | `5fe2b30f8e2159249b8ec676c3e98abf62441e7f144e276e2fc4f502c1d0ae49` |
| `probes/gate0/p13_full_round_trip.py` | `5e0a183c38e3149c713bb3f12fcc8d5909218cef101faa9110318d8072cd9a32` |
| `probes/gate0/test_p13_full.py` | `02af63e62e992940ee0c109c717632ad59a6a78f660427af960a4d4721ad8715` |

Additional authority, dependency and evidence bindings inspected by relevant section, search or diff:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/logged.py` | `76497e5198f0c0087d9366b462c5be78f7a3252e20f7bc99803173d8b2b420a5` |
| `src/upms/backup.py` | `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87` |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` |
| `probes/gate0/README.md` | `48363481066183e73553fa2d33a5649f78d2efa5f7e43b6bb3bb3c2210354d30` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Gate0_Probe_P13_Full_Script_Astra_Review.md` | `4784c015f522ccce4b84a59552c01d4bedecd9a4dc707c054024eadf34e0f954` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `workplans/README.md` | `f1eacfbc76f826399cd23cda6a1a5f509542ee53043042eedc63a94a9d860de7` |

The source-tree digest, recomputed using the mutant runner’s `.py`/`.sql` hashing procedure, is `e653270d29167404aa41144960bc00af19f71d88388a269fcabf0872a327c20f`, matching the reported mutant run. This establishes source correspondence, not independent reproduction of its outcomes.

## 2. SERIOUS CHALLENGE

### SC-R6A-01 — Answered at specification level; implementation closure remains open

D-173 and ratified D4 0.51 §14.7 resolve the former specification gap: archive recovery replaces credentials under a new server key, authorized by the kit. I found no new contradiction requiring a change to that rule.

The implementation now supplies replacement credentials and verifies them on correctly paired instances. Nevertheless, F-R6A6A-01 below permits the owner commands to use authentication from another instance carrying the same restored identities. Consequently, the claim that these commands require **this restored instance’s replacement credential** is not established.

**Disposition:** Keep SC-R6A-01 open for implementation closure. Its original specification question is answered; the remaining blocking repair belongs to D4 implementation. Deferred tokens, live-instance replacement, full scratch restoration and front-end integration remain outside this increment.

No new Serious Challenge to D1, D2 or D3 is established.

## 3. Findings

### F-R6A6A-01 — High, blocking: owner authentication is not bound to the instance being changed

**Locations:** `src/upms/restore.py:304–320`, `526–535`, `725–738`, `922–930`; particularly `owner_entry()` at lines 530–534.

**Contract:** D4 0.51 §14.7, “What it establishes”; §§14.4 and 14.6; reading I-58.

`owner_entry()` authenticates against `auth.conninfo`, verifies ownership there, and compares only the tenant identity with the target tenant. The target database or committer is supplied separately. Neither acknowledgment nor resolution nor review establishes that the supplied gate belongs to that target.

Tenant and principal identities intentionally survive restoration, so tenant equality cannot establish instance equality.

**Concrete counterexample:**

1. Provision instance A, retaining its real `Authenticator` and owner credential O₁. Build an archive.
2. Restore the archive into fresh instance B with separate credential places. B has a new server key and owner credential O₂, but the same tenant and owner identities.
3. Call:

   ```python
   restore.acknowledge_unproven(
       restore_id_b,
       core_conninfo=core_b,
       data_dir=data_b,
       confirm_warning=lambda warning: True,
       auth=gate_a,
       owner_credential=o1,
   )
   ```

4. B supplies the `closed_unproven` row and tenant identity. `gate_a` authenticates O₁ against A. A’s owner and tenant checks succeed.
5. The function changes **B** to `replaying` and completes B’s restore without presenting O₂.

After B opens, the same pairing of `ops_b` with `gate_a` allows `resolve()` and `review()` to act using O₁: their subsequent target-side authorization checks the preserved owner identity, not B’s credential.

The trajectory also works with two independently restored instances of the same archive. It needs no forged authenticator, altered database row, private-method bypass or live-instance overwrite.

**Bounded repair:** Bind the authentication gate to the actual command target. Prefer one instance-owned context, or reject a gate whose database/instance binding differs from the target before authenticating or mutating. Ownership must be checked against that same target. No new general registry is needed.

Add focused cases using two genuine instances with identical tenant/principal identities and different credentials. Wrong-instance authentication must leave acknowledgment state, resolution log and review revisions unchanged; the correct replacement owner credential must still work, and service credentials must remain refused.

**Possible claim limit:** The library could explicitly retain a trusted caller obligation to pair gates and targets correctly. That would support a narrower composition claim, but would not establish the submitted claim that the trusted-caller authentication limitation is removed. This review does not silently add that exclusion.

### F-R6A6A-02 — Medium, nonblocking evidence limitation: BK-11 branch coverage is broader in the wording than in the checks

**Locations:** `src/upms/README.md:158`; `tests/README.md:66`; `tests/test_credentials.py:290–315`, `348–443`, `448–467`.

I-56 accurately identifies the major deferred features, but “built and tested: (a), (b), (c), (d) and (f)” needs checkpoint-specific qualification.

In particular:

- Branch (f)’s `second_restore()` ends by asserting `restore_unproven`. It never acknowledges that restore, reaches its C3, or checks its newly committed restore record/log entry.
- The successful rerun in (c) checks authentication and stale-file removal while the restore remains unacknowledged. It does not exercise the complete post-opening branch.
- Branch (d) establishes authentication ordering and refusal during the held startup, but does not subsequently complete the restore and inspect C3.
- The source instance remains available to the credential tests for comparisons. These are fresh-target restoration tests, not destruction of all source resources.
- Branch (g) observes before and after a completed test restore, as I-56 states; it does not observe during the load.

**Concrete counterexample to the evidence claim:** A defect that omits or corrupts the **second restore’s** `credentials_replaced` when `_complete()` processes an archive already containing a restore record would not be observed by `second_restore()`: that helper stops before invoking the affected completion path.

This does not establish that such a product defect exists. It establishes that branch (f) does not provide its full C3 evidence.

**Bounded repair:** Narrow the mapping to the checkpoints actually exercised. If full serving-branch coverage is claimed later, acknowledge the relevant restores and check their records and authentication after opening. The scope correction is sufficient for this increment’s evidence description; deferred features need not be built merely to eliminate the wording gap.

## 4. Readings and evidence assessment

| Reading | Disposition |
| --- | --- |
| **I-54** | **Admissible concretization.** Named server secret, 256-bit principal secrets, separate credential files and hex encoding fit §§4.1–4.2. CLI/default-directory implementation remains explicitly deferred. The archive’s named export does not select the server secret. |
| **I-55** | **Admissible within the fresh-instance path.** Replacement occurs while `loading`; the SQL update changes only `credential_hmac`; pending writes precede departure from `loading`; renames precede the returned unproven prompt. Requiring exactly the owner and seven services matches §4.1. |
| **I-56** | **Admissible with corrected coverage wording.** Deferrals of (e), interrupted/full (g), tokens and the daemon are accurate. P’s substitute stimulus produces the required undecided-entry/no-idempotency-row state. Apply F-R6A6A-02 to branch/checkpoint claims. |
| **I-57** | **Admissible for the inspected startup sequence.** A fresh gate refuses while `loading`, completes available pending renames before setting readiness, and refuses KMS unavailability. The held-startup trace distinguishes the supplied early-authentication mutant. This does not independently qualify power-loss recovery, missing credential files or arbitrary concurrent startup/configuration changes. |
| **I-58** | **Not established as written.** Correct-instance owner and service discrimination is present, but F-R6A6A-01 leaves the target/gate pairing trusted. Repair that binding or explicitly retain the narrower caller obligation. |
| **I-59** | **Admissible as an explicitly incomplete composition.** Proven sessions remain resumable, and the test obtains the transmitter identity using its replacement secret. `session_open()` itself still accepts a principal identity; the absent front end must enforce the authentication-to-session binding. The test demonstrates the composition, not universal enforcement at `session_open()`. |
| **I-60** | **Admissible.** Both restore-line components are retained. New restore metadata is included, while replay of older entries uses `None` for the absent field. |
| **SC-R6A-01** | **Specification answer accepted-current; implementation closure remains open**, as §2 states. |

No reading requires changing D1 or D2. I-58’s failure is a D4 implementation defect against a coherent requirement, not a reason to weaken §14.7.

### What the inspected implementation establishes

On the correctly paired, fresh-instance path:

- The new server key is stored through the key-store interface. Archive construction selects scope keys, the log key and signing key explicitly; it does not enumerate all named secrets.
- Each replacement secret is generated independently and written through the exclusive-create, mode-0600 pending-file path, with file and containing-directory synchronization.
- All principal HMAC updates occur in one database transaction. The update does not change identities, attribution fields, commit metadata, permissions, configuration or grants.
- The load-state transition occurs after database, key and payload loading and installation of the recovery log. Renames then run owner first.
- The supplied interrupted-load and interrupted-rename trajectories have appropriate gate ordering.
- Generated replacement metadata contains only time and principal identities. The new restore record, replay path and status line preserve it without deliberately adding credentials or credential hashes.
- Correctly paired owner-command calls authenticate before their intended mutations; a service principal fails the owner check.

The rename implementation treats an absent pending file as an already completed rename. Its inspected guarantee therefore assumes the correct credential places and intact files; no separate proof of final-file completeness is performed.

### BK-11 and mutants

The seven new test methods provide useful, targeted evidence for the implemented portions. C1 compares every current principal field, requiring each HMAC to differ, and compares the represented permission/configuration/grant state. Branch (a) exercises acknowledgment, disposition and review; branch (b) checks replay and session preservation. Branch (d) includes the specified second startup variant and a sequence-based oracle.

The nine hand mutants target real changed paths. Their reported kills support those particular discriminations. They do not cover wrong-instance gate pairing, all BK-11 checkpoints, absent front ends or deferred token behavior.

The recorded **309-test control run**, **9/9 mutant kills**, and reported **six probe tests** remain author-reported execution evidence. I inspected their definitions and the mutant summary, not raw execution records, and reran none.

## 5. Increment decision and regression scope

**NO-PASS for increment 6a within its submitted scope.**

F-R6A6A-01 is the blocking counterexample: the new owner-command boundary can mutate a restored instance after authenticating a credential belonging to another instance with the same preserved identities.

The verdict does not reject D-173 or the replacement design. The key generation, HMAC replacement, pending-file sequence and correctly paired authentication path substantially implement the accepted contract.

I checked the package identities, accepted authority, baseline diff, replacement and startup paths, archive key selection, owner-command consumers, metadata/schema compatibility, test assertions, mutant definitions and probe predicates.

Beyond the new authentication-binding defect, I established no additional regression in the inspected increments 1–6 paths. The existing resolution lock, request identities, receipt recovery, replay classifications and ordinary committer restore-state refusal remain. The shared test bootstrap now provisions credentials through the new path. This is bounded source review, not independent requalification of all earlier increments.

## 6. Revised P-13 probe decision

**PASS for fitness for one envelope run within the existing library-level and exclusive-folder scope.**

This decision is separate from the increment’s NO-PASS. The probe constructs each gate from that restore’s database and key store and therefore does not exercise F-R6A6A-01’s mismatched pairing. Its result must retain that finding and cannot close SC-R6A-01.

The revised credential comparison implements profile 0.60’s exception without broadening it:

- `credential_hmac` is the only newly excluded principal column.
- Every other principal field remains in the existing canonical fingerprint comparison.
- Principal identity sets must match, every HMAC must differ, and the principal count must be eight.
- Every replacement secret must authenticate as its expected principal.
- Every earlier secret must receive `unauthenticated`.
- The restore record must name every expected principal.
- The source credential files are removed with the simulated machine, and restored secrets use separate credential places.
- A’s acknowledgment uses its replacement owner credential through its own gate.

These conditions are included in the final pass predicates, rather than merely reported.

The retained comparison and execution limits still apply:

- Canonical equality is measured by counts and MD5 multiset fingerprints of row text, not literal per-row witnesses or adversarial collision resistance.
- Existing exclusions of `scope.containment`, `session.ended_by_restore` and `epoch` remain; only scope containment is separately checked by this probe.
- Containment is primarily observed through stored state. The previous F-P13F-01 limit on consumer-level enforcement remains.
- A receives no surviving-log input; the original log physically remains for B. Both restores share one downloaded archive and one process/cluster experiment.
- “Every payload” covers the probe’s event payloads. It is not a fresh qualification of every protected field type.
- Timing remains the declared library phases: discovery/validation plus restore, including acknowledgment for A. It excludes subsequent comparisons and other operational work.
- The prior exclusive-folder, transfer-timeout, cleanup/interruption and synthetic-corpus limits remain. The reused stage-1 script and backup dependency match their previously reviewed bytes.
- The older profile-0.58 run supplies no result for this revised oracle.

A successful run would establish its observed profile-0.60 library trajectory. It would not establish full BK-11 coverage, general authenticated recovery, Gate 0 passage, owner acceptance or deployment authorization.

## 7. Disclosures and fresh recorded-tension search

**Material findings:** F-R6A6A-01 is a blocking authentication-target binding defect. F-R6A6A-02 limits the claimed evidence coverage. SC-R6A-01 remains open for implementation closure. No new empirical scientific finding was produced. Materiality was assessed against authenticated control of restored state, preservation of identity and permissions, recovery ordering and the strength of the supporting evidence.

**Realized results:** I produced hash, diff and source-search observations and this review record. I ran no tests, mutants, restores, probes or network operations. I reviewed the author’s recorded mutant outcomes, reported test outcomes and documentary prior findings. I did not independently evaluate envelope performance, cloud behavior, process-failure behavior, power-loss durability or raw experimental records. This is bounded review evidence for subsequent gate work.

**Variants:** I compared two implementation source states, the submitted candidate and `06ec3cb`; reviewed nine hand-mutant definitions and the inline alternate startup; and inspected the six probe test scenarios. I reasoned about alternative execution trajectories but created and executed zero implementation or experimental variants. No held-out data or empirical winner selection was used. The author’s complete development and selection history was not reconstructed.

**Fresh tension search beyond earlier reviews:** I searched the current workplan index, semantic history, local finding records and closure ledger using current and predecessor D1/D2 identities, recovery/history/credential terms, D1 F-31/F-39 and named predecessor findings. I read the current ratifications, D1 F-31, D2 §0.2, relevant core recovery clauses, the core-6.25 ledger and subsequent R-19/R-20 and 6.26 dispositions.

| Records and native asserter stated in their contents | Recorded status and applicability retained |
| --- | --- |
| **TE-R09, TE-R20, R-03, F62-07** — Astra’s ledger carrying earlier findings | Historical closure under the ledger’s bound recovery/history contracts. Those closures are not transferred wholesale to archive-only recovery. Current D1 F-31 and core 6.29 require honest disclosure of incomplete restoration. |
| **TE-R11, TE-R17, V4-12, V4-15** — inherited findings recorded by Astra’s ledger | Open propagation, terminal-warrant and exchange obligations remain. This increment provides no closure. |
| **R-19, R-20, F621-01** — Astra’s ledger, item-closure record and 6.26 review | The older ledger records open obligations. Later records establish bounded R-19 closure and candidate-text dispositions of R-20 and F621-01. They do not establish runtime qualification. |
| **F-D122-01** — D1 ratification recorded by Claude as the owner’s decision | Predecessor-label editorial debt carried to the next D1 revision. |
| **F625-01** — ledger and D-135, recorded by Claude | Owner-decided D2 unit-cell editorial debt; the explicit defining equation governs. |
| **SC-P6-01** — ledger and ratification | Owner-decided design response; operational qualification remains required. |
| **Language-tagging cost** — Claude’s finding of 19 November | Open capture-performance concern, based on limited synthetic timings; outside this credential repair and not independently remeasured. |
| **SC-R6A-01 / F-R6-01** — prior Astra review and Claude implementation record | D-173 and ratified §14.7 answer the design gap; this review retains implementation closure as open. |

D2 §0.2 assigns recovery structures and product behavior to D3/D4. Within this searched scope, I found no additional unraised D1/D2 tension changing the bounded decisions above.

No connected native issue-search tool was available; external issue systems were not searched. Original owner conversations and complete historical evidence chains were not accessed. Attribution follows record contents, not independently verified human or agent identity.

Memory was used only to orient review conventions; current authority and candidate identities were checked from repository files.

No file was created, edited, renamed or deleted. This message is the review record for the invoking process to save.

