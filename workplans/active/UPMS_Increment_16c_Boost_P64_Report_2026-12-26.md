# UPMS P64 · Amendment 11 choice 1

26 December 2026 · SSDP 7.2.1 · F126 · D4 implementation and evidence

**Authority.** D-236 ratifies Amendment 11 draft 8 at SHA-256 `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5`. Its section 4 gives the joint U4 gate with D-229. I verified the draft, review 8 and the texts it changes against the owner record. This report is for the subsequent independent review.

**SERIOUS CHALLENGE · D3/D4, established-loss input.** “For a still-needed replacement absent after replay, record not recovered unless loss is independently established under D-205 A3. In that case record missing instead.” The selected recovery state and applied log can prove the redaction and the absence at this cut. The custody and deletion paths supply no restore input that binds an independent, complete all-copy loss finding to a still-needed redaction replacement. The production decision for established loss stops at that boundary. The typed loss projection has a synthetic positive and negative disclosure control. It does not witness production classification or itself supply a loss proof. C-14.4-35 and W-42 remain open at that boundary.

## Changes and surfaces

F126 checked and swept the live restore workspace before its selection question. It classified the unavailable redaction replacement with ordinary missing references. The offer now privately validates the selected archive and shows its verified ID, cut and creation time with the fixed warning. Refusal or EOF bypasses live restore work. A changed local selection is validated and offered again. Selection files use the existing private scratch custody locks so startup can reclaim them after an interruption. The existing live authentication and log proof or acknowledgment come later. Replay keeps the redaction barrier and purge before opening, and records a still-needed absent replacement in the protected column. It applies later removals before making that decision. The selected archive supplies the replacement record and bytes when present.

| Surface | What it shows |
| --- | --- |
| `restore.py` | The canonical restore record and authenticated restore entry hold the protected gap separately. The ordinary replay output carries generic references and unrelated restore facts. |
| `restore_coverage.py` | The existing time interval and tier coverage. Generic reference lookup excludes typed redaction losses. Protected lookup evaluates the redaction binding, current visibility and restrictions. |
| Status | Existing proof and interval, credential, custody, tier and scope facts. Gap identities and counts are withheld. |
| History | The exact “cleaned text not recovered at restore ⟨id⟩” on established entitlement. The typed-loss fixture renders “cleaned text missing since restore ⟨id⟩”. In the hidden case, the readable view retains its ordinary projection. |
| Restore command | The first archive offer and fixed warning, the later separately required decisions, and the existing completion fields. The test restore and base-backup route omit that offer. Protected gap lists and counts stay out of command output. |

Migration 47 adds one column with an empty default. Its SQL digest, in-place upgrade declaration and recorded schema agree. Net product change against F126 is **+132 lines**, including the schema inventory entry and excluding tests and prose.

## Evidence and limits

The run and mutant results are recorded below.

The U4 fixture now derives the exact protected gap, generic references, unresolved positions and scopes, and receipts from the cut and applied log. The stopped safety start must decide the ordinary pending operation once and its verified archive must carry the decision. The branches keep the archive or make its published name unavailable. The separate unknown-witness case exercises acknowledgment, and the lower-level store-loss control destroys the fixture database before recovery and witnesses no safety archive. The store-loss control has no independent CLI witness. The ordinary serving-instance trajectory is additional coverage.

**Material findings and realized record.** Source inspection exposed the pre-offer staging sweep, the generic missing-reference leak into history, and the custody needed for offer files after interruption. Tool runs exposed the digest-bound upgrade declaration, the independent ordinary reference from a second redaction to the first replacement, and the need to await fixture purge bookkeeping before equality comparisons. I produced, ran and inspected synthetic PostgreSQL, process, filesystem, recovery-log, schema and mutant results. No agents ran. The null envelope excludes owner data, real hosts or providers, physical loss, production timing, capacity, acceptance and deployment.

**D1 and D2 tensions.** I checked D1 1.22 F-45, F-46 and the D-209 reading of F-46.3, the W22 register and revision, W26, D-214 and semantic history. SC-16C8C-01 and F-080-01 are settled by D-209 for waiting spans. F-A4-14 and F-A4-21 concern hidden coverage and were addressed by D-214. F-W26-01 on deletion markers remains with D1. W22 records D-208’s disposition of SC-D205-R3-01 and the open D2 1.18 §10.8 wording item F-D207-R3-01. I found no new D1 or D2 tension. The local standalone D-205 and D-208 packages, external issue registers and private deliberations were outside reach. No retrieval method changes.

## Runs and mutants

All runs used disposable fixtures at nice 19 with at most two test launchers. No requested case was blocked by Unix socket policy. Restore assembly includes a base-backup run with a later committed redaction in its applied log. Final targeted runs passed the warning and T04 controls, W-68, the command reader and interruption checks, all three U4 command cases, and the three updated adjacent redaction fixtures. The final U4 run checked closure both before and after purge.

