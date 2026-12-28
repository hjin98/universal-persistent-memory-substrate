# UPMS increment 16c · P70R implementation

26 December 2026 · Codex, author · F151 · SSDP 7.2.1 · for independent Claude review

D4 0.85 §§14.2, 14.4 and 14.5 and evidence 1.89 govern this repair. I checked the owner hashes for Amendments 14, 17, 19, 23 and 26 against D-226, D-229, D-230, D-234 and D-237. I reproduced every in-scope finding from `UPMS_Increment_16c_Boost_P70_Sol_Review_2026-12-26.md` on F151. Its SHA-256 is `bcb2a0d88cc78298cd699b3ebe5e50bed037d1efee60d47e887155c3c7c63691`.

| Finding | Reproduction and repair |
| --- | --- |
| B66-01 | A frame-boundary loss between reconciliation and final open could drop a recorded position. The final open checks the floor and witnessed digest in the one-copy, two-copy and silent-secondary branches. The floor includes the proved head reached by reconciliation. |
| B66-02 | A bad secondary frame blocked startup, proof of damage failed to block a later append, and a refused serving right still permitted local replacement. Reconciliation compares authenticated histories, binds secondary suffix trimming to the bytes it inspected, and copies from the proved peer. It refuses divergent histories and preserves an individually authenticated frame beyond a break unless the proved replacement already contains it. Local replacement and sync use the serving guard. Subsequent logged changes wait for required copies to be proved again. Status can sample the acknowledged prefix while a send is in flight. |
| B66-03 | A changed successor could still appear under its old name, and a policy revision could commit before unlink. Removal now compares sampled file metadata across verification, rechecks the log and settings and holds the logged-operation lock through deletion. Local metadata includes directory and file identity, size and modification/change times. Remote metadata includes size and any reported digest, identity, version or modification time. |
| B66-04 and -05 | A recording fault took the name of a prior refusal, while cancellation, cleanup and CLI output lost recorded outcomes. One attempt-recording path carries the first known reason and registers outcomes as they become durable. It covers failures before publication, collision and interrupted-claim cleanup, and attempt reconciliation. This removes the per-call recording guards, separate abandonment wrapper, extra move-collision transition and manual outcome appends. The CLI prints each recorded target outcome as JSON even when the run ends nonzero. |
| B66-06 | A stopped retention read left prior credit standing, and duplicate provider names were called a mismatch. Retention enters its own durable read beside the background slot, retries the same observed result after a failed close, and settles reads still open at startup as given up. Ambiguous or incomplete metadata records a failed check. |
| B66-08 | The older oracles saw a downstream projection or final-name check even with the intended guard removed. The strengthened tests check publication proof at its owner and require failed partial verification to prevent the move. The separate final-name test still exercises the final bytes. |

A provider with no version or content digest can replace a same-size object without changing the metadata the terminal check sees. That exposure starts after content verification and lasts through the name-based unlink. Even a provider that reports versions can change a name between the terminal check and unlink when the adapter has no conditional deletion. The local check also relies on the exclusive-target rule for outside writers after the last stat.

## Evidence

Test launches used `nice -n 19` with at most two running at once. The private mount gave the fixtures short paths for native Unix sockets and kept their files inside this worktree.

- F151 reproduction ran five log/start probes and ten archive/reply probes. Both groups matched the reported faults or, for B66-08, the stronger controls. The reviewed logs are `p70r-baseline-log.txt` and `p70r-baseline-archive.txt`.
- All 16 `p70r_` mutants and both older mutants were rejected at their named boundaries. The reviewed index is `p70r-mutant-index.txt`. The older oracles now observe the partial move and the publication proof directly. The anchor check covered 827 affected or P70/P70R definitions and found zero newly invalid anchors or sources. The registry also contains inherited invalid definitions outside P70/P70R.
- The first whole backup run exposed stale reply assertions, adapter doubles and a native observer failure. The follow-up regression set passed all 163 tests. The final whole run passed all 329 tests across the eight `test_backup*` modules, including the native observer and the new mixed-preflight witness. The logs are `p70r-backup-modules.txt`, `p70r-regressions-final.txt` and `p70r-backup-final.txt`.
- Six F151 native controls reproduced the observer and scratch-restore checkpoint failures and the T84/V16 custody failures seen under a symlink-based fixture path. The final native runs use a private mount backed by the worktree's scratch directory. The baseline log is `p70r-f151-native-controls.txt`.
- Both W52 fixtures reject `opening.span_plan` during their catalogue census on F151 as well as on P70R. That evidence stops before the product assertion. The F151 control log is `p70r-f151-w52.txt`.
- All 93 tests in `test_replica` passed, including native Unix log-copy sockets, T84/V16 custody and the revised B66 witnesses. The module loaded before the final mixed-preflight change, which the final backup run covers. The V16 timer used its default short window. The log is `p70r-replica-final.txt`.
- All 71 tests in the final runs of `test_recovery_log` and `test_logged` passed. The log is `p70r-log-final.txt`.
- All 70 tests in `test_restore_assembly` passed, including physical cuts, scratch restore, interrupted log-copy acknowledgments and restored serving gates. The fixture sentinel reported zero real-host probes and the W-4 scan found zero lines holding payload. The log is `p70r-restore-final.txt`.
- All 32 `test_serving_exclusion_db` tests and the mixed-preflight regression passed. The non-load `test_increment16c8c_db` selection passed 67 of 71 tests. The four failures reproduced on F151. Two W52 cases stopped at the catalogue census. One X21 sweep found no native overflow, and the other got a void session grant before the page assertion. Both X21 cases also passed in the earlier mounted P70R run. The final selection excludes `PurgeWorkload`, `SweepWindows` and `PilotYear`. I stopped the earlier run after scaled X6 and during scaled T97. T159 used the default 240-record prefix. The logs are `p70r-serving-8c-final.txt` and `p70r-f151-x21.txt`.

