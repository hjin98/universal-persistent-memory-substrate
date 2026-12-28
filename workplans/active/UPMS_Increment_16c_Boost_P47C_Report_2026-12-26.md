# UPMS Increment 16c Boost P47C

26 December 2026 · SSDP 7.2.1 · D4 implementation candidate for review

This piece starts from F78 + P47B and addresses Claude’s NO-PASS of P47 with 99 net product lines. D-226 binds Amendment 14 draft 11 at `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`. The review SHA-256 is `90083e01e0f5138b421e9ab20c71d7ec2c29320beaa860113dc99a32ea84fad8`. Code acceptance and full W-66/W-67 qualification remain open.

## Judgments and repairs

| Finding | Judgment against the ratified text and disposition |
| --- | --- |
| F-RP47-01 | Agree. Under §14.2 the later barrier need wait only for an earlier change that could affect its authorization, targets, effects, schedule, cancellation or required durability. The code now passes an unrelated receipt-only confirmation, a no-outside-copies attestation for another deletion, backup settings with the same replica mode, and a tag proved independent of the actual deletion plan. For tags, the proof uses current targets, affected units, visible effects, rendering dependencies and a remaining readable record when the deletion class could change. Merely naming another scope or record does not prove independence for a permission change, correction, redaction or shared-copy attestation. Unproved cases still wait. |
| F-RP47-02 | Agree. After the required log prefix is flushed, the reconnect loop uses the caller’s prerequisite walk to advance later live barriers and still reports remaining blocked work. Startup keeps its ordered replay. A resumed deletion child uses its own entry for the same prerequisite walk. |
| F-RP47-03 | Agree about checking before admission. The bounded existing-key check now also runs before a failed attempt or initial archive claim can log, with the commit-time check retained for a key change after admission. An intermediate full-module run exposed a second effect: the next healthy run could turn leftover staging from a refused key check into a failed-attempt row. The writer now checks before creating staging. A typed missing scope key can block its own archive entry without blocking an independent live deletion. A key lost after admission can still delay startup until repaired. §14.5 supplies no separate warning record for an attempt whose required body cannot be sealed. |
| F-RP47-04 | The transitive rule now has a test where the key service returns before a later grant can be tried. Removed the redundant pending-copy test inside the key exception branch. The live call, reconnect, cancellation and child paths establish prefix durability before invoking the exception. The existing required-prefix mutant checks that boundary. |
| F-RP47-05 | P47B already classifies a transaction-level replica failure after the fence as a decided delivery refusal. It carries request ID, outcome and `result_available:false`. I disagree that this refusal must add deletion identity or status. Amendment 14 specifies those original fields for the still-unsealed KMS refusal. The transaction-level failure now has a regression witness. |
| F-RP47-06 | Agree. A committed barrier with neither body, marker nor proved restore receipt fails closed on retry. The ordinary known-missing-since-restore receipt is unaffected. |
| F-RP47-07 | Agree for a raw result open. A marker proves deferred sealing, so the raw opener reports `result_unsealed`. An authorized retry still verifies the binding and attempts sealing. The two archive restore cuts check that the same original receipt is sealed after restore. |

Both reported whole-module failures were test defects. The replay fixture now settles the original cancellation after verifying that the restored copy still holds it. The legacy backup test seeds a synthetic sealed receipt under the replaced key. Its previous setup asked the current writer to generate a clear failure receipt that the ratified rule forbids.

The only changes in files shared with other pieces are backup admission and archive-key preflight in `backup.py`, and the single call that selects live prerequisite order for the admitted deletion child in `restore.py`. P47B’s standalone provisional `pending` reply and general held-append deadline observation for a reissued child remain open.

## Evidence and limits

All positive runs used disposable Unix-socket PostgreSQL fixtures with `nice -n 19`, at most two test launchers at once, and zero real-host probes. The log custody scan found zero fixture payload leaks in the completed control runs.

