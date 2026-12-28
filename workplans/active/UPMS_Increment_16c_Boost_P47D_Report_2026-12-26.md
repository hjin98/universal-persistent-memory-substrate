# UPMS Increment 16c Boost P47D

26 December 2026 · SSDP 7.2.1 · D4 implementation candidate on F86

D-226 binds Amendment 14 draft 11 at `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`. Claude’s review SHA-256 is `3052cfe943b8944b00487d003b8cf47a06eebe8d6283c03bc426f2241493be81`. The repair adds 40 net product lines. Code acceptance remains open.

## Judgments and repairs

| Finding | Disposition against the ratified text |
| --- | --- |
| F-RP47B-01 and -05 | Agree. With D, X and Y readable, the two earlier tags could each use the other tag’s target to prove a survivor. They could jointly turn deletion of D into a whole-scope operation under §12.6. The shared prerequisite walk now evaluates the blocked entries together and excludes every pending tag target that would become hidden. A plan that loses its last other readable record, depends on a tagged record through a rendering, or cannot be proved waits. The call and reconnect cuts check that no tombstone is made and that resolving the tags makes the old confirmation stale. Mutants isolate the set, survivor and rendering checks. |
| F-RP47B-02 | Agree. `capture_turn` sends the §8.2 replica refusal as a top-level protocol error through the existing size-only accounting path. If accounting fails, the reply still contains only `release_unavailable` and its protocol ID. |
| F-RP47B-03 | Agree for the reproduced cases. An identical permission revision preserves the plan’s rights. A retraction outside the targets, visible effects and rendering dependencies can pass. Retraction keeps the revision readable under deletion’s inspection route. Changed permissions, scope configuration, replacement corrections, language-tag corrections, redactions, shared-copy attestations, primary barriers without an independence proof and other unproved changes still wait. |
| F-RP47B-04 | Agree. The local I/O conversion now surrounds log access where the failure can actually be a log failure, including the decision and disposition appends. A correction’s raw payload I/O error keeps its identity. Two P47 tests and the GP43 control now fault the append itself. The original replica-startup test is unchanged. |
| F-RP47B-06 | Agree. An unrecordable scheduled backup refused with `payload_unavailable` takes the ordinary retry delay. The clock test exercises both a missing key and a KMS outage. |
| BK-3 (iii) | The F86 fixture still expected `copy`. Both cuts lose a decision acknowledgement. The continuity attestation and the later restore record each answer with their own pending pair and no `copy`, while the corresponding restore gate stays closed. |

I kept the proof read-only. Answer b’s final-digest comparison can miss an intermediate change, such as a permission revision followed by another restoring the old rights. Some live handlers also need payload keys or perform work outside PostgreSQL’s rollback, including correction staging and cache invalidation. The restricted proof checks the combined monotone tag exclusions, keeps the current authorization and preview checks, and waits when it lacks evidence. It runs only after the required log prefix has been copied. Startup keeps strict replay order.

Shared source edits are the prerequisite and I/O boundaries in `logged.py`, the turn reply in `daemon.py`, and the retry condition in `archive_ops.py`. The two actual log calls at restore disposition and the child’s prefix flush use the same narrow error boundary in `restore.py`.

## Evidence and limits

Tests used `nice -n 19`, disposable Unix sockets, and at most two concurrent test launchers. Completed controls recorded zero real-host probes and zero fixture payload lines in the log custody scan.

| Log | Observed result |
| --- | --- |
| `p47d-f86-focused.log`, `p47d-f86-reconnect.log` | F86 reproduced the joint-tag commit, both unrelated-operation holds, the turn reply shape, non-log I/O misclassification and backup retry faults. The first reconnect double exposed an unused mock method. The corrected double reproduced the early commit and recorded its authenticated decision. |
| `p47d-f86-replica.log` | The startup case failed on the mislabeled I/O error. The restore case reached the second lost acknowledgement and failed on the stale `copy` assertion. |
| `p47d-main.log`, `p47d-replica.log` | 77 passed across `test_p47`, `test_logged` and `ArchiveOpsLogic`. Four native restore and replica controls passed, including both BK-3 (iii) acknowledgements. |
| `p47d-crosschecks.log` | 13 passed, including the strengthened barrier-position check, `ReplayDeletion`, the archive clock, and the damaged-key backup control. |
| `p47d-proof-mutants.log`, `p47d-reply-mutants.log` | The intended tests killed 15 distinct single-fault variants, ten new and five reused. |
| `p47d-collective-final.log` | The strengthened oracle again killed the collective-survivor mutant on both the live and reconnect paths. |
| `p47d-anchors.log` | `python tests/review_mutants.py --check-anchors` reported 3,461 definitions and 0 invalid anchors. |

