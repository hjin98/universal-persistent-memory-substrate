# UPMS Slice 1a-core Increment 15b Fourth Repairs Review (Astra)

**Reviewer:** GPT-6-based Codex, OpenAI family, serving the Astra review role. A more specific model identifier is not exposed.  
**Harness:** Codex API agent.  
**Date:** 24 November 2026.  
**Governing protocol:** SSDP 7.2.1, bound by workplan candidate 4.

This is supplemental **same-family review of Sol’s implementation**, not the required outside-family review. It is informed by the preceding review records and is not blind.

**Subject:** `280206517a68d0dd6bb65c10ee858be4ecf97887`, compared with parent `986644839b3e93c86b0fc5d2d5deee23ab451fdb`. The tracked worktree matches HEAD.

No files were written, created, renamed or deleted. No tests, mutants, product programs or database commands were executed. Hashing, source inspection and mutation checks operated read-only; mutation replacements and syntax parsing occurred only in memory.

## 1. Files and hashes checked

**All 32 supplied hashes matched, including a final recheck.** Changed files were inspected directly; unchanged authority, reviews and context were read selectively at relevant contracts, findings and call sites.

Prefixes below denote literal repository-relative paths:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt15b/src/upms/`
- `T/` = `.dev/wt15b/tests/`
- `R/` = `.dev/runs/`
- `L/` = `.dev/logs/`

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b.md` | `cd822f075fbf414f3036155a7effada454777471d41558d872065c3092054ef6` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Claude_Review.md` | `4d9509e840416807370c0bf26fdcd11bae9cc05fb2241ef921f3d27d8bc9e9ee` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Astra_Review.md` | `e807ac7b4586862f116dbade61e08dadcf7173e50e27df05b9af443d6e5d5e78` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Repairs.md` | `7b2016226f780b0fe50c2ff86c954f36c7a25e26bee3ab98325a012292237284` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Repairs_Claude_Review.md` | `c57bf177b64ea351ee0e80717356f955f6784e04553c2887d40fb4a4d44434b6` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Repairs_Astra_Review.md` | `1615fb39221e5cc107ff1a12073345639b2290ce876b37fc84580855e0caf656` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Second_Repairs.md` | `e934625a8aff330ee72c26724c60848f53e9575b1df29aa2cb3553f3760fad77` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Claude_Review.md` | `d55d80afbb285d4d2fa13666a6d0cbec991ee4b186ac5f318a6579ccd82e2c6e` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Second_Repairs_Astra_Review.md` | `9b996976ddc43e489c9a242c5f6b3229835e629881c90b46c39c6e3e10203c6e` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Third_Repairs.md` | `2a2a5b590d529f5a64c59d7012f3dc8061d0da97f422a7038082ba6c8bda8cac` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Third_Repairs_Claude_Review.md` | `7a76d2ca22e06dd7a224fd54466ae0dbc3681274ccc6615013f23ed27cbc6c84` |
| `W/UPMS_Slice_1a_Core_Increment_15b_Third_Repairs_Astra_Review.md` | `c5f9e368f16ea7d31d6a784ebf075a741d03495ffe9c39ec8d97a124ecb509c2` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `R/s15br4/brief.md` | `c6f3a74caef7acb3f1859286e24272da9b0bc162e4ec6df0e7d9dbf3c7b10fba` |
| `R/s15br4/report.md` | `fb47a375338d16948741fe512fcf580cd1105cb529cb014fe13fedca6b0994cb` |
| `S/README.md` | `90b9c8baa715d390bfafd75e2780cf3f9b4d088c93f7b5af2164e83973c07235` |
| `S/keys.py` | `689602f8c5c62063d9522dba06515680244435648396c13eb5b0d39458ae00b8` |
| `S/replica_backup.py` | `38738151d30ac5f0955ee9567d7aa492f5649ceadc87ad9817d2f837113d394b` |
| `T/README.md` | `c281566e7685880c2bf975916efe632d2da7185fea6577aef0a88bf552fc1b0c` |
| `T/review_mutants.py` | `d125b61f1d2bfc74191e9a1814dfe6c7b1c1d281100c29a1f2ca44bf576c05d8` |
| `T/test_replica.py` | `108780a1510f1a8af73f70bdf2977a3320eccb3bd739321141533b13f8797104` |
| `S/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `S/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `S/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `S/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `S/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `T/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `T/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

Additional bindings checked:

| File | SHA-256 |
|---|---|
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_15b_Fourth_Repairs.md` | `ff2b377d1cebded63ae56f55bc1a8023b339b7831f8aaabb5714b5f1120332ff` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `W/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `W/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `W/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `S/deletion.py` | `2048e7ff6681652c10b79afc78512bfccdb1620c9adaf0b8dc58f2a647b0c285` |
| `S/purge.py` | `e58c9f497f3dd2096e2a5121bdb56025c9baedce1bea42f27fdd2bea7a17dbc1` |
| `L/wt15b_mod5.log` | `9e7ce362430fd00dab8f3bfa93c06d34557eee190a2d0830d8ea04da0afbd4dd` |
| `L/wt15b_unix6.log` — incomplete snapshot | `cdb4ee2aea69cc6a83331bbe96dc2caa9a299d21329efb0336fc02a82e1839a8` |

## 2. SERIOUS CHALLENGE

**SC-I15B-01 remains sustained and open with D4, merged with SC-I14AR-C01.** Successive physical bases and WAL can preserve pending wrapped keys before earlier copies rotate. Conservative accounting prevents an unjustified completion claim but does not establish eventual completion under continuous backup production, including continued WAL spooling during disable.

The implicated contracts remain D4 §§5.2, 12.6, 14.3 and 15, constrained by core §§12.4 and 12.7. Owner Questions 11 §9 records alternatives and a recommendation, not a ruling. Excluding pending keys from logical archives alone would not settle physical-page and WAL containment.

This remains an explicitly open development limit for the bounded fixture review. **No new upstream Serious Challenge is established.**

## 3. Disposition of round-four findings

“Repaired by inspection” below does not mean execution-qualified.

| Finding | Disposition | Basis |
|---|---|---|
| **F-15BR4-A01** — incomplete scan omits custody | **Repaired by inspection** | The exception path records or retains an unbounded secondary residual before `spool_custody` yields. Failure to establish that hold propagates and prevents retirement/completion. Partial recognized discoveries survive. |
| **F-15BR4-A02** — key projection omits attestation | **Repaired by inspection** | `inventory_copies` applies the same unit-specific attestation set used by destruction. It projects `attested_destroyed`, `exit_basis="attested"` and `may_exist=False` for the affected unit, retaining global custody and other units’ holds. |
| **R4-1** — repository identified only by path | **Recorded limit; implementation remains unresolved** | I-166 explicitly identifies the unmounted-mount-point counterexample and assigns identity binding to the off-site transport. This establishes no physical-secondary qualification. |
| Missing single-claim mutants | **Definitions supplied and correctly aimed** | Four new mutants cover omission of the hold, aborting after recording it, allowing reachable-residual attestation, and treating empty root `lost+found` as custody. Intended-test kills remain an execution obligation. |

### A01: failure, persistence and exit paths

The relevant paths are `replica_backup.py:230–296`, `purge.py:334–351`, `purge.py:418–438`, and `keys.py:522–563`.

The previous counterexample no longer survives static tracing:

1. A root or nested enumeration raises `OSError`.
2. `_catalog_secondary` retains recognized artifacts accumulated before the failure and calls `_catalog(..., unidentified=True, directories=[])`.
3. `_catalog` creates a `physical_residual` with unbounded coverage and no rotation deadline, or retains the existing open residual.
4. If querying or recording the required custody fails, control does not reach the context manager’s `yield`; `_retire` and `_completion` cannot proceed through this caller.
5. Otherwise, the residual participates in both physical-key holding and deletion-copy accounting.

The residual cannot expire through ordinary rotation: its `rotation_due` is `None`. A catalogue exit requires a successful scan with no unidentified entries and directory synchronization before the transaction records `verified_removal`. An `OSError` during that synchronization returns to the conservative-hold path. Recognized artifacts found on a successful scan receive their own custody rows before the residual exits.

Owner attestation is a separate, expressly attributed exit. The unchanged predicate permits it for an unreachable target or disabled secondary; a reachable enabled target is refused.

The new host regression combines recovered bytes in nonempty `lost+found` with a later nested `EIO`, then checks the actual catalogue, pending key and deletion status. It also checks that a readable scan still holds custody while the fragment remains, and that removal permits completion. Offline tests cover partial discovery and failure to record the hold. These are appropriately aimed; their execution is not established by this inspection.

The `_primary_spool_custody` split permits verified primary cleanup before secondary reconciliation. That path does not invoke key retirement or deletion completion, so it does not bypass the repaired guard.

### A02: consistency across consumers

At `keys.py:455–468`, the projection is restricted to `unit_data` and uses `_attested_unit_copies`, also used by `destroy_retired`. `deletion._copies` applies the deletion’s attestation to the corresponding copy identity.

The extended host test checks:

- refusal while the secondary is reachable and enabled;
- the deleted unit’s attested key-copy projection and destroyed key state;
- preservation of the global residual row;
- preservation of an unaffected unit’s hold;
- attestation for the disabled secondary.

The projection is explicitly **attested**, not verified removal. The repair does not globally clear the residual.

## 4. New findings

**None established within the reviewed scope.** I found no new concrete implementation counterexample requiring NO-PASS.

Two existing limits remain material:

- The repository-path substitution counterexample remains possible until transport identity is bound.
- Store-proportional work under the commit lock remains subject to F-I15B-C02’s restriction before P-10 or replica deployment.

Neither is closed by this repair or by the decision below.

## 5. Mutants and execution evidence

| New mutant | Claim tested | Assessment |
|---|---|---|
| `c15b_r4_secondary_scan_error_omits_hold` | Failed enumeration must establish conservative custody | Restores the defective return; the catalogue and consumer assertions discriminate it. |
| `c15b_r4_secondary_scan_error_aborts_custody` | Once the hold exists, unrelated custody work may continue | Re-raises after recording the hold; the intended context-manager test discriminates it. |
| `c15b_r4_reachable_residual_attestation_allowed` | Reachable managed residual cannot be attested | Replaces the reachability decision with `True`; both direct and host assertions target the refusal. |
| `c15b_r4_empty_lost_found_holds_custody` | Empty nonsymlink root `lost+found` holds no backup bytes | Removes precisely the exception; the empty-directory assertion discriminates it. |

I also inspected the re-anchored round-three retirement mutant.

Read-only static checking found **698 definitions, including 44 `c15b_` mutants**. For all 44, sequential replacement anchors occurred exactly once, the resulting source parsed, and every intended test method existed. **This establishes neither runtime validity nor a kill.**

| Evidence | Observed status |
|---|---|
| `wt15b_mod5.log` | Terminal result: **243 tests, OK, 33 skipped** |
| `wt15b_unix6.log` | Incomplete snapshot containing one progress dot; no terminal result |
| Sol’s offline checks and targeted kills | Reported in the pinned repair report; not independently reproduced |
| Complete `c15b_` campaign | No completed campaign result established by this review |

The request supplies the repaired TCP run’s commit attribution; the log ending alone does not establish its checkout. The predecessor’s 513-test Unix success does not qualify the changed candidate.

## 6. Decision

**PASS for increment 15b at `280206517a68d0dd6bb65c10ee858be4ecf97887`, within its stated scope, conditional on the outstanding execution evidence specified by the request.**

The conditions remain:

1. The repaired Unix run completes successfully, including the relevant replica host cases.
2. Every applicable `c15b_` mutant is killed by an intended test against the bound candidate.

This is a **conditional technical review PASS**, not a declaration that those conditions have been met.

I checked the complete repair diff, supplied hashes, governing scope and authority, incomplete-scan handling, durable-hold failure propagation, partial discovery, residual exits, primary-cleanup separation, deletion/key consumers, subject-specific attestation, new test assertions and mutation targets. The round-four blocking counterexample is repaired by inspection.

SC-I15B-01/SC-I14AR-C01 remains open. Under workplan §4.1, this review closes no whole contract case. It grants no implementation acceptance, deployment authorization or physical-secondary qualification, and it does not supply the required outside-family review.

## 7. Closing disclosures

**Material findings.** No new material defect was established. F-15BR4-A01 and A02 are repaired by inspection; execution closure remains pending. The existing Serious Challenge and deployment limits remain as stated above. No subagents were used. This message is the authorized review record; repository persistence is left to its custodian.

**Realized results and null envelope.** I produced static hash, anchor and syntax observations, and reviewed an existing test-log result and reported offline results. I ran no product tests or mutants and produced no scientific results. Examined: the repair, relevant custody/destruction/completion/attestation paths, tests, mutation definitions, authority bindings and prior findings. Materially unexamined: runtime reproduction, completed repaired Unix execution, the full mutation campaign, crash durability and replay under these repairs, populated upgrades, physical restore, remote-filesystem behavior, timing and deployment. Materiality was assessed against truthful custody accounting, justified exits and agreement among status, inventory and destruction.

**Variants.** I compared two implementation revisions and applied 44 isolated mutation edit sequences in memory for structural checking. I semantically examined the four new mutants and the re-anchored round-three mutant. No product variant was executed or selected for delivery; no held-out data was used. Earlier repair history was considered through its records, without reconstructing its complete trial count or selection history.

**Recorded D1/D2 tensions.** I searched the local D1 1.22 and D2 1.11 texts, their ratifications, semantic history, named reviews, the core-6.25 closure ledger, owner questions and preceding increment reviews. Searches covered current/predecessor identities and deletion, erasure, backup, recovery and custody terms.

- **F-D122-01:** Codex/Astra records the D1 predecessor-label defect as nonblocking editorial debt; the owner’s D1 ratification carries it forward.
- **F625-01:** Codex records D2 1.11 §2’s unit-cell omission; the owner records editorial-debt disposition under D-135, and the Astra ledger retains that disposition with the defining quantities governing.
- **TE-R09 and R64-04:** the Astra ledger records closure against earlier deletion/history/recovery contracts. Those recorded entries do not qualify this implementation.
- **SC-I14AR-C01/SC-I15B-01:** the relevant current backup/destruction tension is already raised as a Serious Challenge. Claude’s Owner Questions 11 remains a question record.

I found no additional unraised D1/D2 tension bearing on these repairs within that bounded search. Remote native issues and original owner conversations were not searched; no native issue connector was available. This decision relies directly on D3/D4 custody contracts and makes no new judgment of D1 scientific adequacy or D2 numerical validity.

