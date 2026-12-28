# UPMS Increment 16c Boost P47B

26 December 2026 · SSDP 7.2.1 · D4 implementation candidate for Claude review

The input is F78 with P47 merged. D-226 binds Amendment 14 draft 11 at `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`. The D4 0.85 and evidence 1.89 hashes matched the ratification. This piece supplies implementation and synthetic evidence for review. The change is 217 net product lines. Code acceptance and W-66/W-67 qualification are open.

## Changes and material findings

- **Cancellation.** F78 used the canonical commit clock and could start a controller entry before deciding its cancellation. The complete local append now carries the PostgreSQL admission timestamp under serialization, after any multipart preparation. Reconciliation verifies the attempted local position and rolls back a torn tail. The controller settles possible earlier cancellations before admission and rechecks the schedule. The proved timestamp survives a lost acknowledgement and late retry.
- **Capture and reply accounting.** The four named captures now use the existing size-only path on mirror and standby refusal. `capture_turn` needed its own adapter-side catch in addition to removing the shared bypass. Failure to account produces only `release_unavailable` and the protocol ID. A deadline refusal accounts for the bare error actually sent.
- **Reply proofs.** The matched authenticated entry controls the pending pair. Required durable decisions and the matching canonical row control delivery details. R includes its old entry’s durable disposition, and a resumed child reports its own phase. A standby position confirmed during this serving run suffices for a later log decision at or before that position. A local-only outcome does not supply that proof.
- **Fences.** The read-side reply observer uses the canonical commit position and the persisted sender and worker fence marks. It can select the original deadline while the log append is held. Authorization and containment checks precede phase disclosure. The worker retains ownership of the log operation after an early reply.

The only edits in files assigned to other pieces are the scheduled-attempt exit in `purge.py` and disposition durability and child reply handling in `restore.py`. The restored deletion child now reuses stored-result checks and keeps a proved missing result on its receipt path. No agents contributed. The tool runs reproduced the three F78 faults and distinguished the confirmed and unconfirmed standby cuts. No additional contradiction in accepted authority was established.

## Evidence and limits

| Log | Observed result |
| --- | --- |
| `p47b-baseline.log`, `p47b-f78-cuts.log`, `p47b-f78-reissued-deletion.log` | The three original probes reproduced their faults. All nine expanded F78 methods failed, with 10 failure assertions and two errors across subcases. F78 also attempted to seal a proved missing deletion result. |
| `p47b-final.log` | 78 passed, including multipart and uncertain cancellation, blocked reply proofs, a held append, accounting failure, and worker-fence clearance after restart. |
| `p47b-phase-final.log`, `p47b-controls.log`, `p47b-restore-final.log` | 6, 5 and 3 passed, respectively. These cover native standby cuts, log-copy and disable controls, sender/worker overlap and binding-specific restore replies. |
| `p47b-kms-controls.log`, `p47b-reissued-deletion.log`, `p47b-disposition.log` | 3, 1 and 1 passed. These check decided-result opening, the missing deletion receipt, and R’s pending pair after its commit but before its old entry’s disposition. |
| `p47b-mutants-new.log`, `p47b-mutants-final.log`, `p47b-mutant-fast-refusal.log`, `p47b-restore-mutants.log`, `p47b-reissued-deletion-mutant.log`, `p47b-disposition-mutant.log` | All 19 final P47B mutants and seven selected earlier mutants were killed by intended tests. The first fast-refusal mutant survived a race with the observer. Its revised form was caught. |
| `p47b-anchors.log` | 3,336 definitions, zero invalid anchors. |

Test runs used `nice -n 19` and disposable Unix-socket fixtures and recorded zero real-host probes. The standby fixture initially counted a matching log position from another synthetic tenant. The corrected oracle binds both tenant and log position.

I produced, ran and reviewed realized synthetic replies, log frames and decisions, canonical and standby rows, release rows, restart behavior and mutant outcomes. The null envelope covers production custody, live KMS and external copy services, representative concurrency/load, the full dependency matrix, killed-process variants of every cut, and all combinations of restored surviving and missing result copies. The two endpoint variants were F78 and its P47B successor. At least three intermediate implementation states were exercised during debugging without an independently frozen source snapshot for each run. The fault variants are single changes of the P47B lineage and re-anchored earlier checks. Selection used D-226’s deterministic oracles on reused synthetic fixtures. No held-out comparative study data was used.

