# UPMS increment 16c boost P51U · dated backup checks

26 December 2026 · SSDP 7.2.1 · F100 plus P51T · provisional builder result for Claude review

Draft 11 SHA-256 is `e4809c919b09d5ffa560d90399db4825edced7917314c17b663aaf7af7baa524`. The P51T Claude review SHA-256 is `5bf30593e7da8fc785d1e89d1a978c61d7ad7f08c318c265df7f0d169c6fbb94`. Amendment 23 still awaits the owner's vote. **SERIOUS CHALLENGE F-RP51-01** remains with D3/D4 because A19 requires proof for each statement. Keep 0046 provisional until the vote. The lead renumbers it on integration.

## What changed

- **01, 02 and Draft 11.** Listings take an order number and retain their scope in the worker. A completed result updates all affected copies in one transaction. A cut-off listing gives no doubt. A read keeps its durable opening in its archive row, which its closure consumes. Startup records a boundary for old listing deliveries and settles open reads. A worker retries the same result after a database error before giving up its slot. The table keeps the latest facts, doubt, retry and proof for each live archive, plus the startup order. Maintenance removes obsolete file entries after recorded exit or failure. Owner status can recover retired publication history from the local log.
- **03.** Product startup requires the current registry before settling reads. Upgrade runs 0046 inside the offline transaction. Logical restore applies missing steps after loading the cut and before serving. The test that impersonates the step-40 binary now leaves the observer out of that fixture. The upgrade comparison ignores the virgin journal and unused sequence while comparing existing rows and sequence positions. The serving test now plants a genuinely unknown step.
- **04, 05, 07 and 08.** Four separate tests cover the surviving faults from the review. The read retry doubles while file-list facts stay unchanged. The renewal turn opens one day before read expiry. Listings last five minutes. The boot clock governs age within a boot and the wall clock governs it across boots, with future dates unusable. The worker's malformed-result handling is confined to looks.
- **06 stays open.** An uncertain log head can still produce N. Switching that to C safely requires carrying a distinct unavailable-proof case for a previously eligible off-machine publication through status and L0. A generic C on a log error would misclassify local and unproved copies.

**Size.** **419** net product lines against F100, schema included, 28 fewer than P51T and 89 above the target. Draft 11 still says “A completed listing gives a separate result for each archive that had already reached its final name at that target when the listing was entered, even if proof of publication comes later or the file has since vanished.” That keeps the final-name markers, entry scope and atomic result updates. Durable read opening, the two later entries required after doubt, and the restore and reconfiguration boundary also remain. I kept the second log check at status. Saving 35–45 lines there would defer detection of damage to a local proof, so I would keep it until the owner explicitly weighs that cost.

## Runs and limits

- **111 controls passed**, `p51u-controls-final.txt`. These cover the bounded journal, failed-close retry, restart and ordering rules, read turns, remote publication, status consumers and backup work isolation.
- **35 passed**, the full `test_upgrade_one_transaction` module, in `p51u-upgrade-final.txt`. The first run reached the upgrade assertions but failed on comparisons that included the new empty journal and unused sequence. The final comparisons preserve the check on pre-existing data and still detect a populated journal or used sequence.
- **2 serving and 2 BK-6 consumer cases passed**, `p51u-upgrade-serving-final.txt` and `p51u-bk6-consumers.txt`. The serving cases exercise live-log restore from the selected predecessor archive and refusal before recovery on an unsupported registry. Unix-domain sockets, peer authentication and private PostgreSQL children worked here. The entire serving module was outside the run.
- **9 image wire tests passed**, `p51u-upgrade-boundaries.txt`. `ImageCaptureCase.test_capture_admits_catalog_before_reading_cut` stopped in setup with `recovery_profile_unavailable`. Native capture needs Unix PostgreSQL peer authentication and a qualified source-stage profile. This profile binds source 44 to build 45. Extending it to 46 needs separate qualification.
- **15 of 15 mutants killed by their intended cases**, `p51u-mutants-final.txt` and the individual logs. Four disprove the surviving turn, scope and expiry faults. Two disprove dropping a failed close and raising doubt for a given-up listing. Nine recheck the earlier P51T faults. Source SHA-256 `9990cf4b1a0fb1ac40d129d790143c30dcd68a08e3138d6fa87dd7c0a6f4d8cc`.

