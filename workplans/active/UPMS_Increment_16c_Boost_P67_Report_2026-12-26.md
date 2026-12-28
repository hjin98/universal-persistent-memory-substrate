# P67 · Amendment 21 implementation report · 26 December 2026

## F138 behavior before edits

| Authority and rule | F138 behavior | Assessment |
| --- | --- | --- |
| Texts 1 and 3, admission at `sending`, including before the first byte | `release.begin_send` moves a committed right to `sending`. `mcp` writes after the transition and reports completion afterwards. | Conforms. |
| Texts 1 and 3, fence every older `held` or `committed` right over any affected scope | `release.fence` uses the right's complete scope set and recorded epochs, independent of which source is in the answer. | Conforms for scopes passed to the fence. Correction only passes the target's home scope. |
| Texts 1 and 3, prove holder and send clearance separately | `release.register_worker` and `release.worker_dropped` bind an index worker attempt and its clearance separately from any send right. Both are counted by `release._blocking`. Daemon readers have no corresponding registration. | Breaks holder clearance without a lease, including readers that may still hold a source after the right for their answer is fenced. |
| Texts 1 and 2, commit without waiting for clearance. Exact inputs, one checked private act, first safe discard and no later effect | `deletion._block` and `lifecycle.Barrier.apply_live` commit independently of the wait on registered workers and senders. `delivery.Delivery.read` protects reply commit with the release right. `crypto.KeyCache.get_with_time` can silently begin another unwrap from the same arguments after the first reply crosses invalidation. The final release fence alone does not enforce every intermediate effect. | Conforms on when the registered worker/send fence is waited for. Breaks fresh acquisition and discard for stale unwrap requests. Other holder paths lack proof of the exact one-act boundary. |
| Text 1 and Text 3 Amendment 4, identity, epoch, own exit, no right gained by clearing | `release.worker_dropped` checks process, epoch and registered lease count. `release.settle_exited` checks the process named by each row. Released fixed send bytes live on their own right. | Conforms for registered custody and send rights. Full affected custody of a daemon thread is untracked. |
| Texts 1–3, no reuse across wait, session loss, restart or restore | `restore` replays restrictions and checks older live rights before opening. `physical_restore._invalidate_serving` clears serving projections. `daemon.Connection._own_right` binds send rights to the original connection. Worker attempt rows can survive restart and block. `crypto.KeyCache` is in memory. | Conforms for the bound send entry points and recorded worker rights. No blanket proof for unregistered checks and late replies. |
| Texts 1–3, purpose and all dependent inputs | `authz.readable`, `rendering.inactive`, `release._commit`, and index publication checks gate served effects. `overview._project_events` rechecks current eligibility under the committer. Separate restore and purge paths keep their own gates. | Existing effect and purpose checks cover their own entry points. Old content/key snapshots do not uniformly recheck every dependent input. |
| Texts 2 and 3, invalidate data, scope index and hub, mixed segment keys and opened copies; fresh unwrap for survivors | `deletion._block` finds affected segments and drops target keys. `release.fence`, `committer.fence_segment_cache` and `segment_cache.SegmentCache.barrier` evict entries before the commit. `lifecycle.Barrier.apply_live` uses the default home-scope Tier A segment set. `crypto.KeyCache.get_with_time` may restart an old request after invalidation. | Eager eviction is permitted. Breaks on reuse of the old unwrap request and on correction's incomplete affected segment set. |
| Text 3, synchronous overview withdrawal and later authorized regeneration | `release.fence` calls `hub_storage.drop` in the barrier transaction. `overview.consumer` separately projects eligible replacement events. | Conforms for directly affected materialized lines. The deletion commit already excludes regeneration. |
| Text 3 and Amendment 14, original deadline, pending durable restriction and reply precedence | `release.wait_for_senders` tracks the commit clock for recorded rights; `logged` and `daemon` apply reply and accounting gates. | Existing sender/worker deadline machinery. It cannot count unregistered holders. Exact reply work overlaps P66. |
| Text 4, evidence at the actual boundaries | `test_release`, `test_lifecycle`, `test_deletion`, `test_index` and `test_overview` exercise selected fences, projections, and KMS outages. | Partial. The Text 4 control must distinguish discarded stale work from a later fresh authorized request and test both fences independently. |

