# UPMS Slice 1a-core Increment 15b Second Repairs Review (Astra)

**Reviewer:** GPT-6-based Codex, OpenAI family, serving the Astra review role; a more specific model identifier is not exposed.  
**Harness:** Codex API agent.  
**Date:** 24 November 2026.  
**Governing protocol:** SSDP 7.2.1, bound by workplan candidate 4.

This is **supplemental same-family review of Sol’s implementation**, not the required outside-family review. It is informed by the earlier reviews and is not blind.

**Subject:** `314b7588e1967b7706690b405cbd70a2e68226e0`, compared with parent `75a14a5071ae88d3f0650e3313eed1acb09ca04a`. The tracked worktree matches HEAD.

No files were written, created, renamed or deleted. No tests, mutants, product programs or database commands were executed.

**1. Files and hashes checked**

All **30 supplied hashes matched**, including a final recheck. Changed code and tests were inspected directly; unchanged context and authority documents were read selectively at relevant contracts and call sites.

Prefixes below are literal repository-relative paths:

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
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `R/s15br2/brief.md` | `643203d520021f8b183b88c01bc0e0ebf7b48e4f055ecf708f729427b4df1cdc` |
| `R/s15br2/report.md` | `f2903b18689ba1e2b4b4c0d99ede2ff2a872583c89ad8f670a82bbbe7b8db75d` |
| `S/README.md` | `a617679f07432fe741d8132c7f6a0ec37be0465809f5ded4b7b5d444307e5d60` |
| `S/db/migrations/0018_replica_resync.sql` | `164fa64c10e64d97b13dfc78413c4edaf40c544bce4237ade47aea7bd94245d6` |
| `S/deletion.py` | `7e1bfd0c12f3e10b87bfecd82967f58637fac5efeacd89e5e944688d8d2479b6` |
| `S/keys.py` | `c22b18886a03a814da4fb86c92b9bcf656bef33c3fcd4aa373bf2d5fc166eba2` |
| `S/purge.py` | `e58c9f497f3dd2096e2a5121bdb56025c9baedce1bea42f27fdd2bea7a17dbc1` |
| `S/replica.py` | `5ba38b5508dac98d43a66db23df6e520ed7ea3987ec23e911880a20f94b1772e` |
| `S/replica_backup.py` | `663be060058ba73e136764f56aa18fab68d5cf14f895b84731f239927119fae1` |
| `T/README.md` | `568df10a3fbd34a2b6062a2ce02ee6b375b18506c4f4004217a746168a77b1e8` |
| `T/review_mutants.py` | `8cff4fc37c41b4d83c35c9bb5a86efb445e4d8e87ff3e2754764ad08a63491f9` |
| `T/test_replica.py` | `13d26cf0500414095001d896b94eab12d789af2653f0a82dd6ad5e766a9692ad` |
| `S/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `S/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `S/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `S/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `S/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `T/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `T/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

Additional authority, context and evidence bindings:

| File | SHA-256 |
|---|---|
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
| `S/daemon.py` | `048c53254e1375b1d239f22899f73042bab4df8c455d38d3117db674ec6cda03` |
| `S/db/migrate.py` | `46f8527eb1c64258b945fc650782161addc8ad17d287e543bb781d6678a4323b` |
| `L/wt15b_mod3.log` | `9a17216209c39ad6b637ebdb4503090f0eb79fd1abe4a08bce45a1c6f771e689` |
| `L/wt15b_suite2.log` — incomplete snapshot | `75cb3bcbfbb21677b8d28332ca24a7156f65f5057a8b12c78e9fd4b27d849c10` |
| `L/wt15b_unix4.log` — incomplete snapshot | `5ec1f7e700f37c3d0b2981d04855fc34b94aaa15457b05ca571817442d228f81` |

**2. SERIOUS CHALLENGE**

**SC-I15B-01 remains sustained and open with D4, merged with SC-I14AR-C01.** The implicated contracts remain D4 §§5.2, 12.6, 14.3 and 15, constrained by core §§12.4 and 12.7.

The existing counterexample remains: B₀ holds a pending wrapped key; B₁ copies it before B₀ rotates; successive physical bases or WAL perpetuate the hold despite each individual backup’s timely expiry. Conservative custody accounting does not resolve that completion problem.

Owner Questions 11 §9 records proposed alternatives, not an owner decision. Its proposed exclusion must address physical cluster pages and WAL as well as logical exports. I-166–I-168 do not resolve this challenge.

This remains a disclosed development limit for the bounded review. **No new upstream Serious Challenge is established.** The new finding below concerns a finite workload and an implementation predicate, independently of continuous backup production.

**3. Disposition of round-two findings**

“Closed by inspection” does not mean execution-qualified.

| Finding | Disposition | Basis |
|---|---|---|
| **F-15BR2-A01** | **Closed by inspection for the identified publication paths** | `_publish` names temporaries by artifact. Both catalogues recognize residue. `_remove_artifact` removes associated residue, synchronizes the directory and checks absence before the caller records an exit. Spool removal and secondary rotation use it. Unrecognized entries create unbounded `physical_residual` holds without automatic expiry; an absent repository does not establish their removal. |
| **F-15BR2-A02: upgrade** | **Excluded under the stated fresh-fixture scope; not repaired or qualified** | The exclusion is reasonable for disposable development databases. It does not establish compatibility with retained databases. See the scope qualification below. |
| **F-15BR2-A02: effective completion** | **Closed by inspection** | `_status` tests every listed copy’s `may_exist`, plus unresolved copies and staging. Recorded `managed_complete` or `complete` is projected as `purged_live` while any such hold remains. |
| **F-15BR2-A02: resynchronization exit** | **Closed by inspection for deletion-scoped secondary copies** | `resynchronized` now selects `purged_live`, `managed_complete` and `complete`, and records exits for the actual pending secondary surfaces. |
| **N-1** | **Closed by inspection** | `state`, `recorded_state` and `copies_may_exist` are computed together. Pagination carries the summary and binds the complete projection’s digest. Lifecycle progression and attestation eligibility still read the stored row. `copy_state` no longer reverses recorded completion. |
| **N-2** | **Original premature-destruction trajectory repaired; repair incomplete** | Inventory and destruction share `_disabled_standby_hold` for the affected result keys. The new predicate introduces an indefinite hold when retirement follows the first resynchronization: F-15BR3-A01 below. |
| **N-3** | **Closed by inspection** | A purge before the first enable excludes mirror and mirror-staging custody. Historical standby custody remains conservatively listed and can exit through resynchronization, including for recorded completed deletions. |

**Upgrade scope qualification.** “No database exists” and “migration 18 has never been applied” should be understood as claims about **retained databases requiring support**, not literal claims that no test database ever used those definitions. The fixtures create migrated databases, and the reported predecessor runs exercised them.

I found no evidence identifying a retained or deployed database wrongly excluded by the fresh-fixture scope. I did not inventory running databases. A retained database with the old migration-18 digest would encounter migration-integrity checks; it needs an explicit compatibility decision rather than being silently covered by I-168. A retained populated `613b793` database would likewise reopen the excluded reconciliation obligation.

**4. New finding**

**F-15BR3-A01 — Medium, blocking D4 conformance: a side-effect result key retired after the first resynchronization remains held indefinitely**

**Locations:**

- [keys.py:503](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/keys.py:503), `_disabled_standby_hold`, especially line 515.
- [keys.py:539](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/keys.py:539), its use by `destroy_retired`.
- [purge.py:267](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/purge.py:267), `mark_verified`, and lines 291–297, which retain the first verification for a disable.
- [purge.py:150](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/src/upms/purge.py:150), result-key retirement in `_clean_fields`.
- [test_replica.py:1010](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt15b/tests/test_replica.py:1010), the new test’s ordering.

**Contract:** D4 §15’s pending-key destruction and copy inventory; the repair brief’s N-2 requirement; I-167’s claim that verified replay covering retirement permits the hold to end.

**Concrete counterexample — static trace, not an executed reproduction:**

1. Use the replica/mirror fixture with no outstanding physical or archive holds. Create U and a sealed preview result R citing U. R’s key is created at position **10**.
2. Disable the replica at **20**.
3. Re-enable it and complete verified resynchronization at **30**, while U and R remain live. `replica_resync.verified_position` becomes **30**.
4. Subsequently delete U. At **40**, `_clean_fields` clears R’s sealed result and sets R’s key to `destroy_pending`, with `unused_position = 40`.
5. Let the healthy standby replay beyond **40**. R has no deletion row naming R in `units`; its deletion-copy list is empty.
6. `_disabled_standby_hold((20, 30, first_enable), 10, 40, None, [])` returns **true**: the key predates the disable, and `40 >= 30`.
7. Every `destroy_retired` attempt therefore skips R’s key. Further successful replica retries cannot discharge it: `mark_verified` is false once **30** exists, and the upsert only replaces a record for a **later disable**, not a later verification of the same disable.

The key remains pending despite verified replay of its retirement and no remaining backup holds. Repeating ordinary purge and resynchronization work does not resolve it. A new disable/re-enable cycle can change the predicate, but requiring an unrelated configuration cycle is not the specified cleanup path.

The added N-2 test exercises **retirement before first resynchronization**. That makes `unused < verified` and misses this inverse ordering.

**Consequence and severity:** this conservatively retains a wrapped key rather than falsely claiming erasure. Nevertheless, it violates the finite-workload destruction behavior and leaves the new repair without its required exit. It does not depend on the pending owner ruling about recurring backups.

**Bounded repair:** preserve the first-resynchronization boundary used to classify post-disable creation, but let the shared key-hold predicate consume verified replay covering a **later retirement**. Use the existing replay/admission owner or a narrowly scoped retirement exit; do not simply advance the first boundary and thereby change its other meaning. Inventory and destruction must use the same evidence.

Add a regression that creates R before disable, completes resynchronization while R is live, retires R afterward, verifies replay and absence of other holds, and expects destruction without another configuration change. Pair it with a negative control whose retirement has not replayed.

**5. Tests, mutants and evidence**

The seven new mutants are aimed at the stated claims:

| Mutant suffix after `c15b_r2_` | Assessment |
|---|---|
| `physical_residue_survives_rotation` | Removes residue cleanup. The real-filesystem test should fail before a successful custody exit, including through the remaining absence guard. |
| `unknown_physical_files_unlisted` | Removes conservative residual inventory; the test checks both storage targets. |
| `status_hides_secondary_custody` | Restores the restricted copy-kind projection; offline and host assertions discriminate it. |
| `moves_recorded_state_backwards` | Restores backward lifecycle progression under a hold. |
| `completed_secondary_exits_skipped` | Excludes completed deletions from resynchronization. |
| `side_effect_key_loses_standby_hold` | Removes the new destruction hold; tests premature destruction, not the later-retirement liveness defect. |
| `pre_enable_deletion_lists_mirror` | Removes the pre-enable purge exclusion. |

Read-only parsing found **693 mutant definitions**, **39 `c15b_` mutants**, and **seven `c15b_r2_` mutants**. Every anchor in the 39 `c15b_` definitions occurred exactly once when processed in order. This was an in-memory text check; no mutant tree was created or executed.

The publication-death test exercises real process exit and real file residue, but doubles the database boundary. The status unit test doubles `_copies`; the host test supplies complementary integration coverage. Those are useful, explicitly bounded checks.

The inspected module log ends with **381 tests, OK, 32 skipped**. The inspected full-suite and Unix logs had no terminal result at their hashed snapshots. Sol’s four offline mutant kills remain reported evidence; I did not independently reproduce them. Completion of the required runs and intended-test kills for all 39 `c15b_` mutants remains outstanding for this review.

**6. Decision**

**NO-PASS for increment 15b at `314b7588e1967b7706690b405cbd70a2e68226e0`, within its stated scope.**

The decision rests on **F-15BR3-A01’s concrete finite-workload counterexample**, not on the excluded populated upgrade or the existing continuous-backup limit.

The physical publication-residue repair, effective-status projection, completed-deletion resynchronization and early-purge mirror exclusion withstand this source review. Their execution evidence remains conditional. The existing commit-lock scalability and V-16 timing limits remain open; this review grants no deployment, physical-secondary qualification, whole-case closure or owner acceptance.

**7. Closing disclosures**

- **Material findings:** F-15BR3-A01 is newly established by static tracing. SC-I15B-01/SC-I14AR-C01 remains open. No new scientific or numerical finding was established. No subagents were used. This chat record is the authorized delivery; repository persistence remains for the review custodian.
- **Realized results and null envelope:** I produced no product execution results and ran no tests. I reviewed existing test-log output and reported checks, and produced hash and source-anchor observations. Examined: the repair diff, affected custody/state/key consumers, tests, mutants, authority and scope records. Materially unexamined: live migration, actual replay of the new counterexample, completed Unix/full-suite outcomes, mutation outcomes, physical restore, timing, deployment and an exhaustive review of unchanged modules. Materiality was judged against truthful custody exits, state consistency and eventual cleanup after verified removal.
- **Variants:** I directly compared two implementation revisions, reviewed seven new mutant variants semantically, and checked anchors for 39 existing mutant definitions. No variant was executed or selected for delivery. Earlier implementation trajectories were considered through review records. Upstream trial counts and selection history were not reconstructed; this is not a whole-project variant count. No held-out data was used.
- **Recorded D1/D2 tensions:** I searched the accepted D1 1.22 and D2 1.11 texts, their ratifications, semantic history, named reviews and the core-6.25 closure ledger using current/predecessor identities and deletion, erasure, custody, backup and purge terms. I also searched owner records for SC-I14AR-C01/SC-I15B-01. F-D122-01 remains recorded by Codex/Astra as editorial predecessor-label debt, carried by the owner’s D1 ratification. F625-01 remains recorded by Codex and the Astra ledger as D2 unit-cell debt, owner-decided under D-135. The ledger records TE-R09 and R64-04 as closed for the earlier deletion/history/recovery contracts; those entries do not qualify this implementation. The current backup tension is already explicitly raised as a Serious Challenge and remains pending in Claude’s Owner Questions 11. I found no additional unraised D1/D2 tension bearing on this repair within that search. Remote GitHub issues, original owner conversations and unmatched historical terminology were not searched; no native issue connector was available. The decision relies directly on D3/D4 custody and destruction contracts, not a new judgment of D1 scientific adequacy or D2 numerical validity.

