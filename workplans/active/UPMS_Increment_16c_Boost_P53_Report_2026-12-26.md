# P53 · Which archive copies a deletion waits for

26 December 2026 · SSDP 7.2.1 · D4 builder check on the F98 export · Claude review pending. Migration **0046** is the next free number here. The merge lead may renumber it. The product delta is 93 net lines including migration SQL.

## Authority and changes

I verified D4 0.85 and evidence 1.89 against D-209, checked the available amendment bindings and read core §12.7 and B1 in 6.29. Core 6.34, its Amendment 1, and Amendments 14–17, 19 and 20 with their combined ratification are absent from the export. I used the brief and the build note's 6.34 excerpts for those authorities. Amendment 8's §5.4 expressly allows new steps to extend the registry table.

| Rule | Reading and repair |
| --- | --- |
| 1 and 2 | D4 §12.6 says “whose cut lies after the unit's creation”. At equality the creation is already visible under §14.5's cut definition. The clause lists required copies. Core §12.7 and B1 and D4 §5.2 require counting possible custody, including unknown boundaries. Status, listing and retirement share one per-unit comparison with canonical creation and removal of both live forms. New cuts carry snapshot history because restore replay can reuse positions. Incomparable cuts count. Portable custody drops 0031's deletion-position fallback. |
| 5 | D4 §12.6 says “no archive was written while the content existed”. A later send can still write the saved content. Core §12.7 and B1 require proof of absence for unasked completion. Inventory keeps possible sends through cleanup and replay. Durable pre-send refusal can still permit an unasked end. Legacy rows and acknowledged history gaps can leave the proof open. |
| 7 | D4 §12.6 and core §12.7 require a hold-free deletion with insufficient outside-copy evidence to show `managed_complete` and the warning. The recorded `complete` remains in history. An existing owner answer still applies. |
| 8 | D4 §§5.2 and 15 bar a present destruction claim while a copy can still hold the key. Status shows `destroy_pending` when a hold is open. Relevant archive evidence makes historical keys eligible for another retirement check. After the holds clear, retirement records a new check position, retaining the original destruction position and leaving the wrapped key empty. |

For the owner, an old or uncertain cut can keep the deletion at `purged_live` and its key at `destroy_pending` longer. Once the listed copies leave, a failed send that may have written bytes or an acknowledged history gap can bring an extra question. Use `attest-no-outside-copies` only if you can confirm that no copy made outside UPMS's targets remains.

## Evidence and open gates

Tests cover creation, between-removal and first-empty cuts, two units and two targets, missing creation, unknown staging and incomparable history. They exercise historical claims, independent holds, a partial transfer followed by cleanup and replay, and the owner answer. Rules 3, 4, 6 and 9 retain the exit rules, the §14.2 durable-send boundary, effective `purged_live` over recorded completion, and independent custody. The send fixture stops after append, after canonical commit and after a local decision while its off-site copy is pending.

**Compatibility finding for D4 review.** The private source-stage recovery profile binds build 45. With 0046 the existing guard refuses build 46 as `recovery_profile_unavailable`. The source-stage compatibility test stopped in setup. The merge needs separate compatibility evidence for the source reducers and finalizer. Ordinary archive restore and the 45→46 registry and migration witness passed in the disposable fixtures.

Lost or removed targets, replay binding for their attestations, provider bytes after those attestations, leftovers under other target names, and work on absent disks or in unknown folders remain open. D-172, F-B33-01, the archive pin, T168 and D-217 retain their existing gates. Amendment 22 was outside the supplied authority.

**Realized record and null envelope.** I produced, ran and inspected synthetic PostgreSQL, filesystem, recovery-log and fault-injection results. These cover the listed fixtures only. There were no agents, real-host probes, live provider or replica qualification, power-loss results, capacity measurements, or claims of per-unit cryptographic erasure. Material tool findings are the position reuse, the pre-transfer `name_exists` boundary, the old schema refusal, and the witnessed states above.

**Upstream tension search.** I checked accepted D1 1.22's F-53 target binding and D-65 restore coverage, local semantic history and the Amendment 4 and 8 reviews. They record F-46.3's waiting-span disposition (D-209), F621-01's T148/T167 resource qualification, and references to the D2 comparative-study disposition SC-D205-R3-01 and editorial F-D207-R3-01. None supplies a conflicting P53 rule. The exact D2 1.18 and D-208 package, branch-only ledgers, private discussions and remote records were outside reach.

## Runs and variants

| Log | Result |
| --- | --- |
| `p53-witness.log` | 20 pass, including nine P53 tests, two BK-2 cases and the applied-schema checks. |
| `p53-custody-regression.log` | Seven pass for known work folders, provider and physical custody, replayed attestation, secondary retirement and historical status. |
| `p53-source-profile.log` | Source-stage refusal in setup, separately from the passing ordinary restore cases. |

I evaluated seven variants in the F98 lineage, one P53 candidate and six single-fault descendants. The `p53-mutant-*` logs show six assertion failures, one per fault. A separate key predicate lost the incomparable hold, a shared deletion-wide interval held the wrong key, send time or cleanup falsely permitted completion, a display-only change omitted the new key check, and always asking withheld the proved unasked end. All runs used disposable fixtures and Unix sockets.

## Changed files and SHA-256

| File | SHA-256 |
| --- | --- |
| `src/upms/archive.py` | `4c6fe5defcca3d9f4369dc48975805ceb9a0eb09f9aa120930ef0a698d830cc9` |
| `src/upms/backup.py` | `041e8ae01ea374daa3bf36cf71ceb17d58b9af0cd15516471d8f53279d267d84` |
| `src/upms/deletion.py` | `614c381e12b02d82063e4a13f1c6acf9c8d80c41fc8e30eb84a5eae9b87b62b0` |
| `src/upms/keys.py` | `9ede5a84797ca6bfa2bca8fa170cbbbbbcd421e6f74d39f2681e635a7de15b12` |
| `src/upms/purge.py` | `578c721e8ac9cbc3857baa20c23fe6d7254092e964c9b0723c008b1fb52aa5ea` |
| `src/upms/db/migrate.py` | `ffe61499814d197b61912de376115d90bae6a61f8693bae95380f902c7bb6f52` |
| `src/upms/db/migrations/0046_archive_custody.sql` | `c1d7a68b6c79b0f1938369331e49ed12da73943845368a723788fe3c6d78cef9` |
| `tests/test_archive_custody.py` | `4377d4be584fa1f967f36a0d2d36f8311cdbb8ac8b3c64489f67e0388164cb1f` |
