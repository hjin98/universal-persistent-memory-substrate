# UPMS Gate B · Sparse status segments, and round A0 repairs B-2 and B-5

21 December 2026 · SSDP 7.2.1 · D4 implementation, unbound fixture candidate

**Claude wrote this code and this report.** A review by a different model family is owed before anything here is bound.

Governing text: sparse amendment r5 (`745e330d…`), ratified by the owner; disposition r7 (`376ee7c5…`) §7, endorsed by the owner. The change is made on `ad2bcb0`.

## 1. What changed

| Point | Change |
|---|---|
| Sparse rule, SP-1 to SP-3 | One walk, `resident_use` in `instance_layout.py`, replaces the two separate walks of FIRST and the service. Both now give the same answer because they run the same code. A sparse file holds unless it is a `pg_subtrans` segment that meets every condition of SP-3. The rule for dense files is unchanged. |
| SP-4 | The walk returns allocated bytes, and FIRST charges them, as before. No other code sums the live directory. |
| Source launch | The stopped state is read again after the walk. The launch does the whole check only once, so a change during the walk would otherwise pass. |
| B-2 | `serialize`, `compare_and_append` and `confirm_durable` check the ledger's place before they open it. The check just before the write stays. Plain reads are not checked, as r7 lists only these three. |
| B-5 | A mapper name that leads nowhere is unresolved, so it refuses. A name that does not exist is still absent. |

`LAYOUT_SHA256` in the owner tool follows the new `instance_layout.py`.

## 2. Same observation

SP-3 asks for all conditions in one observation. FIRST and PREPARE each take the whole proof more than once before they write anything, so every walk that a decision rests on is followed by another reading of the stopped state. I first added a second reading there too. The mutants without it survived, because the repeated proof already caught the change, so I removed it again.

The final walk before the write has no reading after it. The service cannot start one at that moment, because the step holds the lifecycle lock. A server that someone starts by hand then is not seen. Both were so before the change.

## 3. Witnesses (amendment r5 §10)

| No. | Where |
|---|---|
| 1 | A real crash, recovery and clean stop of PostgreSQL 16, then FIRST (`test_sparse_first_admits_a_recovered_cluster`), PREPARE (`test_sparse_prepare_admits_a_recovered_cluster`) and the source launch (`test_sparse_source_runs_over_a_recovered_cluster`) |
| 2, 3 | The cases of `refused` in `tests/gateb_sparse.py`, at FIRST and at PREPARE. They add 4,096 bytes over whole pages, a name with a newline, `pg_multixact`, `pg_serial`, `global` and the log. |
| 4 | The source-launch test: the old holes are unchanged, and the segment grows by at most one page. The write demand itself is not computed there. |
| 5 | A PID file and a control state other than shut down, with a valid sparse segment in place, before the walk, at FIRST and PREPARE. After the walk: both changes at PREPARE, the PID file at FIRST. The after-walk case at the launch is in `test_layout_source_rechecks_inventory_and_stop_after_the_probe`, without a sparse file. |
| 6 | The cases of `admitted`, at FIRST and at PREPARE |
| 7 | Both sides run the same case list. The source launch uses the service's check, and its own test covers only the recovered cluster. |

B-2 and B-5 have cases in `test_U0_external_ledger_classifies_its_parent_before_lease_and_publication` and `test_U0_unreadable_scratch_mapping_is_not_an_absent_one`.

## 4. Checks

On the final files, in a sandbox without Unix sockets (`UPMS_PG_TCP=1`):

- The five sparse cases at FIRST and PREPARE, the two U0 cases and the launch case pass. The crash case at FIRST also passed eight times at once.
- 18 single-edit mutants are caught, and three unmutated controls pass. The mutants cover each condition of SP-3, the charge, the service's use of the walk, the reading after the launch's walk, B-5, and each place of the B-2 check.

