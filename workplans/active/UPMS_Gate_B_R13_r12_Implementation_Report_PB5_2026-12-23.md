# UPMS Gate B R13 r12 · Part B round 5

23 December 2026 · SSDP 7.2.1 · Codex author fixture evidence for T14. The owner binds r12 at `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` and capacity r6 at `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b`. I applied r12 §§5, 14, 15 and 17, carried r2 §11, and applied capacity r6 line 238 to both sampled WAL limits. The disposition agrees with those rules. [R13 ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) · [PB4 review](UPMS_Gate_B_R13_r12_PB4_Claude_Review_2026-12-23.md) · [Disposition](UPMS_Gate_B_R13_r12_PB4_Review_Disposition_2026-12-23.md)

| Finding | Change and witness |
|---|---|
| F-PB4-01 | Quota wins across the exception chain and trusted diagnostic streams. PostgreSQL space errors and short writes without contemporaneous proof record a qualification failure for the cluster’s lines together when the line is unknown. The verifier stage test changes its scope from full to available during the stop and asserts that the classifier never reads either view. The enrolled direct-write control injects `ENOSPC` with passing scope and physical demand checks and gets `write_fault`. Selection extraction retains its charged file until that proof runs. |
| F-PB4-02 | A status-file primary admits its paired `DETAIL` from the same server log prefix or SQL diagnostic. The pinned-server probe found `XX000` for injected quota, `53100` for disk full and relation short writes, and `53100` for the checkpointer’s short status write. Quota on the status file used `XX000`. Both status failures gave the requesting client `XX000`, “checkpoint request failed”. The verifier stage and postmaster drain tests replay those fields and text. The verbose and default probes are in `pb5-pg-signals.log` and `pb5-pg-default.log`. |
| F-PB4-03 | Public `test_restore` checks its address under the anchor phase. The enrolled test changes each socket directory and separately changes the child at connect. It asserts stop before append and refusal after the mode is restored. Its timeout control leaves the ledger alone. The stop-sample mismatch with that same timeout writes the mismatch. The public validation and selection paths already check their folders inside the phase or helper recording path. |
| F-PB4-04 | An admitted anchor WAL crossing and a full-budget stop-tail crossing each record a qualification failure on line 107. The native sampled-WAL case and the exact-limit stop controls assert the row after stop evidence. An unproved stop as the first classifiable fault records a qualification failure for the cluster’s lines together. |
| F-PB4-05 | The twelve guard edits are replayed below. The late capacity look and its scope reassignment have no remaining route. The scope guards now bind the attribution at the direct fault and ledger request. |
| F-PB4-06 | Socket and socket-lock diagnostics go to `scope-sockets` (line 114). The drain witness checks the request subject. |
| F-PB4-07 | The first fault keeps the row and the hold. Later WAL, failed-stop and quota evidence adds a note. The enrolled stop tests and the second wire request assert one row and unchanged owner and policy records. |
| F-PB4-08 | The server parser reads prefixed primary and paired status detail fields. The restore parser reads the first framed error line from the start of stderr. The real restore check rejects a constraint after a passing control, with a stored newline that produces a fake bare `ERROR` in restore stderr and an indented line in the server log. It yields no space signal. |
| F-PB4-09 | Framed `LOG` diagnostics with a terminal system error join classification when a failure is handled. The pinned server emitted the statistics rename quota at `LOG` and exited zero. A message on an otherwise successful route or shutdown alone still has no fault-record trigger. |

I chose Linux `EDQUOT` and `ENOSPC` for our calls, PostgreSQL `53100` as a space signal, terminal C-locale system text, and a short-write suffix where text carries the only indication. I dropped the action-by-action message list, searches of restore continuation text, and the classifier’s post-stop quota-capacity read. The positive direct-write proof uses existing fit checks for the bounded operation while its residue is still charged. A PostgreSQL space signal alone supplies no such proof.

**T14.** The enrolled fixture evidence covers the four r2 §11 classes, the WAL line, the fence, client drain and stopped control. Part B remains unbound and goes to independent review.