## Changes and findings

SSDP 7.2.1, D4 implementation against F138. D-232 binds Amendment 21 draft 5 at `a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12`. The base reads Amendments 14 and 15 in their prescribed order and accounts for D-237's Amendment 26.

- The cached and uncached key paths now refuse an unwrap that crosses invalidation. The old cached path could restart the KMS request with stale wrapped-key arguments. Payload, coordination and stored hub line openings check the same subject after key acquisition, after opening and after local decoding or preparation. An overtaken checked opening can run privately, but its output cannot start the next local act. An overtaken calculation cannot return its output. These checks cover those call sites.
- Correction now uses deletion's affected-segment lookup live and in replay. A representation in another scope puts that scope in the fence, including older rights for surviving sources. The original removal target set still controls the canonical restriction. Existing admission at `sending`, eager eviction, and the transactional hub withdrawal supply the other exercised behaviors. Invalidation ends the old unwrap request. The remaining loop branch serves the clock-permitted cached fallback on KMS outage. Migration delta is zero.

## Open implementation and evidence

**SERIOUS CHALLENGE, D3 holder/effect boundary.** Text 3 says, “Register each holder before it can receive or open a covered key or protected content, and order that authorization against the barrier.” A daemon read can still pause with protected work in `Delivery.read` while its `held` right is fenced. The durable clearance snapshot can contain zero blockers even though that read still holds source material. The bound worker attempts and sender rows cannot prove that thread's clearance. A held reply can also reach another process between its last observed authorization and its next revocation poll. Text 1 says, “It grants no fresh acquisition or acceptance of a reply withdrawn for that act.” The existing worker transport and local notice have no atomic ordering with recipient installation at that cut. Route both to D3 for a custody and effect boundary that permits the barrier to commit while the holder is paused.

`test_X9_material_change_after_assembly_never_releases_stale_content` reproduces the reader trajectory on P67. It holds a real request after assembly, observes a successful deletion confirmation while that request is still held, then resumes it and checks that the affected content is absent from its reply. This establishes the release fence and exposes the missing holder clearance.

**SERIOUS CHALLENGE, D4 unresolved effect.** Text 2 says, “Resume those acts only after proving that the same cut rolled back and checking again.” `Committer._transaction` reconciles the segment cache floor from an epoch observed on a second connection. Epoch alone cannot prove the outcome of the original transaction after a lost commit reply. Old snapshots, pre-commit cache refill, result replay with a still-live key and downstream effects after an overtaken read remain outside the proof. Resolve the cut identity and audit the controlling boundaries before claiming W-90 R1–R4. Amendment 14/26 reply precedence remains with P66, clock/commit combinations with P55C, and search coverage with P68.

F-A12-01/02, F-B23-01/05 and F-B33-01 remain open. The complete W-90 process matrix, F-A12-04 and F-D3-14 remain due before qualification.

## Evidence map