| Whole module | Result |
| --- | --- |
| `test_restore` | Final whole rerun passed all 60. The initial run exposed a stale W-68 expectation and a T04 setup that had skipped publication. Both corrected witnesses passed in focused reruns and in the final whole run. |
| `test_restore_assembly` | 68 passed |
| `test_archive_ops` | 41 passed |
| `test_archive_custody` | 14 passed |
| `test_upgrade_serving` | 17 passed |
| `test_upgrade_one_transaction` | 35 passed |
| `test_upgrade_source` | 18 passed |
| `test_migrate` | 17 passed |
| `test_increment16c8a_db` | 46 passed |
| `test_increment16c8b_db` | 89 passed. The known `BK6_archive_status` case found `not_checked_yet` in place of the expected `no_verified_off_machine_copy`. |
| `test_increment16c8e_db` | 20 passed. The known `BK6_remote` case found `last_attempt_failed` and `not_checked_yet` in place of `no_verified_off_machine_copy` and `last_attempt_failed`. |

The formal comparison covered seven source variants. Final P64 descends from F126, and all six direct single-fault descendants failed their intended assertions. The parent Python and SQL tree digest is `c7b8aa54edd022ca5f30a38c729f499b7da923f8a705f61328db11876d3d56f2`. Earlier development runs also exercised intermediate P64 states before the digest and private-offer custody repairs.

| Mutant log stem | Failed assertion |
| --- | --- |
| `p64_warning_only_after_redaction` | The first offer without a redaction must give the exact fixed warning. |
| `p64_warning_reads_another_archive` | Validation reads only the selected archive. |
| `p64_replacement_taken_from_a2` | The restored records lack R even though A₂ holds it. The mutant substituted A₂ at load. |
| `p64_gap_in_generic_missing` | The exact protected record carries the gap outside the generic list. |
| `p64_refuse_every_reader` | The entitled history contains the exact not-recovered label. |
| `p64_count_without_entitlement` | The hidden view equals the no-gap view, including coverage and status. |

The whole anchor check found zero invalid anchors in 3,837 definitions. Whole-module logs use their module names. Focused logs include `final-T04.txt`, `final-W68.txt`, `final-custody-readers.txt`, `final-U4.txt` and `adjacent-redaction.txt`.

## Changed files and SHA-256

```text
2dc0f6bd93dd4e617543b8ca2184c3bb10565160d491e77df054b0cf7b1a6704  src/upms/README.md
187ea60b2dd54b369707c9876a569723fce7d5ca51327ab468309348eeec9a05  src/upms/cli.py
bdf7d52a96ebc3af1cec1cd2dd3df31484887e3a93183c4fef0c62384432def9  src/upms/db/migrate.py
5bbad8dffbf0953b51e0eb6f16cf029e882b8f39f6e510aab349dde1d4a646a6  src/upms/db/migrations/0047_archive_custody.sql
35e5e4c190eee2c7b10af9f8592e9c27e3f9da604efd01a17b247eb234279578  src/upms/db/recorded_schema.json
ce449ff572dd0fd93cdf0d0e0f2c9c23be07f18e4da6ee7c04de2721956b79ca  src/upms/history.py
d8fda8001d7b270173bcb8f157c6c5ed336b5f3315c2b1bfea5434528b551e78  src/upms/restore.py
41090f1d4aaee0a65feb90f0f0ccbd6523133817a48a861fb341347628d546d1  src/upms/restore_command.py
0f3bec2d8154e9b0d57aa21ff9dc7ac0dd36cfca9bf668da556240cf26fc77a5  src/upms/restore_coverage.py
2645807d3ace964d686a7e7ad9701e0b2474c7684e4cdfe53c6a4c63cfea32db  tests/review_mutants.py
f72dd64fac1f90da18e64b1a6d312b63ae68bdff18ecda8c2c4ab54fd1bbdf6b  tests/test_increment16c5_db.py
952092e5772d9b334a2173ffe4767121501d7c9b0908ac79e7d47be639516d98  tests/test_increment16c6c_db.py
8aee7340204e2ee859ae7a94294f8ff3c59c76c4d62c0a3d60c655a2e45c12cf  tests/test_increment16c8f_db.py
1160f7fdde0621328da3cc0caf9d6e148f0c07f117c6a3887f1c985ce125e223  tests/test_restore.py
fe0e6872e22b105eaf84e73c90747489b5d9331f0fa66831646207cba7f8640f  tests/test_restore_assembly.py
c775215a2f565b9544dfb36417bc226061e886f1dca685ddd797f1eee2c0d139  tests/test_upgrade_serving.py
2cbd4a8bc4ecacf2a94f0244b60db97e27dda65b1278fb7729515ff6689c8e7f  tests/upgrade_child.py
```