The review limits remain open. F-RP47B-07 is the old open cancellation with no authenticated admission time, which can hold startup. F-RP47B-08 is key loss after admission, including for ordinary changes, which can also hold startup. F-RP47B-09 is accumulation of retry workers during a held append. F-RP47B-10 is live standby and mirror evidence for the other three captures. Standalone provisional pending replies, the held-append deadline for a reissued child, and full W-66/W-67 qualification also remain open.

I produced, ran and reviewed realized synthetic replies, canonical rows, tombstones, authenticated log decisions, restore gate transitions, archive retry clocks and mutant outcomes. Material findings from those tools are in the judgments and run record. No agents contributed. The null envelope covers live key custody and external copy providers, process kills and retry-worker load, and the full combinations of outages, restores and captures. The ordering reconnect uses a synthetic log-copy interruption. The restore and startup controls use native Unix-socket fixtures. No held-out scientific data were used.

I evaluated two product endpoints, F86 and its direct P47D successor, plus 15 single-fault variants of P47D from the current and re-anchored earlier definitions. Selection used the D-226 behavioral assertions on reused synthetic fixtures. The strengthened reconnect oracle reruns an existing variant.

One recursive test-symbol search omitted the required exclusions for the three closed reference files. It returned no matches from those files, and their contents did not inform the repair or evidence.

I searched the local D1 1.22 and D2 1.18 authority, their accepted bindings, predecessor and review records, and semantic history. The affected bindings are D1 F-46 and F-53 and D2 §§9.4 and 10.5. Astra’s F-D122-01 (§0.1) and F-D207-R3-01 (§10.8) remain editorial residues carried by their owner records. The D-205 F-D205-R3-01 window-origin repair is documentary, and D-208 answered SC-D205-R3-01 for comparative qualification. I found no new D1/D2 tension affecting this access and recovery repair. Hosted issues, private owner records and realized scientific retrieval effects were outside reach.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/archive_ops.py` | `30c95d4f2fdb854685dbab8905673afe339544f84389a307ade71a96645b5b5a` |
| `src/upms/daemon.py` | `0e01a32efd927af1390cae3f3c8afd868a2621e0ec2461b6d0b853d768ff239e` |
| `src/upms/deletion.py` | `6faa97e545965eb2c8d0597500ec109b34e543881cf72f7b3a0a2c7ddf75f7b0` |
| `src/upms/logged.py` | `4c975ae8eaacabe023aaecb57a88b1ef85a5d0431aa46c184e810d6168dedf0c` |
| `src/upms/restore.py` | `92e7ba926d6568453f9f5378a72ab28d8329ad38e12742d17f1f871a120176df` |
| `tests/review_mutants.py` | `4ac5621c2e5b5be195272bb49e9bfafe5ba0f5cbe4bfa5fea7728e582ed31f2d` |
| `tests/test_archive_ops.py` | `d6d4f841ba4c0d00366fed96f9b79c20509cdbdea5a7907f3699e33d5e98a505` |
| `tests/test_logged.py` | `c0742fba75282749db812a94d21e145537d29e77a556cce260b69c28c0a5983e` |
| `tests/test_p47.py` | `2de4eec477071d50e5667a626cd58bc5b196bf0f1f57ab928b2e72703013759e` |
| `tests/test_restore_assembly.py` | `f6f2e4847c1d71a5f3d276657eafeaadca225330e205b9e47e349e18458040ee` |