**Limits.** F-PB2-08 still owes the installed join of mounted geometry to the storage record. F-PB3-06 still requires the model attempt number, reconciliation of a pending phase intent followed by a fault row (`phase_intent_prefix_unproved`), and space for the row in the READER ledger reserve. T15 remains held and owns ext4 quota enforcement, cross-scope isolation and crash durability. Quota hits here are imitated. There is no product caller to record faults during an initializer or postmaster start. Each attempt gets one row. The LOG-only gap is above. Installed `anchor-init`, `verify-init`, setup, open, teardown and restore, the B1 hold, `verify-restore`, READER, lines 112–113, scratch control and registration, spool and diag, line 115 co-residence, non-discriminating views and markerless same-boot readiness resumption stay held. The held verifier restore owns its future WAL sampling cadence.

## Runs and edits

The runners used the supplied programs and models, `nice -n 19`, at most six test processes, and Unix sockets throughout the native evidence. Module lists and runner choices are in `pb5-module-runs.log`.

| Complete run | Ran | Skipped | Result | Log |
|---|---:|---:|---|---|
| B-3 glue | 141 | 0 | OK | `pb5-final-glue-confirm.log` |
| T14 native, standalone | 1 | 0 | OK | `pb5-native-1.log` |
| T14 native, standalone | 1 | 0 | OK | `pb5-native-2.log` |
| B-3 capacity, recovery and enrolled integration | 89 | 0 | OK | `pb5-final-gateb-entry.log` |
| Upgrade and routing | 124 | 0 | OK | `pb5-final-gateb-routing.log` |
| Backup and archive operations | 146 | 0 | OK | `pb5-final-backup-archive.log` |
| Replica and both restore modules | 147 | 0 | OK | `pb5-final-restore-replica.log` |
| Image and source | 62 | 0 | OK | `pb5-final-image-source.log` |
| Credentials, deletion, keys and migration neighbors | 123 | 0 | OK | `pb5-final-neighbors.log` |
| Upgrade matrix, serving exclusion and index | 63 | 0 | OK | `pb5-final-adjacent.log` |
| Increment group A | 146 | 1 | 1 error | `pb5-final-increments-a.log` |
| Fresh round-2 standby module | 8 | 0 | OK | `pb5-final-round2-retry.log` |
| Increment group B | 148 | 0 | OK | `pb5-final-increments-b.log` |
| Increment group C | 140 | 1 | 6 failed subtests | `pb5-final-increments-c.log` |
| Retrieval class, untraced | 46 | 0 | OK | `pb5-retrieval-class.log` |
| Six retrieval cases, untraced | 6 | 0 | OK | `pb5-final-retrieval-retry.log` |
| Same six retrieval cases, traced | 6 | 0 | OK | `pb5-retrieval-trace-control.log` |
| Exact-tier rebuild, traced | 1 | 0 | OK | `pb5-final-tier.log` |

The earlier archive sweep passed 293 with zero skips. I edited the runner during the earlier archive and group C runs, which broke the shell’s exit footer. Both unittest runs completed and wrote the fixture sentinel. The descriptor-alias Gate B sweep ran 144 with zero skips and had 9 failures and 22 errors, all in upgrade entry. The canonical-path rerun passed. The first neighbor sweep ran 133 with zero skips and had 3 failures and 9 errors after `pg_ctl stop` failed and catalog fixture cleanup could not run. The fresh image/source run passed with a longer fixture wait.

Increment A skipped the compatibility ABI subcase. Its standby was still syncing the copied data directory at 170 seconds and timed out at startup. The fresh round-2 module passed. Increment C skipped the second kernel UID case and had six failed subtests in one retrieval test. `get_context` and `get_overview` returned `index` where the test expected `excerpt`. The exact test passed in both targeted variants and in the full retrieval class. The broad-run cause remains open. The exact-tier rebuild passed with tracing and emitted neither of its previous refusal reasons.

The native T14 restore passed in two standalone runs and two full B-3 runs. Each run used a 44,005,910-byte tenant dump, checked 84,000 restored rows in the passing control and used actual PostgreSQL 16.15 Unix sockets. The injected quota and the sampled WAL crossing were separate negatives. The blocked socket witness count was zero.

