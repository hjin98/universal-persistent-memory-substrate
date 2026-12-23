# UPMS D4 0.85 Amendment 3 · Sol review

23 December 2026 · SSDP 7.2.1 · D4 · GPT-6.2 Sol · **NO-PASS on draft 1.** The mixed-part recovery is sound in principle. The text needs a precise read boundary and a recovery limit for an unreadable wrap. The implementation candidate follows the replacement wording in this report.

Reviewed Amendment 3 `221a74ab1c06411a1ea1c52a13d8bf2fca75754c47995e75ddfc1b382373b729`, against D-209's D4 0.85 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` and evidence 1.89 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`, with D-210 and D-211 applied. The exported core 6.34 manual hashes to `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`. The initiating R6 report hashes to `0b993560485ef661ddb067763fb20b3a9fceb7b16edf45d0f52fb94b63226919`. Core §§12.3–12.4 permit purging or regenerating derived representations, require the barrier to stay up, and distinguish live purge from custody of copies.

## Findings

| Finding | Disposition |
| --- | --- |
| **F-A3-01 · SERIOUS CHALLENGE · recovery from a damaged A wrap** | A live key row can contain a damaged wrap. The unwrap fails at the key boundary before the worker reads the body. The same unwrap failure can indicate a damaged wrap or a key-service refusal. The deletion can stay at `purge_failed` indefinitely. A complete rebuild can replace a part of the served version in the owner's eligible home scope. The current correction queue blocked even that rebuild. The candidate permits a requested rebuild of the served version through that correction hold. A contained scope, a retained other-version part, an unreadable canonical input or a rebuild that cannot replace the affected part can still require owner repair. Route that recovery gap to D4 and the owner. |
| **F-A3-02 · classify the bytes the rewrite needs** | E1 and E2 rebuild their dictionaries and statistics from readable postings. Missing or damaged old summaries and statistics call for regeneration in those tiers. A needs all three fields and checks its metadata against the catalog and body. Only A uses the absent live-wrap rule. E1 and E2 retry when their shared scope-index key row or key service is unavailable. With a retrieved key, classify authentication, format or decode failures at the reader, after checking the lease. A statement timeout, failed unwrap, failed replacement-key operation, PostgreSQL error or write failure keeps the old body and work entry. |
| **F-A3-03 · dependent parts and restart** | A tail can claim whole-span coverage from a missing prefix. Discard the forward closure of that coverage within the same scope, embedding version and publication set. Older catalogs can require conservatively discarding a healthy tail. Retire the bodies and keys, rewind the published scan and consume the rewrite entry atomically. The worker locks serialize this with publication. Building parts are disposable and the rebuild rechecks its staged coverage. Removing an exact-tier rotation target clears that tier's rotation completion flag. A crash before commit restores the old state and work entry. A live archive pin defers the step. |
| **F-A3-04 · erasure and survivor claims** | Retirement leaves payload-free catalog and custody evidence. The remaining purge still removes live payload and derived content, and checks mirror and standby when enabled. Listed archives, physical backup and WAL custody, authored descendants and prior outside deliveries follow §§12.6, 14 and 15. A survivor can stay unindexed during a processor exclusion, containment, inaccessible source or failed job. It remains visible under the delta or unevaluated rules. Purge in a contained scope can filter or discard stored representations without embedding. |
| **F-A3-05 · corrections and other stalled reads** | A correction uses the same A reader and discard path. Correction keeps historical source fidelity and removes its stale A representations. The candidate records a retry for operational correction-rewrite failures and lets retirement and outbox work continue that tick. Search still reports unreadable parts. An A merge that cannot read a carried body defers its inputs. A staged part can pass the rebuild's presence checks with damaged bytes. Search then reports it as unevaluated and a fresh owner rebuild can replace it. Damage in canonical data, a scope-wide key failure and fairness across permanently stalled queue entries require separate recovery or scheduling work. |

## Replacement words

**§9.3.** Replace the first sentence of the last bullet with this sentence.

> Summaries are never edited. Merge and ordinary deletion rewrites publish new summaries for the surviving input. Deletion may instead discard a lost part under §12.7. Eligible spans left uncovered are delta spans under this section.

**§12.7.** Add the following after the scheduler paragraph.