I produced, ran and inspected realized software results. The null envelope was disposable PostgreSQL, synthetic data and provider bindings, controlled clocks, injected failures, and fixture child processes. No agents or production providers ran. These runs establish neither production 200 ms latency nor provider costs or behavior through real power loss. One product lineage continued P51T from F100. Fifteen isolated single-fault variants descend from this candidate. Intermediate fixture reruns checked the same design.

BK-6 runs still without a full witness include the following.

- Restore with a valid target file and lost publication proof through both statuses and L0. Publication with an entered listing that expires while publication stays unproved. The two early-list directions and missing-digest read suppression have component witnesses.
- A failed full-read refresh at the exact 30-day boundary through both statuses and L0. Definite folder loss and a wrong provider SHA-256 through the real adaptor and both status paths. Clock restart and a future date have controlled witnesses, with no computer restart run.
- A process kill after reading bad bytes but before commit, followed by another interrupted startup and a third kept copy on a different target. Settlement and late delivery have transactional witnesses. Same-kind overtakes are excluded by serialization.
- A configured move while a look is in flight, followed by checking the new place. Removal and return and mismatched places have separate witnesses. The current daily-hour input cannot exercise a changed schedule period.
- A real transfer exceeding a listing interval beside a second target, then verified via both commands and L0. Dispatch independence and older sound fallback have separate witnesses. A real transfer hitting the read-time limit also lacks a fixture witness. A stale older copy beside a newer bad copy and a declaration, simultaneous age and failure warnings on one line, and a corrupt required retention successor behind an unchanged listing still lack the full consumer trajectory.

The local D1 1.22 text, ratification, Astra review and semantic history were searched for D-65 restore-gap coverage, identity neutrality and recorded retrieval-translation tensions. I found D-65 and the recorded retrieval-translation challenge, with no dated-backup conflict in those records. The exact D2 1.18/D-208 package, core 6.34 and external issue records were unavailable in this copy. F-A19-63, F-B33-01, F-A23-09, D-172 and F-A23-20 remain open.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/archive_looks.py` | `75ab0af62d37adb6ba63ea2cb5c319655cacdd5312be1f4953722d7a8aaf8f16` |
| `src/upms/archive_ops.py` | `851336a2d5d72a6330e5fdd79d3b457ab700453626e4ba0a9b5e64c3f2e4b86d` |
| `src/upms/backup.py` | `5f260ae05559ad49d3bfab8d7e14c5b18967d3e988fd0cfdf6ef94d35d03332e` |
| `src/upms/backup_worker.py` | `868ea03cea6ac5c37a705a5dd80c1031a5cf710cb2f61954e6e7f687deac31e7` |
| `src/upms/db/migrate.py` | `5ffd1a43629a85c7e3d380cfd91fcb4e2191fd79793672373509abfa486e9ac2` |
| `src/upms/db/migrations/0046_archive_looks.sql` | `3cea9af1dde157529ff46136e73a1b2ae76fd1f8e1a9188ae41e9750aebf89cb` |
| `src/upms/db/recorded_schema.json` | `e615fe81d3c28543766d2deef1ccd9e36f8f8b3042c55bb6c875cdc2979e6db9` |
| `tests/review_mutants.py` | `19c0bf673b1545d0a56e8bf936c0dc7c67cc82cad704642e2ccb08637c881e68` |
| `tests/test_backup.py` | `9544c1535930d50cabca794432f04bd38d1a80df52724da92e9b160e96ba179f` |
| `tests/test_backup_p51_policy.py` | `45626392437fd81b7b249e534b97e7e052a1edff809a59b4e7894ed0b0d72b7a` |
| `tests/test_backup_p51s.py` | `dd90e3f0c0605ecc2e92d15a740b2c998f686f0f1449b8f918999295a729e553` |
| `tests/test_backup_p51t.py` | `7369fe277b068289a545fe956d6c309bcad04ccd6a9b84e3c926ac6c44cf84a3` |
| `tests/test_backup_work.py` | `f9330afc3267dcf29ff13ce4c78e30dc8b4521bdfb7830d3fdf88b938d82ff3b` |
| `tests/test_upgrade_one_transaction.py` | `d7ccf53dbf9bccf48c265840c02f8993aba40d2e16dc1e370347506814b3eee7` |
| `tests/test_upgrade_serving.py` | `0d414f1fecd4ae719aabf1590ecd211fed6a5cc20f23379ffe13ffc17054384d` |