All twelve PB4 guard edits failed their assertions in isolated copies. Six distinct passing controls cover the final edits. There were 16 edit runs and nine control runs, with zero skips. The summaries are `pb5-mut-fast.log`, `pb5-mut-bindings.log`, `pb5-mut-final-stop.log` and `pb5-mut-final-enrollment.log`. Individual logs use `pb5-mut-<id>.log` and `pb5-mut-control-<id>.log`.

| Edits | Passing control and failing assertion |
|---|---|
| m05, m07, m08 | A healthy connect in a cluster phase. The changed socket is held until the caller records it, and the phase marker clears. |
| m26, m12 | A stage failure with a live postmaster remains unclassified. An unknown death is stopped and drained, then its newly read quota is recorded on the socket scope. |
| m10, m22 | A passing selection phase. The failing write retains its named scope through the ledger request. |
| m20 | A successful selection allocation. Its sibling’s verified preflight mismatch records the sibling scope. |
| m09, m15 | A valid scoped wire request writes one row. A second request and an unscoped quota request are refused. |
| n06, m23 | A valid owner and active enrollment append. Changing either the instance or the enrollment status prevents the append. |

**Material findings and null envelope.** The nine findings above and the test-run exceptions are the material findings. I launched no agents. This work produced fixture gate evidence. I examined the PostgreSQL diagnostics, paths to the enrolled ledger, precedence and scope, stop and drain, hold and binding, the native restores, and the affected regressions. I counted a finding as material when it changed a refusal, its first evidence, attribution or a required guard. The installed paths, real mounts, project quotas, crash recovery, live trust and key custody, other acceptance rows and actual owner acceptance are outside this evidence.

**Variants and lineage.** I read the PB4 baseline and ran three PB5 product versions. The first replaced message enumeration and added stop handling. The second corrected the WAL row encoding and kept the public address failure inside the handler. The final version tightened cause precedence and the synchronous scope proof. Selection required the T14 controls, exact ledger subjects, the mutation witnesses and the native restore. Native fixtures went from a small dump to a repeated large keyed dump, which refused, then to separate tenant and canonical dumps with a large tenant cut and a row-count check. The final controls separated the verifier death and late diagnostic and used a legal terminal enrollment. Diagnostic probes used verbose and default PostgreSQL log layouts. Regression reruns used fresh fixtures, canonical paths where required, and the recorded timeout and tracing variants. No held-out data applies.

## Changed files

All 14 owner-tool pins matched. The changed files fall outside those pins. See `pb5-pin-check.log`.

| File | PB4 SHA-256 | PB5 SHA-256 |
|---|---|---|
| `src/upms/archive.py` | `dff075942e4a43c05be26014373758465db58241c1690c2d49a0970850e27979` | `69669d73552a949c1b39dcbe89f1e9aadbef11100d055453355fe30515cdcb04` |
| `src/upms/gateb_b3_capacity.py` | `c7e5eb299fefe4641eae6489e57da93958461f418d5d92fe03348c683d781649` | `8ff36d0f074e9e81cd124d22b6f4ad25ca82e59c311309e712752bdad30762c1` |
| `src/upms/gateb_b3_helper.py` | `4e22027e268b06a1afd0a0b099be1bf668e411a3015d732af055e60a892e4031` | `eea11e2f1da1191b30f40c1fb8a541ef06970dff504897a271cda8ec2f048aa6` |
| `src/upms/gateb_b3_workload.py` | `995157a097b537441d5fefb40e9c1cdc2fc6e082214c4811e4518dbb5f7552d4` | `8725b69ce9418ee0d2104fdd054907febb1f5bb07bcaf301bc13237e7af8ee95` |
| `tests/test_gateb_b3_capacity.py` | `34b8fdd1548cbf7e016c89796174a7173f7628d0dd37a115165a6fbb4df1c2e0` | `9fcfdc29da4b5f00d5ecd0a77fb942962d6dd1c7f65378732f74a85e58672c46` |
| `tests/test_gateb_b3_glue.py` | `d2dde0bb14785f9ad3c98a53c9538dff156061fc9820186513711ee3e26dcff0` | `9af68d45ed617e8d76b516d040ab0fa08a25dda3451b404833087f7fb098a0be` |
