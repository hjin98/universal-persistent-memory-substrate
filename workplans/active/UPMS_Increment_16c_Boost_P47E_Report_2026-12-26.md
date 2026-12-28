# UPMS Increment 16c Boost P47E

26 December 2026 · SSDP 7.2.1 · D4 implementation candidate on F91

D-226 binds Amendment 14 draft 11 at `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`. The reviewed P47D record has SHA-256 `45cdee1b2bac3af43153a2f6ef0e5b24b5f06114d67a2b98e041b419984b33f9`. Code acceptance and full W-66/W-67 qualification remain open.

## Changes and findings

- **RETRY-1(b).** F91 waited behind the resolver even for a matching authenticated retry. A read-side observer can now see authenticated work during live reconnect and during an active decision. An outstanding matching decision gives provisional `pending` with the request ID. Dependency refusals retain their code and pending pair. The observer checks current authorization, the restore hold, argument identity, decision durability and the original fence. A matching retry can observe without starting another worker. Backup configuration checks before taking its separate serialization lock.
- **BK-10(g), §§14.2 and 14.4.** A new restore child could wait past its fence deadline behind its own decision append. Fresh and resumed children now use the existing fence observer under the child’s binding. A repeat of a durably dispositioned parent can observe an active child without waiting for the parent’s resolution lock. The test holds a real append, fails it, holds the resumed append and checks both the deadline refusal and the child’s provisional reply after clearance. `_undecided` was removed in favor of `_reply_errors`.
- **W-66 and W-67.** The socket fixture walks through two- and three-service outages, then disables the replica while the correction’s key blocker remains. Authority and accounting stay in play at each cut. The same fixture exercises note, checkpoint and rendering with a mirror write fault while accounting is usable, and with the standby unavailable. The held-sender cases now include redaction and a session grant. Multipart tests distinguish a held final part, an authenticated operation entry and a held decision. The archive ordering test kills the fixture resolver after a durable barrier, checks that the source archive remains listed without an exit and confirms one barrier effect across reopening and restore.
- **F-RP47D-01.** F91 already injects the native test fault at the decision append. The existing test needed no edit.

The repair adds 65 net product lines. Shared edits are in `logged.py` (binding observation and fence reuse), `daemon.py` (backup and owner replies) and `restore.py` (child observation and completion). `errors.py` registers the provisional code.

## Runs and remaining limits

Runs used `nice -n 19`, disposable Unix sockets and at most two concurrent test launchers. Completed positive controls reported zero real-host probes and zero payload leaks in the fixture logs.

| Log | Result |
| --- | --- |
| `p47e-f91.log`, `p47e-f91-child.log` | F91 timed out at the overlapping retry and, after correcting the restored-store fixture, at the child fence. |
| `p47e-main-final.log` | 71 passed across `test_p47`, `test_logged` and the archive-order case. The initial killed fixture used a fork and emitted the multithreaded-fork warning. |
| `p47e-native-final.log` | Six passed, including the combined native cuts, the already-correct replica decision injection, the restore child and disposition checks. |
| `p47e-strengthened.log` | Four passed with a held local append, withdrawn-right and accounting controls, the controller’s final-part cut, the resumed child’s original deadline and capture durability checks. |
| `p47e-process-controls.log` | The fresh-process kill and the independent worker-and-sender deadline control both passed. |
| `p47e-reconnect-final.log` | Four passed on the final source, including a live retry before the background resolver receives the required copy acknowledgement. |
| `p47e-mutants.log`, `p47e-backup-mutant.log`, `p47e-reconnect-mutants.log` | 14 distinct faults killed by the intended tests, including 11 new and three reused. Two faults were run again on the final reconnect code, for 16 mutant runs. |
| `p47e-anchors.log` | `python tests/review_mutants.py --check-anchors` reported 3,499 definitions and zero invalid anchors. |

F-RP47B-07 and -08 remain startup limits for a legacy cancellation that lacks admitted time and for an admitted change that loses its key. Under -09, matching authenticated retries can avoid another blocked worker. Unproved admission and unrelated lock waiters can still queue. Under -10, the three additional captures have native standby evidence and an isolated mirror-write cut. F-RP47D-03’s older untyped restore log reads remain. D-226 says “can change” without settling the review’s question about rules by operation kind. The conservative wait remains for effects that cannot be proved independent, with case-level liveness left for D4 to settle.

The tests exercise selected orderings. They do not establish every operation crossed with every outage, killed-process cuts around every canonical and decision phase, a killed unrelated-grant run, or all worker-fence and restore-result permutations. The native fixture uses a typed result-key fault while retaining working authentication keys. It does not exercise production KMS custody or external providers.

I produced, ran and reviewed realized synthetic wire replies, release records, canonical effects, authenticated decisions, restored state, process exit status and mutant outcomes. Materiality was a change in the reported phase or binding, fence precedence, or a durable effect. Findings from the tools are recorded above and in the runs. No agents contributed. The null envelope includes production services, representative load and the combinations named above.

I evaluated F91 and its P47E successor, at least three intermediate product states in that lineage, and the 14 single-fault definitions above. The intermediate states preceded provisional-code registration, observation before the backup configuration lock, and observation during reconnect copying. Other edit states lack frozen snapshots. Variant selection used D-226’s assertions on reused synthetic fixtures without held-out scientific data.

I searched D1 1.22 (F-46, F-53) and D2 1.18 (§§9.4, 10.5), their local ratification, semantic history and D-205/D-207 review records. Astra’s F-D122-01 and F-D207-R3-01 remain owner-carried editorial residues. F-D205-R3-01’s window-origin disposition is documentary. D-208 answered SC-D205-R3-01 for comparative qualification. I found no new material D1/D2 tension affecting this change. Hosted issues, private owner records and realized retrieval effects were outside reach.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/daemon.py` | `0759ec37e068d3464308e5c54ae667eb8441b4b3d2071898c5624d25cb867425` |
| `src/upms/errors.py` | `ac18150a13907554c9e00bc347e17eb5e72d84f3eaad0eb925ee2424d571b957` |
| `src/upms/logged.py` | `06d554f4a0005f7d81f1fa8f15437ef79ff00bd756aa907164a65f4e3c695b0f` |
| `src/upms/restore.py` | `8f0b9fbc8b0ed2044da1a3b043f0f5067368ced576b345065e56fa917349a58e` |
| `tests/review_mutants.py` | `15a4a3a104ab8e377e8b7cecc26576963df1a48bb1aafdaf3a9c40257b5be19e` |
| `tests/test_deletion.py` | `452993ab73db5533670073e398508fc40aa7e28650c5824e6d0bfbd7c626ac52` |
| `tests/test_increment16c5_round1.py` | `6273bbdfbfaabfce6ea723f06aa094cc937ad6353fa6c6aa29671dd81f226187` |
| `tests/test_p47.py` | `3b1ab10614ad7e19d22930241163d68c81acc9024be7ede814722c167f75b278` |
| `tests/test_replica.py` | `2108206aa6241b2d5ff455621f1987b8d2ebfe1a11e6f6f3e81c214b4c2f94e3` |