> A rewrite discards a published part when its body is absent, when A lacks a recorded live segment-key wrap, or when the stored bytes required for the rewrite fail authentication, decoding, or required format or integrity checks under the obtained key while its lease is live. E1 and E2 require readable postings and regenerate dictionaries and statistics. A requires its vector body, summary and statistics. If a key cannot be obtained or kept, including failure to unwrap a stored wrap, or if a deadline, database or write error interrupts the step before commit, keep the part and rewrite work in place. After an uncertain commit, resume from the durable catalog and rewrite queue. For a deletion, report the failed surface and retry. Record the failure when the database is available.
>
> In the rewrite transaction, retire the lost part and remove its body and, in A, retire its segment key. Do the same for published A parts whose coverage depends on the lost part. Set back the affected published scan far enough to offer all uncovered eligible survivors to later indexing. Consume the rewrite entry in the same transaction. Discard affected building parts and their dependent pieces under the same worker locks and recheck staged coverage before publication. After commit, log the scope, tier and part identities with no content. The durable retirement and queue advance show the rewrite's disposition if a crash interrupts logging. The normal barrier, pin, replay, live purge and copy-closure rules continue to apply.
>
> Use the same A rule for a correction. A failed correction rewrite remains due. The controller reports the failure and continues its other duties when their dependencies are available. A requested rebuild of the served A version may replace parts while correction cleanup is pending, using eligible surviving inputs under the ordinary locks, barriers and publication checks. An incomplete rebuild may leave the affected part in place. Scope eligibility and containment still govern rebuilding. If the affected part cannot be replaced by that rebuild, the owner must recover access to the key or arrange an authorized repair before the rewrite can finish.

**Evidence 1.89.** In C-9.3-7 and C-12.7-1 add “or discards a lost part under §12.7” to the deletion-rewrite obligation and add X32 to their evidence. Use this obligation for C-12.7-11.

> A confirmed deletion discards lost derived parts and their dependent A coverage atomically, reoffers eligible uncovered spans, and retains parts and rewrite work across key access failures. X32 covers the injected local cases. T155, V-6, PURGE-M and X27 still supply their separate live-surface, mirror, replay and publication checks.

## Candidate and evidence

- `purge.py` classifies required postings where they are read and uses the existing discard path for damage. `similarity.py` keeps the A reader's public failure reason and supplies a typed body failure to purge. The A rewrite savepoint rolls back a replacement wrap allocated before a damaged body was read. The old A key is opened without caching. `index_jobs.py` permits the explicit served-version rebuild during queued correction cleanup and keeps active deletion priority. The README describes this candidate.
- X32 uses real PostgreSQL publication, confirmation, purge and indexing. It gives the later healthy part a scan point past the survivors, then checks the delta or unevaluated result and subsequent append. It checks old bodies, dependent A tails, segment key retirement, the target payload and canonical fields, and retries through a refused key in `a3-test_index_rebuild_db.log`. It also exercises a damaged correction with a deletion due, a damaged A wrap with deletion or correction, and a pin followed by rollback and retry.
- **F-A3-06 · X21.** The old bound used the largest *served* hub row as a bound on the first waiting row. The tokenizer can make the waiting row larger even when the rows have identical fields. Random fixture words also changed the checkpoint and hit costs. The reported 632-versus-642 failure did not record the waiting row, so its exact cause cannot be recovered from that run. The repaired case uses fixed words, keeps the oversized checkpoint, the one hit, the size cap and at least one reused hub row, then follows the continuation and checks that the actual next row exceeds the room left. A fixed native-tokenizer witness left 48 tokens free with a 48-token served change and a 99-token next change. The old strict inequality rejects that valid page. See `a3-x21-witness.log` and `a3-test_increment16c8c_db.log`.

### Final regression

Python 3.12.16 and PostgreSQL 16.15, Unix sockets, `nice -n 19`, at most three simultaneous test invocations. Across 47 modules, unittest reported 1,600 tests with two skips, zero failures and zero errors. The log for each module below is named `a3-<module>.log`. The table gives each module's unittest counts.