| Log | Observed result |
| --- | --- |
| `p47c-backup-final.log` | Full `tests.test_backup`, 138 passed. The repaired legacy fixture and both sides of the archive key admission boundary passed. |
| `p47c-deletion-final.log` | Full `tests.test_deletion`, 71 passed. The restored-marker cuts and both cancellation-order fixtures passed in one process. |
| `p47c-focused-final.log` | 35 passed across `tests.test_p47` and the admitted reissued-child case, including its missing-key archive control. |
| `p47c-p47b-baseline.log` | All nine selected regressions reproduced against P47B source with the new tests. Seven assertions failed and two expected decisions were missing or refused. |
| `p47c-backup-full.log` | The intermediate full run found one error from a duplicate failed-attempt row. The later full run confirmed the staging fix. |
| `p47c-mutants.log`, `p47c-mutants-extra.log` | 21 killed by their intended tests. This includes 18 P47C faults, two in fixtures, and three reused faults for post-admission archive sealing and required log-copy ordering. |
| `p47c-anchors.log` | `python tests/review_mutants.py --check-anchors` reported 3,354 definitions and 0 invalid anchors. |

I produced, ran and reviewed synthetic replies, authenticated log decisions, canonical rows, archived and restored receipts, synthetic key failures and mutant outcomes. Materiality here is a change to restriction, ordering, retained evidence or the truth of the reply. The null envelope covers production key custody and external targets, a physical standby for the new ordering case, concurrent load and full crash and dependency combinations. No agents contributed. The reused fixtures and single-fault variants probe D-226’s behavior without held-out scientific data.

I evaluated the P47B baseline and its P47C successor, one separately identified intermediate P47C state before the staging fix, and 21 single-fault variants of the successor. Other development states lack frozen snapshots. I also reviewed the supplied F78 baseline logs for the two fixture failures.

I searched the local D1 1.22 and D2 1.18 authority and ratification records, semantic history and the targeted D-205/D-207 reviews. The checks concern D1 P2, F-3b, F-46.3 and F-53, and D2 §§3.4–3.5, 9.4, 10.5 and 10.8. Astra’s editorial F-D122-01 and F-D207-R3-01 remain owner-carried. D-208 answered SC-D205-R3-01 for comparative qualification. F-D205-R3-01’s window origin was closed at the specification and evidence-design level. I found no new material D1/D2 tension relevant to these access and recovery changes. Hosted issues, private owner records and realized retrieval and coverage effects were outside reach.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `90201b5afba4713c51087311a39e96d4bd0337edfba5669c0a1b6be6ea2d1be0` |
| `src/upms/committer.py` | `f0192a047ad81a4e927105241307c389fb313f2f0448fd3a7fbc7af3ec9d5461` |
| `src/upms/deletion.py` | `4e270eed7dc55c0de28a16b54854f56b71154e7b32c64162e67825c4fd052f43` |
| `src/upms/logged.py` | `3f6857deed03fc995eac8c2d98c42e557daa0005a2d3d20baabb03c2683677b6` |
| `src/upms/restore.py` | `4658614231746d710aedd9984530f965c754500c6d2abfd0274e9b8ebc82a500` |
| `tests/review_mutants.py` | `d1f2c9e8d3905fc2aba7b78174922a04d5ed2e7842f7f5897f28f1abc9bfd598` |
| `tests/test_backup.py` | `1479f807dcb6dbdd727bd0ecae6da1adb0320928362cb750070201f9f11f1c9e` |
| `tests/test_deletion.py` | `916ef4f9980bdf3cd334edf64f2bbee802755be91ba87a16cf740521a40180ec` |
| `tests/test_increment16c5_round1.py` | `fdec6dc9ccbc1f1b2b11875ba9d3baed462f99aa1140b30ca85adeb2f9e46226` |
| `tests/test_p47.py` | `5c1dc91b90397c1d96fce7003fb9db95a8300a7c5298b3467fa6c767aa6b3d17` |