The standalone provisional `pending` reply for a still-working resolver remains open. It needs a per-binding live-resolution observation shared by retries, with the existing fence and accounting checks applied before delivery. Independent held-append deadline evidence covers ordinary live changes. The restore reissue path still needs that observer on child execution, with its result and fence proof carried by the child binding. The cutoff-position link is available for barriers made by this code. An older outstanding correction may need its original sealed result to recover its cutoff. A restored or restarted resolver must reconfirm standby durability if neither its decision nor a durable prior proof survives. Older unresolved requested cancellations without an authenticated admission time refuse resolution and need an owner disposition. SC-P36R-01 and F-B29-01’s Amendment 17 code and F-B11-05’s copy eligibility remain outside P47B.

I searched D1 1.22 (`6ccc227b…`) and its F-46.3 reading, D2 1.18 (`d5a74d4f…`), their review and ratification records, earlier D-205/D-207 reviews and semantic history. The bindings examined were D1 P2, F-3b, F-46.3 and F-53, and D2 §§3.4–3.5, 7.4, 9.4, 10.5 and 10.8. Astra’s F-D122-01 (§0.1) and F-D207-R3-01 (§10.8) remain owner-carried editorial residues under the 9 November D1 ratification and D-208. Astra’s F-D205-R3-01 window-origin finding closed at the specification and evidence-design level, and D-208 answered SC-D205-R3-01 for comparative qualification. I found no new material D1/D2 tension in this access and recovery change. Hosted issues, private discussions and realized scientific coverage effects were outside reach.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/committer.py` | `7381f72511cf06fa45559eab556314a8d1e7b57ed435fbd44e4d87ad2db3e047` |
| `src/upms/daemon.py` | `226235ef658bfaf56840c91d228217baf2ec3095a1b6a25f94410b43efb5bcc8` |
| `src/upms/deletion.py` | `ac154adf9132bf45b0b9e14b01a74f5baa9745e86d6206d550b3de713321f276` |
| `src/upms/delivery.py` | `e3f40624166fa21f6cce788978cd14c3ccf539747b30dc80c2d014fcbeedc856` |
| `src/upms/logged.py` | `3a8d202cec069a64f4884fff87390ca27a8eab1fc202da2c956a3b8d2648402d` |
| `src/upms/purge.py` | `8b4bfdf8688053d4bf9df0dbe171b47218a4ef75f4f02317005a3d1081863ea2` |
| `src/upms/recovery_log.py` | `76e3d4f7fce2e6488af4ac6bfaf35e4f472b43c8ea8ab56fcc6375807486df51` |
| `src/upms/release.py` | `622187ea7b33c4ee1702fe66d073480e392a2ee374d33bd61d279ee7d9f4bf15` |
| `src/upms/replica.py` | `20c20b1333eb7406601abbbff36e23d75701b68913f0f1bf655ff680ed4daf1a` |
| `src/upms/restore.py` | `768056f56c86f3e4a0e88f1e2b2f488ba6ddc0081d5d4ec263c9cbbceb80651c` |
| `tests/review_mutants.py` | `aa9afddb052607bd4b2477bb81b712caddf96139679a11d1dbcb79b89bdce032` |
| `tests/test_deletion.py` | `ab1961bc72166c0ffd20b44cde83752f2365204c2226d3c90cea1d3eb5ab1294` |
| `tests/test_increment16c5_round1.py` | `1868d778888c895f7eb287f2e75ea7818f6cd09276df47f53e0e6db7b3376158` |
| `tests/test_lifecycle.py` | `72306adc35e7907a08200bde4c6317f63ec6378a1496a5070737612dde4eb1ea` |
| `tests/test_logged.py` | `00ded7320c90ab8394bcf27faa1e6d1f8ad0a6519b5e81c6cede08cf39eb823d` |
| `tests/test_p47.py` | `aa883d7ef2f46d7f95885bff917b7526dd6b06d7d97337578a4b5833db8a6a76` |
| `tests/test_replica.py` | `31b051928a99d2a2aee325f0b8c0aa6961d747fd70602c14530b428aa004d8f6` |
| `tests/test_restore.py` | `6f5541dab81a32cd9ce6b7c2d83204513436105450d770aac7b988ed1af29e03` |
| `tests/test_restore_assembly.py` | `6d1d2532b01bdaa813c5ebaa85ead46fced98ff9ee468f20502e77f2e15c1235` |
| `tests/test_session_capture.py` | `9e8f9390bd62ea5b585ffd472b6cb21d5439737d485d89a3163f0f4097d84044` |
| `tests/test_worker_leases_db.py` | `f2c927b8c75e238f6dca27b4b381ed9b12bd6dbebe5d591de3f43a9a35d2d846` |