| Module | Ran | Skips | Outcome |
| --- | ---: | ---: | --- |
| `test_archive_ops` | 32 | 0 | OK |
| `test_backup` | 114 | 0 | OK |
| `test_capture` | 24 | 0 | OK |
| `test_daemon` | 34 | 0 | OK |
| `test_deletion` | 38 | 0 | OK |
| `test_gateb_integration` | 52 | 0 | OK |
| `test_gateb_routing` | 69 | 0 | OK |
| `test_increment10b` | 20 | 0 | OK |
| `test_increment10b_db` | 53 | 0 | OK |
| `test_increment11a` | 12 | 0 | OK |
| `test_increment11a_db` | 90 | 0 | OK |
| `test_increment11b_db` | 57 | 0 | OK |
| `test_increment11c_db` | 40 | 0 | OK |
| `test_increment11e_db` | 17 | 0 | OK |
| `test_increment11e_repair2_db` | 11 | 0 | OK |
| `test_increment11e_repair_db` | 19 | 0 | OK |
| `test_increment16b` | 38 | 1 | OK |
| `test_increment16b_db` | 24 | 0 | OK |
| `test_increment16c5_db` | 21 | 0 | OK |
| `test_increment16c5_round1` | 12 | 0 | OK |
| `test_increment16c5_round2` | 8 | 0 | OK |
| `test_increment16c6a_db` | 69 | 0 | OK |
| `test_increment16c6b_db` | 18 | 0 | OK |
| `test_increment16c6c_db` | 83 | 0 | OK |
| `test_increment16c7_db` | 13 | 0 | OK |
| `test_increment16c8a_db` | 32 | 0 | OK |
| `test_increment16c8b_db` | 88 | 0 | OK |
| `test_increment16c8c` | 5 | 0 | OK |
| `test_increment16c8c_db` | 24 | 0 | OK |
| `test_increment16c8d_db` | 10 | 0 | OK |
| `test_increment16c8e_db` | 13 | 0 | OK |
| `test_increment16c8f_db` | 17 | 1 | OK |
| `test_increment16c_db` | 24 | 0 | OK |
| `test_index` | 42 | 0 | OK |
| `test_index_e2` | 23 | 0 | OK |
| `test_index_rebuild_db` | 61 | 0 | OK |
| `test_lang` | 11 | 0 | OK |
| `test_lifecycle` | 24 | 0 | OK |
| `test_mutant_launcher` | 5 | 0 | OK |
| `test_outbox` | 3 | 0 | OK |
| `test_replica` | 62 | 0 | OK |
| `test_restore` | 41 | 0 | OK |
| `test_restore_assembly` | 44 | 0 | OK |
| `test_search_waiting_db` | 65 | 0 | OK |
| `test_serving_exclusion_db` | 16 | 0 | OK |
| `test_upgrade_matrix_db` | 5 | 0 | OK |
| `test_upgrade_source` | 17 | 0 | OK |

Skipped cases

- `test_increment16b` ·   test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status (tests.test_increment16b.EgressDevelopment.test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status) (abi='compat') · 'compat syscall cannot reach the guard on this host'
- `test_increment16c8f_db` · test_X31_d_second_kernel_uid_is_refused_before_authentication (tests.test_increment16c8f_db.PeerUidProcesses.test_X31_d_second_kernel_uid_is_refused_before_authentication) · 'X31(d) second kernel UID cannot run in this host namespace'

### Matched mutants

Both final campaigns used snapshot SHA-256 `ae38919058b601bd5fda069a5a222f2f4dcb9e918731d9372ac08d403287e634`. Each mutant ran only its registered test identities, with the same tests run on unmodified code. All 13 labels were caught by assertions in test bodies. They represent 12 distinct edits, since the two overflow cases used the same edit. Controls ran 11 X32 and seven X21 test executions, all passed with zero skips. See `a3-x32-campaign.log` and `a3-x21-campaign.log`. Raw logs use `a3-x32-` or `a3-x21-`, followed by the label and `.log`. The corresponding controls use `control_N.log`.

| X32 mutant | Control and observed catch |
| --- | --- |
| `a3_retry_damaged_body` | 0, three passes. Purge failed to drain in E1, E2 and A. |
| `a3_discard_without_rewind` | 1, three passes. No append was offered in any tier. |
| `a3_keep_dependent_tail` | 2, one pass. The A tail body remained. |
| `a3_discard_on_key_refusal` | 3, three passes. Refused keys caused body removal in all tiers. |
| `a3_skip_correction_rewrite` | 4, one pass. The correction queue failed to drain. |

| X21 mutant | Control and observed catch |
| --- | --- |
| `c16c8c_r2_hub_reuse_before_packing` | 0, one pass. The repaired test found no extra hub line at either layer. |
| `c16c8c_context_hub_no_reuse` | 1, two passes. The repaired test found no extra hub line at either layer. The empty-hit case also failed. |
| `c16c8c_reused_hub_line_costs_a_hit` | 2, two passes. In the measured overflow case, reuse cut or lost hits. |
| `c16cm2_x21_native_hub_yield` | 3, one pass. The native-token overflow lost a hit. |
| `a2_checkpoint_omitted`, `a2_checkpoint_cut`, `a2_checkpoint_after_hits`, `a2_hub_reuses_while_hits_wait` | 4, one pass. The two layers caught each mutant at the checkpoint's presence, content, order or page sharing check. |

The regression rerun added snapshot `b0d27b19a8e5473d7b0c5a1e26fc6c3038bfcf76a5805f0458f7d692e05538bb` for the rebound anchors. The X21 and X32 product files, test bodies and 13 selected edits match those used above. Six existing labels were checked on the later snapshot. Their seven matched control executions passed with zero skips. The two publication faults allowed stale work, the skipped rewrite left the deleted record in a live index, the two containment faults admitted work, and the reserve fault left a staged body. All six were caught at test-body assertions. See `a3-rebound-campaign.log` and its six mutant logs and six control logs.

## Limits and choices