| Amendment 21 rows | Exercises and limits |
| --- | --- |
| T02 R, W-90 R1–R2, Evidence §4 | `test_p67_an_opening_crossing_the_barrier_cannot_feed_a_second_act` cuts after a key wait, in the opening and in the local calculation, checks discard and the fresh control. `test_p67_late_key_reply_is_rejected_without_a_retry` commits a scope barrier during both forms of unwrap. These are local function cuts with a real committing database. Full per-custody, unresolved-cut, and time-combination witnesses remain open. |
| S-7, ENC-1(e/i), C-3.2-9, C-9.6-5b, C-15-4/11 | `test_p67_mixed_segment_refuses_old_opened_copy_and_decrypts_the_survivor`, `test_ENC1_selective_barrier_removes_resident_copy_and_derived_key`, `test_ENC_1_i_a_reply_held_across_the_barrier_is_neither_installed_nor_used` and the worker module's named-input, inventory and shutdown controls. The local guards and the real worker cuts exercise different custody kinds. |
| KMS-1, OV2, C-11.2-3, C-13.2-10 | `test_p67_new_deletion_withdraws_the_hub_line_during_kms_outage` checks materialized withdrawal. `test_KMS1_outage_does_not_prevent_the_barrier` checks the incomplete purge. `test_p67_withdrawn_hub_line_and_fresh_shared_key` checks the live hit, synchronous withdrawal, refusal during the outage, fresh authorized unwrap after recovery and later replacement. `test_OV2_T36_advances_current_event_and_coordination_lines` checks replacements with usable inputs. The full unaffected-scope expiry control remains open. |
| T02(a), C-13.2-14, W-90 R4–R5 | `test_barrier_fences_unsent_rights` and `test_p67_correction_fences_an_older_right_over_a_surviving_source` check held and committed rights and a new survivor right. `test_T02b_X15_sending_deadline_pending_retries_after_send` observes zero bytes at the deadline and lawful completion. `test_T02c_X15_owner_exit_aborts_after_partial_write`, `test_T02d_X15_control_loss_waits_through_resumed_output_until_exit`, `test_ENC_1_i_both_waits_share_the_deadline_and_the_revocation_does_not_wait_for_the_sender` and `test_W41_the_work_of_a_killed_worker_goes_on_after_the_next_start` exercise interruption and the two existing fence kinds. Worker restart is covered by `test_S7_ENC_1_i_an_unconfirmed_worker_blocks_until_its_exit_on_a_retry_and_after_a_restart`. No-lease registration and R4's full acknowledgement controls remain open. |
| §8 D1, §8.1, W-90 R3 | `test_W66_archive_cut_restores_later_barrier_and_holds_earlier_cancellation` exercises replay of a durable restriction. `test_unproven_restore_stays_closed_until_acknowledged`, `test_acknowledged_restore_opens_under_containment` and `test_r05_a_stable_session_key_reconnects_after_its_session_was_ended` check the warning, containment and a fresh session. Lifecycle history and overview tests exercise current and historical views. The complete R3 output-isolation, upgrade and clock matrix remains open. |

The material findings are the late unwrap, incomplete correction scope, and open boundary findings above. They come from source inspection and local fixtures. Independent Claude review is pending. The realized results are synthetic implementation and fault-injection outcomes. The null envelope is a disposable PostgreSQL instance, local test KMS, synthetic content and test clients/workers, with no production population, realization of a retrieval comparison, performance estimate or deployment qualification. There is one P67 implementation lineage from F138 and nine one-fault derivatives for discrimination. F138 was inspected as the baseline. Harness corrections and test reruns are part of the same implementation lineage.

Searched D1 1.22 F-46/F-53, D-209's F-46.3 reading, accepted D2 1.18 §§7.2, 9.4, 10.5 and 10.8, the D-206/D-208 package reviews and semantic history. F-D122-01 and F-D207-R3-01 are editorial. F-D205-R3-01 concerns the first window boundary. D-208 answered SC-D205-R3-01 for the comparative study, whose planning and qualification gates remain. No new D1 or D2 tension was found in the searched records. Hosted issues, private discussions and off-tree evidence were outside the read scope.

## Runs and artifact identities

Product delta against F138 is **+54 lines** in Python, with 103 additions and 49 deletions. The test runners used private PostgreSQL with Unix sockets, the specified local environment and model paths, and `nice -n 19`. At most two test runners were active. The fixture sentinels reported zero real-host probes.

| Whole module | Passed | Log |
| --- | ---: | --- |
| `tests.test_committer` | 35 | `p67-committer.txt` |
| `tests.test_coordination` | 23 | `p67-coordination.txt` |
| `tests.test_deletion` | 87 | `p67-deletion.txt` |
| `tests.test_increment16c7_db` | 16 | `p67-increment16c7_db.txt` |
| `tests.test_index` | 48 | `p67-index.txt` |
| `tests.test_lifecycle` | 25 | `p67-lifecycle.txt` |
| `tests.test_overview` | 95 | `p67-overview.txt` |
| `tests.test_release` | 22 | `p67-release.txt` |
| `tests.test_worker_leases_db` | 64 | `p67-worker.txt` |