Product Python changes total **+200 lines**, with 452 added and 252 removed. The command documentation adds two lines.

## Realized results and null envelope

I produced, ran and inspected synthetic PostgreSQL, filesystem, provider, wire and mutation results. I treated changes to acknowledged entries, custody, serving rights, removal eligibility and reported outcomes as material. The findings are the reproduced B66 cases, the suite failures and controls above, and two draft regressions. Status could block behind its own in-flight append, and a clean pending secondary prefix could be misclassified as lost. The status path now samples without the writer lock and latches damage only for loss of an acknowledged prefix or proved corruption. No agents were delegated. Live providers, production archives, real key custody, host qualification, the full suite and the 16c8c load group are outside this evidence. The brief assigns B66-07's early dispatch gate and B66-09 to P65B and P66R.

I evaluated eight product states in this turn. The lineage is F151, a log-only draft, the first combined repair, the draft with the lock-free status check, the mutation parent with the background-read backoff correction, the state with a fresh metadata check after a mismatching remote stream, the pending-prefix correction, and the final state that carries target preflight reasons through a later build failure. I ran 18 single-fault derivatives of the last four states. I selected the repairs by the accepted contract and the observed boundary failures. No scientific analysis, retrieval model, parameter sweep or held-out data entered the decision. This count begins with the supplied F151 state. It covers the selection within this repair.

I searched the local D1 1.22 §11 and F-46/F-53 records and D2 1.18 §§3.3–3.5, 9.4 and 10.8 through W22 revision 2, W26, B62, semantic history and D-208/D-209/D-214/D-220. Claude's marker wording F-W26-01 remains with D1. D-209 and D-214 dispose of the Claude/Sol waiting-span and Sol hidden-coverage findings. Astra's F-D122-01 and F-D207-R3-01 wording debts remain open. D-208 records Astra's SC-D205-R3-01 as answered subject to its existing study obligations. B62 carries F-A20-23 for repeated offers. W22 records P24's answer to P14's D1 F-46.2 preview objection and leaves the Amendment 6 single-span limit and Claude's F-FS7-04 T145 sizing concern open. I found no new tension against accepted D1 or D2. Hosted issues, private deliberations and unexported studies were outside reach.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `b21e72c5adadc5317f54f08ed071a2c855868fc333f0b75049964daed50c3373` |
| `src/upms/archive_looks.py` | `70ee44e7096c0c51a0874e1b9472c180f31a88a82617455cb3aff13b40cd3023` |
| `src/upms/archive_ops.py` | `0144f942d183879cf071e3074b4c880649564417f87a2668234bd16abc3aafe2` |
| `src/upms/backup.py` | `82b806d8904dd167be16a155b5e4715ad3ae47667ac11e33e7d3b76d81baa776` |
| `src/upms/backup_worker.py` | `571a28c3cec8026320ff3a9c0c20bfbae89214a062e6aa148b798ec389d40fb3` |
| `src/upms/cli.py` | `9a47502a9b66b467c205f2332581518b317dacd517e67fb5f63ef70357f7fdef` |
| `src/upms/daemon.py` | `5d80fe300ecef4a9daed31475ab257bf2576b6d888e111843f743631ad3017e2` |
| `src/upms/logged.py` | `3b2170974d4a6edb8b82832a8750ef0247532e1f8a2710311fe6ae608f875eeb` |
| `src/upms/recovery_log.py` | `b052a0a06bfc155cf254f11249038fc2a11ca479832afae51f428467da182b0a` |
| `src/upms/replica.py` | `d3e602ff030ebb093a79b82e8791155e121e7162dfd78e40c00b38b7bd66af28` |
| `src/upms/replica_log.py` | `3852e1a450aae31fc38f8572c27476270ad456d95e79129e988a9b7dbf669a4b` |
| `tests/review_mutants.py` | `3c92a9735bceea7230994fa97519d175c27d017dc4ca6fab731a995bb47898d3` |
| `tests/test_backup.py` | `7c7e5ae4ebcefd0bb251b2d5052e275c09862c2eaa5488c912b8f4a0fa0752ef` |
| `tests/test_backup_p51.py` | `dc7d44858904237db91c1eda1a648cbe6fd250babc60093bea4265d6135022a7` |
| `tests/test_backup_p51_policy.py` | `b67f498786cd0262573cb2a4a3f99d11a04d0d311016a3ad406235e1aee9b01c` |
| `tests/test_backup_p51t.py` | `bdd797207ee333bb88268e1f5ff5dc252bab206ff9fb35231e6052217f35f1c0` |
| `tests/test_logged.py` | `36c418586faa174ef98483a101f2dd4e1a3d819fbcf134b507bbdb998c9207f9` |
| `tests/test_recovery_log.py` | `563f0c87ad84085ea88dc530c77b8e5c3e0aa62bb617be5c67639d994e5b3937` |
| `tests/test_replica.py` | `0f7e697ec1a2e67dec6343b8414cfb2bcaf47ce758dcd85ecf09448605859614` |