I produced and reviewed developer evidence for a candidate D4 gate. I examined synthetic PostgreSQL 16.15 publication, reads and purge, real fixture encryption with controlled local key failures, rollback of a rewrite transaction, and the pinned tokenizer's page sizes. I read the R6 result and the scoped authority cited above. No agents were launched. The findings and test anomalies recorded here are the material results. The pin was injected at the archive predicate in X32. Existing archive and replica regressions exercise their ordinary protocols. The work leaves production KMS and off-machine custody, physical erasure, crash combinations with a live archive or rotation, an alternate-version wrap failure, P-9 maximum-size timing and sustained pilot qualification outside the evidence. The X32 additions use the exported A version 2 fixture for purge. Amendment 1's chunker conformance is outside this evidence. Existing version 1 cases cover the inherited missing-part behavior.

I chose to regenerate exact-tier summaries from postings, preserve key-access failures for repair, open the old A key uncached, log discards after commit, and limit the correction exception to an explicit rebuild of the served version. The tested progress claim is delivery of survivor work under the existing eligibility policy. Persistent source failures and processor restrictions keep their existing dispositions. The owner-tool pin list covers none of the edited files.

I exercised three product states. The first candidate used fresh cached A key reads and the final candidate used uncached A key reads. The export supplied the baseline. X21 used two oracles, the exported assertion and the waiting-row assertion. The three X32 fixtures were the first trial, the corrected fixture and the final fixture with an additional assertion on survivor publication. The first X32 trial had nine failures from expecting only `purged_live` and three fixture errors from reading the planned continuation or expecting the wrong failpoint exception. The final registry also names the repaired X21 case as an oracle for the hub-no-reuse mutant. The final mutant overlays branch independently from the final source and tests. The native X21 counterexample swept 72 adjacent bounds and selected the first that demonstrated the old oracle rejecting a page whose next row could not fit. All selection used synthetic development fixtures. No held-out data or retrieval-quality result entered the choice.

The existing bind-race fixture added a second variant when its helper was updated to forward the rebuild-guard keyword. The first run showed two `TypeError` errors before their oracles. The final full module and its matched containment and reserve mutants reached those oracles. Six existing mutant definitions also needed new anchors. The original containment variant and the bind-only race variant now share the latter's exercised source edit.

Two preliminary runs exposed an error in my choice of a short descriptor path as the temp root for path-sensitive tests. Gate B routing returned 84 failure reports and 18 errors across 69 tests. The mutant launcher failed its physical-path equality check once across five tests. Their physical-path reruns passed all 69 and five tests respectively, using the same workspace scratch and the same source and test code. See the two `-trial.log` files and the final module logs. The other preliminary module logs record the unchanged-base X21 and the first full context candidate run.

## Changed file SHA-256

| File | Export | Candidate |
| --- | --- | --- |
| `src/upms/README.md` | `0a577903eda9fb99e9b2a5ec3c14ea2f974f2453ae5b938c0f671700910c8bed` | `608b8563d9a47eecc4d7974d6db9389cba871d61dfa550b305ae650849663d14` |
| `src/upms/purge.py` | `862f1b0df80db100f51c915572e9f34acedac6e863eade08f42bb7a74eaead8d` | `cf20c65e37fb3cb31b4e1a9b7599c31ccf8b1273f243122f57d76abf5cf174f5` |
| `src/upms/similarity.py` | `50448547f9f48dddc07cf5e8608b3dd031b1e09bec09aef65a8cc370ea3a142a` | `3b79f3b3b32fdc6189eb20bdb1f3f993ea060f7636e80cc03bb02ca191df088e` |
| `src/upms/index_jobs.py` | `c0fda05c5210234340e834af309011a04b2eacab225a6c8ee6548dcd1cce11cd` | `47ae1f9c14523c87f70c19bdccacca29267d81781f649cacb117fdb83654b107` |
| `tests/test_index_rebuild_db.py` | `54ac64e73d13b9ecb245c82def48ff6c2881d567aa04d01838b8d69946afe8cc` | `6764832c26c3fb6ae84f5abe0996a24bd7ed0b4c0b62b5bc1f2cf7e992eb9f21` |
| `tests/test_increment16c8c_db.py` | `171bc9618c899915e34bceaf88a7193efc970720971c8ea094f877d95ab5c239` | `2b37188d2fc2eab193aa4617123fe8271fb2c24a23d550e4da74114b3ef60a30` |
| `tests/review_mutants.py` | `8597e4cf4c33f8887d483c62c653ccc937f524277d3407f9615634fc5100281f` | `61c4bf55293553eae0a7a511c0d358218fe7bbe7849c9deedc25cb0049d00a45` |
| `tests/test_increment16c_db.py` | `5750cc9a3c214f4c1c27fa74da77deb3215737b97230cc509dfa69d33acd643a` | `28877ffaab0092ddaa55ef8f16e63d9abf58807497932d229a738b3aa1142bec` |