The first lifecycle attempt exposed a fixture import cycle and the next lacked the peer's read grant. The first combined deletion and segment runs exposed fixture interference. The fixture was repaired and the new cases run in separate fixture classes. The final module runs above passed their assertions. The lifecycle, coordination and overview runs preceded normalization of the stale-key refusal to the existing `payload_unavailable{reason: key}` envelope. Final committer and focused controls exercised that envelope. The index run logged tokenizer and connection warnings and a background exception at `daemon.Daemon._publish_payloads`, which read `publication_ready` while `logged` was absent. That daemon code is byte-identical to F138. The pass covers the test assertions.

The selected held-reader probe passed (`p67-held-reader.txt`). The three selected restore controls passed (`p67-restore-controls.txt`). Six unmutated focused tests passed (`p67-mutant-control.txt`). The final anchor check found **0 invalid anchors across 3,957 definitions** (`p67-anchors.txt`).

| P67 mutant | Intended assertion reached |
| --- | --- |
| `p67_cache_accepts_late_reply` | Cached late unwrap had to raise. |
| `p67_uncached_late_reply_accepted` | Uncached late unwrap had to raise. |
| `p67_old_check_starts_after_wait` | Opening count had to be zero after the wait. |
| `p67_second_act_after_barrier` | The overtaken opening had to leave zero decoded copies. |
| `p67_private_output_survives` | The overtaken calculation had to raise before returning its output. |
| `p67_only_home_scope_fenced` | Both older rights in the peer scope had to be fenced. |
| `p67_old_hub_line_kept` | The old materialized line had to be absent at the cut. |
| `p67_shared_hub_key_stays_usable` | The pre-barrier hub cache entry had to be absent. |
| `p67_mixed_segment_retains_opened_copy` | The mixed segment had to be absent from the opened cache. |

Each mutant failed on its named assertion. Its text log uses the mutant name with the `.txt` suffix. The aggregate result is in `p67-mutants.txt`.

| Changed file | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `bfcf90452765ac2b155f86eb4ea080e4a13f8d6de42e4e83bf1db1450e9722ff` |
| `src/upms/committer.py` | `15eac92a71603b976b156fab8d2ce8ba26c1c1c615db6014c01fd39cf7bc2951` |
| `src/upms/coordination.py` | `a4f2900afc9bee0611d91ca7b6ebb7816af0ea6a6f3aa488ccc5bd4aae03976a` |
| `src/upms/crypto.py` | `ada94db9a1950ee02857d7e75c119ff1de1af8df6284381b7c4459e84b521616` |
| `src/upms/deletion.py` | `6f4d81273ff866afe6c92ab1b4c11861eed959f21ac87c8bc09d6c11566bf37c` |
| `src/upms/hub_storage.py` | `8a1e1ca556b101617ccd7c6771e9013ac9b7dd0f9404bf05d57def90ee2cb134` |
| `src/upms/lexical.py` | `b88bbcb2115cd583ef4e2fa627fd79b1949442c2cb6f75da65b8f0c672d873ed` |
| `src/upms/lifecycle.py` | `cfca1f08b80e46720ef69b33d6efdab5a4f85ccc409eb3f9c2993f529c8c0722` |
| `src/upms/reads.py` | `a4aea3ae2c2d3f6d9e3b72dba47635cfbb4f2896b83c97f8f974b4273b53bdd8` |
| `tests/README.md` | `933458f8c6e46e27b55cb6d8c05d3893b21ea5a1b26390e4ccb1ab5a9557a9cc` |
| `tests/review_mutants.py` | `6809d6f4eeb2282208edb1fd7a80526c2b24a5f5c04be42567c1ef0fb72a23a1` |
| `tests/test_committer.py` | `2549e1a46a75c160aac35ca71c785cd3a8cd0ff78737e2975bc511e094ffb233` |
| `tests/test_deletion.py` | `9afa1a894feed4a2d4bbb858f78ff185258603395d7cccdbf75112d1179a790b` |
| `tests/test_increment16c7_db.py` | `de9fb9bd863de37c02b6e54ec414c5322985c74b530e57b6449706153f06a1b7` |
| `tests/test_lifecycle.py` | `3da55c06c6a080875f211d9f94ac7d264bc4c27ffd770d1d7a633064688acedd` |
| `tests/test_overview.py` | `aab1454ee9f6b5b595efd39e2cde901a87db37ce25317daffda852a8346a8b53` |