Earlier states of this change passed `test_gateb_owner` (79), `test_gateb_b3_glue` (107, with a real PostgreSQL 16 build), `test_backup` (114), `test_gateb_upgrade` (54), `test_gateb_b0d` (48), `test_gateb_adapter` (44), `test_gateb_nonce` (24), `test_gateb_recovery` (20), `test_gateb_ledger` (19), `test_gateb_enablement` (13) and `test_gateb_routing` (66). The files changed between and during those runs, so they are not evidence for the final files. **The full suite on the commit is still owed.**

## 5. Limits

- PREPARE and FIRST run here on the fixture host with a simulated quota. No installed host, real volume or owner tool was used.
- The size of a real hole depends on PostgreSQL and the file system. The tests used PostgreSQL 16 on ext4.
- The findings that r7 leaves for part B, and its stated limits, stand.

## 6. Evidence and lineage

This round prepared source-level fixture evidence. It produced no gate result. There is one design. Three things changed after a test or mutant result: B-2 first covered plain reads too, and four existing cases failed; the second stopped readings of §2 were removed; and the crash helper now retries a restart, because a killed server's children outlive it briefly.

## 7. File hashes (SHA-256)

"Before" is `ad2bcb0`.

| File | Before | After |
|---|---|---|
| `ops-draft/upms-luks.sh` | `5462eab60dbbaafbf5c0bf9caade8bd7e76bd8c2714bd4ddbc37e1530c81ebb6` | `7d5e36b93351b04cf854c19f8e6b49636c4908ed255c8235257cbf5db3a38905` |
| `src/upms/gateb_b3_helper.py` | `0fc9966097008d22ac1999d65b0db407dc06bb72578a351048aadd27043ba785` | `32a2dd499ecba5eda2e425aafd50ba7041a26d7cf7f077b9ceaf85c8d3f6f3d4` |
| `src/upms/gateb_entry.py` | `9847c67c88f8aadc55468be63e070a7f7e8abba3eaf9080c638e7d00c92e7c27` | `0466380e7138db26c5f5016d7c907696eb2ddba57b0894bfd9cdf0483a64744a` |
| `src/upms/gateb_ledger.py` | `1df60d4510ec1a420404a480216aa7c2b186345adcd62e857617bfc525fdb227` | `dadb77de26c75387493eedba1c5b78b5834ca4630d4d7bd4dc2a3a715b75d62a` |
| `src/upms/gateb_recovery.py` | `fa13564d47449129b0351ee21a79d3ae4d9aa571c5b295c230a9ca38c6745166` | `f86da0e498b4958997acfdb875ff6bdb254ab459a12b96c9068c151fea44145b` |
| `src/upms/instance_layout.py` | `c186d5437024d8788ec85c4899704cf8e26966e6368553b39d51a9cb2d4997c8` | `a380fd17ab9495ebf8f61cb26bb86184580bbd8ffabed2b8fb08157e884405c8` |
| `tests/gateb_sparse.py` | `new` | `c9d094e463e6746943fd9dd233eb1678c282d6ca159cc5b7d70c6bccff3131d2` |
| `tests/test_gateb_b3_glue.py` | `da1cddb46a30e5bf8663806cf693d373ee951e5b845417c33572729d1e1d7ad0` | `b601526ad6c3c16b2991b1ff90694464b8c0d7a191de5ad3b41c055b15e10b63` |
| `tests/test_gateb_integration.py` | `33f06a05ea07a952c7cbb66d3f7e234faecf1ca232f2801794c5851334c8081c` | `ab2ea5291d93676ca564a70e638d6ec6d50d136ac7999933596369858a999628` |
| `tests/test_gateb_owner.py` | `b859984fe21f8e2534ec3c719a6e3b1eea5688c288eac911062cdbad7a8d59f2` | `a515033153f725b0efa3a489e9b27e3ad01417c9232180adc54c3ad2d93ba3a9` |
| `tests/test_gateb_routing.py` | `5183c881a00a86e5689b3f4ee511c478d2c2412be9f53575ac0f1e358d9cb4ae` | `23b9c8215c4c73d5e4b9fb21f2112e419e45216aa01eddabbcf1670d95691704` |
