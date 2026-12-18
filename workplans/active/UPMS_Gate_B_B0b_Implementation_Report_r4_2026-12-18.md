# Gate B B-0b implementation report, revision 4

18 December 2026 UTC · Implementation by Codex, OpenAI · SSDP 7.2.1  
Base `440f0f9` · Left uncommitted for Claude integration and cross-family review.

| Repository path | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `a04634359995ff34f6477dadd99a84d9af089b0b1639ad72938e4b49fc7a3c9f` |
| `tests/test_gateb_owner.py` | `88fd90a4b211c16a0732534f484bea17e0b3cb852b83d3faf7190ac245b71f22` |

## Revision 3 review dispositions

| Item | Disposition and evidence |
|---|---|
| X1 | Applied. Kill at the roll-forward `publish_generation-diag` private rename, finish setup, record the policy incident and guard, then restore the stale private-state/journal pair. Both `status` and installed `open` after simulated reboot return the journal-prefix hold. The public manifest, incident and guard survive byte-for-byte. |
| X2 | Applied. The current private successor binds operation and class alongside a fresh publication ID. Recovery checks both before classifying the transition. The forged relabel, altered rollback bytes with an unchanged projection, and altered predecessor digest each hold without writing. |
| X3 | Applied in Operator repair below. |
| X4 | Applied. The journal for each reservation and OD-4 restore binds the successor bytes and is file- and parent-synced before publishing the serial. Tests cover pre-publication, serial and body cuts, returned sync failures, second kills during exact replay, and missing/mismatched serial or journal data. |
| X5 | The D3 r4 erratum remains recorded in the revision 3 report for the next D3 revision. |
| X6 | Applied in Operator repair below. |
| X7 | Optional change left deferred. Setup retains its early no-write refusal for existing gate residues. |
| X8 | The evidence covers process kills with surviving page cache. The manifest-rename/parent-sync power-loss interval still requires real-host durability qualification. |
| X9 | Applied. `owner publication journal differs from the durable owner prefix` identifies a journal-prefix mismatch. A plain projection mismatch still reports `manifest differs from the durable owner prefix`. |

[Claude revision 3 review, §§3 and 8](UPMS_Gate_B_B0b_R3_Claude_Delta_Review_2026-12-18.md)

## Exact serial recovery

A serial journal carries the exact private successor and its digest. When the observed private state and public manifest still match the recorded predecessor, recovery independently reads the owner serial. An exact predecessor serial discards the unstarted publication. An exact one-ordinal advance for the named operation permits replay of the saved successor after syncing the serial directory. Recovery independently re-reads the private state and public projection before clearing the journal. If the private successor already survived, normal successor recovery first checks its binding, the actual serial and the predecessor/successor manifest guard. Other serials hold. The reservation remains bookkeeping and restore remains a provenance hold. Neither authorizes a mapping, serves data or replaces a backing. This meets the R13 requirement to hold until the exact O prefix is independently observed and the D1 order in which readiness withdrawal precedes a restore event. The owner-private journal advances to format 2. A pending format 1 journal holds with the invalid-journal reason. [R13 r3](UPMS_Gate_B_B0c_R13_Interfaces_r3_2026-12-18.md) [D1 r3](UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md)

## Operator repair

- Any O entry, including `status`, may finish or roll back a pending publication under exclusive lifecycle exclusion. An untrusted or mismatched journal holds until the exact owner evidence is available.
- A surviving newer serial without its exact publication record and body holds. Recover the independent history before retrying.
- An interrupted sample includes a private latch clear that was never acknowledged. That window, an unresolved incident and lost policy-witness or receipt evidence each hold. Where there is no lawful supervisor witness for a never-enrolled incident, the operator-repair restriction from revision 3 still applies.
- A durable restore event holds for positive independent owner provenance. The recovery of its exact publication leaves the backing and ownership unchanged.

## Verification

The individual mutants ran on scratch copies and failed the corresponding named-hold or resumed-completion oracle.

| Mutant | Result |
|---|---|
| MJ2, remove current manifest membership in journal before/after | Killed. The stale pair could otherwise erase the public incident and guard. |
| MJ3, remove rollback predecessor hash check | Killed by altered predecessor bytes/hash. |
| Relabel, remove the private successor operation/class comparison | Killed by a rollback journal relabelled as roll-forward. |
| X4, publish serial before journal | Killed by exact retry after the serial cut. The mutant returned a missing-history hold. |
| X4, suppress serial-ahead roll-forward | Killed by exact retry after the serial cut. |
| X4, replay while the predecessor serial survives | Killed by the restore journal cut before serial publication and the readiness hold on retry. |
| X4, drop the embedded successor hash check | Killed by altered successor content. |
| X4, drop the named one-ordinal serial-transition check | Killed by a forged successor serial jump. |

`nice -n 19 python -m tests tests.test_gateb_owner tests.test_gateb_lock tests.test_gateb_host` passed **123 tests in 1554.929 s**. The four targeted regression tests passed before B-1 work began. The full suite and P1/P4 ran in parallel with B-1 work. A separate rerun of six owner tests on the final fixture source passed in 44.511 s after the last oracle improvement.

| Probe | Cuts | Completed | Named hold | Manifest mismatch | Raw error |
|---|---:|---:|---:|---:|---:|
| P1, clean setup | 383 | 334 | 49 | 0 | 0 |
| P4, installed open after simulated reboot | 316 | 286 | 30 | 0 | 0 |

P1's 49 holds comprise 12 unadmitted backing cuts, 32 unverified mappings and five settled prefixes without readiness. P4 held on 25 unverified mappings and five settled prefixes without readiness. Each probe completed 30 serial-ahead cuts that held in revision 3.

The probe uses each distinct clean trace label once and kills the owner process at that label in a separate fixture. P1 retries setup. P4 retries installed open after a simulated reboot of a never-enrolled setup. Each successful retry must report current readiness. The harness checks surviving key inode and bytes, at most one format, and absence of close or unmount, using fixture commands and paths only. A fixture snapshot initially restored the journal with the wrong mode. The harness now restores mode 0600 and checks the next entry before reading journal details. The owner script used one revision-4 implementation plus eight independent mutants.

## Evidence envelope

Examined and executed the isolated O publication and replay paths, exact private and public history checks, serial replay, both named entries, lifecycle exclusion and fixture readiness. The reports describe fixture process kills with surviving page cache and supplied policy or enrollment observations where applicable. Real devices, real systemd ordering, live supervisor composition, power-loss behavior and independent acceptance remain outside this evidence. The revision 4 repair exposed no new possible SERIOUS CHALLENGE to R13 or D1 within its scope.
