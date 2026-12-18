# UPMS Gate B: owner tool r6 and B-4 routing r2, Claude cross-family review

**Date** 18 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another `protocol_version`) · **Reviewer** Claude agent (cross-family) · **Author under review** GPT-6.2 Sol (Codex)
**Base** `65f18c48ec32b30a608d11c83c897def58cd2562`. The candidate is the uncommitted working tree of the worktree `R/.dev/wt16m` (branch `upms-increment-16c-merged`). R is the repository root. Paths below without a prefix are relative to that worktree.

## Bound inputs

Every hash was computed by me from the files as they stood during this review. All delivered-file hashes match the two reports.

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_r6_2026-12-18.md` | `db3a5dcdee87d45f8f22e1e4f6187977e0975cd290faf4e502b46144265c0315` |
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_r2_2026-12-18.md` | `9ad0d7507c90c074eefaa3a1db696461c769b495c81cbd491a0221eee9b60048` |
| `R/.dev/runs/s16cb4b/brief.md` (Codex brief) | `8539e6dbc3fca10088f40da6f9e5a75e3139c6451637a6aa3b623a0950802c16` |
| `ops-draft/upms-luks.sh` (owner tool r6) | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `tests/test_gateb_owner.py` | `9cf0da0fd3b9090f0c0230e834d922acad03ab65e49188a61fa7ca33d23815cc` |
| `src/upms/gateb_recovery.py` (one-line Part 0 change) | `7d66b1d1bc0d64768fc912169863ab6ad000bd87358fd4edd2e888e56e2dff5f` |
| `src/upms/gateb_entry.py` (new) | `518dff16ba7e7a085a7ca736fe45d9a0ba106f6213c9d934057322dc037d5171` |
| `src/upms/archive_ops.py` | `db17cd71304675e19117650521ea64c0613043f47d37694f61834ce85c56e248` |
| `src/upms/backup.py` | `51e7c04cb660873e07096542de76fe21ab651c892ec30882c20bea68a5c32e8b` |
| `src/upms/backup_worker.py` | `fb00988d9025d7ecc6d72528276d79412aa1bc3fd4a0fe52a0bfafa429b373f9` |
| `src/upms/cli.py` | `d66263c287dc3d2cb2d9deb016e16783c24dcdbc9b4ee989352537181b335086` |
| `src/upms/daemon.py` | `fbb2007898761af35f1d6daa57ccb12c6a1035bba545427c46aee8024a398dec` |
| `src/upms/deletion.py` | `a244bc554c65ad7901ac2db2af666fd3c9fa2e3fd96c31fae66d78e6e5033c03` |
| `src/upms/keys.py` | `086289ea372c4a6aadafeb03785ee1596047030213eed7dbcb67f50451842a62` |
| `src/upms/physical_restore.py` | `78494921d08e06bed352eb0b99ba682a32803b48ea88b6433c6510f9c20bee71` |
| `src/upms/purge.py` | `e7e5fe892a38aeea81e1c409634a2f155fc38cf808a7056cf70088b96821da13` |
| `src/upms/replica_backup.py` | `d193443a807c6da61036a6dd7fc5274dcdac441cc3e096a0e85e48f3e665e2e9` |
| `src/upms/restore_command.py` | `e88dc9b2cb0ccf9b1d044dbd8a27b24bc4cc9c32772561196b68971a341c8b7b` |
| `src/upms/upgrade.py` | `62eecdcb2698e71bc54daab2c050e30cc5a75de5259d9af9c990ef6a532f666f` |
| `src/upms/upgrade_capture.py` | `2bbd9dadb3ca74f121a333e23770671798ac4079e55e05857704b1c37ac79b0c` |
| `src/upms/worker.py` | `d37bf10d18ab8512c11c7caa4a8be8ae634be26d7a948cc880f18d75c3e756e6` |
| `tests/test_gateb_routing.py` | `00d4334ed2c6ae0fd3d8b17ae8852255884903fc5159a4e4efa7b358e41d0c64` |
| `tests/test_restore_assembly.py` | `14dd8999f135d963a0176dc7d90e69ede070e92b0423be98e637706ad4cb76a7` |
| Frozen, unchanged against base: `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| Frozen, unchanged: `src/upms/gateb_adapter.py` | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| Frozen, unchanged: `src/upms/gateb_host.py` | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| Frozen, unchanged: `src/upms/gateb_nonce.py` | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` |
| Model, unchanged: `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| Model tests, unchanged: `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0b_R5_and_B2_R3_Claude_Review_2026-12-18.md` | `b7ccbd58db950cd74674d7c684acd9ea26e283d4b1768e8e2da1bf667192da12` |
| `workplans/active/UPMS_Gate_B_B2_R2_and_B4_Claude_Review_2026-12-18.md` | `4d210eb77984a75680b7ff7b553fd19e45d55e1a1c89273631f7cdc19b3ba1e7` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md` | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md` | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |

---

## Verdicts

| Subject | Verdict |
|---|---|
| **Owner tool r6 (Part 0)** | **PASS.** F-1 to F-4 and the notes are done. I re-ran 11 single-guard mutants against the new tests; all 11 were killed, including X3, X4, X8, X14, the two F-2 guards, F-4 and the real `fchown` (X13). One extra mutant of my own (the N-3 wrap in `check_setup_roots`) survived, because an earlier wrap in `observe_directory` refuses first. That is redundancy, not a gap. The only B-2 edit is the `pins` accessor swap. |
| **B-4 r2 (routing)** | **PASS with repairs** for the delivered routing and placements. Gate placement is broad and mostly well tested. 12 of my 15 B-4 mutants were killed. Two Major findings need repair: F-1 (enrolled ordinary admission cannot succeed after daemon startup) and F-2 (the daemon holds the S lifecycle lock for its whole life, also on unenrolled hosts). |
| **B-4 exit** | **Not met.** F-1 makes the "admits as classified" half of the exit unreachable for every enrolled ordinary entry after startup: E05 dispatch, hello and watchdog, E07, E20–E22 and E27–E33. It also leaves M's E23 oracle ("ordinary admission is verified held after each") unable to tell a phase hold from a permanent namespace hold. F-2 changes non-Gate-B behavior. Both must close, then a diff check and rerun are enough. |

## SERIOUS CHALLENGE judgment

**No SERIOUS CHALLENGE.** I judged each of Codex's three gaps.

### Gap 1: post-startup namespace exclusion

**Real. I reproduced it.** It is a local D4 defect that can be fixed inside current authority. **It blocks the B-4 exit.**

**Reproduction.** I wrote a scratch test that subclasses `ProductionRouting`, with an enrolled ledger, an active line and the switch enabled.
- With `.cutover` and `.lease` both held, `route(...).ordinary(IN_PROCESS)` admits. This is the E02 shape.
- With only the lease held, which is what `daemon.main` keeps after startup (`daemon.py:2602–2615`), `admit(cfg)` holds `recovery_copy_namespace_exclusion_unproved`. Every later daemon entry calls `admit` this way.
- The daemon then cannot serve on an enrolled host:
  - `restore_opened` and `start_workers` are guarded (`daemon.py:2083, 2089`);
  - `hello` and `dispatch` refuse (`daemon.py:503, 1998`);
  - the watchdog treats the refusal as `schema_unsupported`, breaks, and exits with `FENCED_EXIT` (`daemon.py:2069–2079`).
- A separate CLI process can never present the daemon's lease. So its caller-side gate (`cli.py:667`) always holds on an enrolled target, even for RPC-only commands such as `status`.

**The bound texts do not conflict.**
- D3 r4 (E05, E07, E20) requires ordinary admission "under exclusion" at each use.
- R13 r6 line 161 requires B-2 residue observations to be fed to the adapter.
- Producer contracts r4 §"Copy discovery" requires enumeration "under namespace exclusion".
- D6 r2's endpoint row fixes only the order: `.cutover` precedes `.lease`.
- None of these defines namespace exclusion as "the caller holds both endpoint locks". That definition is B-2's D4 choice (`gateb_recovery.py:110–127`, used by both `observe_inventory` and `NoncePublisher._pins`).

The architecture (0.42, D3 r4) is therefore coherent, and no model change is needed. The defect is in B-4's composition. A serving daemon *can* hold both tokens: it already takes both at startup, in the D6 order. But it releases `.cutover` before serving and does not pass its tokens to later admissions.

**Recommended resolution (A): B-4 only, no B-2 or text change.** On the *enrolled* branch of `daemon.main`, keep the `.cutover` acquisition for the daemon's serving life, together with the lease it already keeps.
- This keeps the D6 order: `.cutover` is taken before `.lease`, as now.
- The `Daemon` keeps both acquisition objects, and every in-daemon admission passes those same objects as `endpoint_locks`. That covers dispatch, hello, the watchdog, `start_workers`, `restore_opened`, maintenance loops, archive and key paths.
- Do not open new descriptors per call: `flock` is per open file description, so concurrent threads would refuse each other. Sharing the objects works. Reproduced: 4 threads each made 3 route-plus-`ordinary` admissions with the shared `(cutover, lease)`, and all 12 admitted.
- On an enrolled target this changes nothing else that is reachable:
  - every other `.cutover` user there (E08/E09 restore, E11 test restore, E23–E25 upgrade, the `restore_prepare_live` RPC) is already refused by its own gate or needs a stopped source;
  - a concurrent cutover attempt simply refuses `instance_running` (reproduced);
  - the unenrolled and legacy branch keeps releasing `.cutover` after startup, so test restore beside a legacy daemon is unchanged.

Completing (A) also needs these changes:
- RPC-only CLI commands drop the caller-side ordinary admission at `cli.py:667`. Per the SC-2 judgment, the receiving daemon's dispatch gate is authoritative for socket-only effects. A classification-only refusal for a closed switch may stay if wanted.
- Direct-acting separate processes (upgrade, restore parent and child, init) take `.cutover` then `.lease` non-blocking, as upgrade already does, and refuse `instance_running` while an enrolled daemon serves.
- Add enrolled positives for E05 dispatch, the E07 lane and E20 `start_workers` with the daemon's tokens. Add a negative that tokens the caller does not hold are refused.
- Record in the B-4 report, and as a one-line D6 note at its next revision: "an enrolled serving daemon holds `.cutover` and `.lease` for its serving life."

**Fallback resolution (B), only if the owner or integrator rejects (A).** Define a read-only observation form of namespace exclusion: the S lifecycle acquisition plus the exclusive endpoint `.lease`.
- It rests on a D6/R13 erratum stating the invariant: every recovery-copy or nonce mutator on an enrolled target holds both endpoint locks at its effect, and every cutover-only prefix is gated before its first effect.
- It needs a B-2 revision that adds a lease-only observation path for `observe_inventory` and `NoncePublisher.observed_inputs`, keeping two tokens for effects. That touches a frozen B-2 file and must be authorized.
- (B) is larger than (A) and buys only test restore and restore beside an enrolled serving daemon, which are refused anyway.

**Alternatives I rejected.**
- Re-taking `.cutover` non-blocking on each admission while the lease is held. It works in isolation (reproduced). But it inverts the D6 order, makes the daemon's threads refuse each other, and makes test restore, restore and upgrade refuse spuriously whenever an admission is in flight (reproduced: a concurrent cutover holder makes the retake fail `instance_running`).
- Holding `.cutover` for the daemon's lifetime on *every* host. That breaks E09 restore-of-running and test restore beside a legacy serving daemon. (A) confines the hold to the enrolled branch, where those entries are refused anyway.

**Why it blocks the exit.** The B-4 row in candidate 14 requires "Every entry refuses or admits as classified… with enrollment-dependent classifications at classifier credit". After startup no enrolled ordinary entry can admit, so the positive half of that evidence is missing for most of the matrix. M's E23 and W12 settled-prepared oracles also need a working ordinary positive to be discriminating.

### Gap 2: E23 refusal and the PGDATA-to-live binding

Local, with one part to be routed more precisely.
- **E23 refusal-only is the authorized branch.** The brief allowed it when the producer is not cheap. `upgrade()` on an enrolled target runs only `reconcile()` (no effect) and then `begin(PREPARE)`, which refuses `current_proof_required`, mapped to `stopped_source_unproved`. No `pg_ctl` or `pg_controldata` is called (R21 and R32; my B-4 runs agree).
- **The PGDATA-to-live binding is wider than E23.**
  - `_Entry._observed` (`gateb_entry.py:222–223`) refuses every enrolled ordinary admission unless `samestat(cfg.pg_data, live pin)`.
  - The shipped config derives `pg_data` as `data_dir/pg` (`config.py:134`), and no bound text says how `data_dir` relates to the owner's `live` role.
  - So this is a D4 deployment-layout gap for *all* enrolled ordinary entries, not only E23.
- **Disposition.** Not a B-4 exit blocker: classifier credit with a supplied binding is allowed. It must be closed before M, which composes real entries over a real config. Name it as an M predecessor, not "with the producer".
- **Test gap.** The binding check has no killing test: my mutant B5, which deletes it, survives the whole routing module. See F-6.

### Gap 3: readiness-absent §B7.2 projection

Local, and deferred correctly in stage terms, but the deferral must be named.
- D3 r4 (last row) places the supplied record at E.b and the genuine trajectory at L4. It is not a B-4 exit row.
- The cause is in B-4's own composition: `route._classify` and `_Entry._bind` require `readiness == current` (`gateb_entry.py:77–81, 105, 132`), so no production entry reaches the frozen adapter's readiness-absent branch.
- E.b's "installed resumed controls" will need that path. So the B-4 report must name it as an **E.b predecessor**, owned by a B-4 revision or by B-5a, rather than "D4". It is cheapest to fix together with F-1, since both touch `_Entry`.

---

## Findings

### Major

| ID | Where | Finding | Required fix |
|---|---|---|---|
| **F-1** | `src/upms/gateb_entry.py:211–226`; `src/upms/daemon.py:2602–2615, 1998, 503, 2069–2079, 2083–2091`; `src/upms/cli.py:667`; B-2 `src/upms/gateb_recovery.py:110–127` (context only) | After the startup window, no enrolled ordinary admission can succeed (reproduced). The daemon refuses every RPC, `start_workers` and `restore_opened`, and the watchdog fences and exits. CLI client commands always refuse. This is the substance of Codex's possible SERIOUS CHALLENGE 1: a local D4 defect, not a challenge. | Apply resolution (A) above. On the enrolled branch the daemon keeps `.cutover` with the lease for its serving life and passes the same `(cutover, lease)` objects to every in-daemon admission. RPC-only CLI commands drop the caller-side admission. Direct-acting processes take both tokens non-blocking or refuse `instance_running`. Add enrolled positives for E05, E07 and E20 and a negative for tokens not held. Fall back to (B) only if (A) is rejected. |
| **F-2** | `src/upms/daemon.py:2602–2615` | `gateb_entry.route(...)` is entered into the `running` stack, so the S **shared lifecycle acquisition is held for the daemon's entire life**. This happens on every host where `run/upms-luks/lifecycle.lock` exists, including an *unenrolled* host where the route returns the legacy path. The owner tool takes `O` exclusive with a blocking `flock` (`upms-luks.sh:388`), so every owner action hangs while the daemon runs: open, policy, restore, teardown, AUTHORIZE/ACTIVATE. Reproduced: inside the patched `_run_instance` on an unenrolled host, a non-blocking `O` exclusive acquisition fails; outside the daemon it succeeds. Consequences: (a) a non-Gate-B behavior change; (b) on an enrolled host, owner-first policy invalidation (D1 r3 line 221: "withdraws readiness under exclusive exclusion") cannot run while S serves. D6 r2 asks S to hold the lifecycle acquisition "from measure through use", which per use is each admitted operation, not the process lifetime. | Release the startup route after the startup prefix: on the enrolled branch, after the attach admission or attach completes; on the legacy branch, immediately. Rely on per-use `admit` afterwards. Add a test that a non-blocking `O` exclusive acquisition succeeds while a legacy daemon is serving, and fails only while an admitted operation is in flight. |

### Minor

| ID | Where | Finding | Fix |
|---|---|---|---|
| F-3 | `src/upms/archive_ops.py:391–400` | `orderly_shutdown` is guarded as a whole. A refusal at shutdown therefore skips `closing.set()`, `cancelled.set()` and `transfer.abort()`, leaving an in-flight transfer running. Reproduced. The stop steps are not allocation use; only the final archive is a launch. | Leave the close, cancel and abort steps ungated. Put the LAUNCH gate inside `final_archive` before `writer.run()`. Test that a refused shutdown still aborts the transfer and sets `closing`. |
| F-4 | `src/upms/daemon.py:2133–2140` | `_monitor_disk` **returns** on the first admission refusal, so disk admission stops being refreshed for the rest of the process. Reproduced. The other loops log and retry. | Log and continue (or wait) like the other loops. Test that a refusal followed by an admission refreshes again. |
| F-5 | `src/upms/restore_command.py:751–754` | The prior review's F-2 placement in `_run_archive` (refuse before `_stop_live` on an enrolled host for a fresh target) has no killing test. Mutant B2 deletes it and survives the routing module and `RestoreLogic`. The primary E10 check in `_restore_work` is tested (B13, R08). By the cutover argument the `_run_archive` check is reachable only on a race. | Add a test that drives `_run_archive`'s busy branch with an absent `data_dir` on an enrolled host and asserts `_stop_live` is never called. Alternatively, delete the duplicate and say why it is unreachable. |
| F-6 | `src/upms/gateb_entry.py:222–223` | The PGDATA-to-live `samestat` binding has no killing test (mutant B5 survives). | Add a test where `pg_data` is on the instance filesystem but is a different role or directory than the live pin, and expect `target_allocation_unproved`. Route the layout rule as an M predecessor (gap 2). |
| F-7 | `src/upms/daemon.py:2624–2645` | `_enrolled_postmaster` decides IN_PROCESS versus LAUNCH at startup but is always patched in tests. Mutant B10 (`return True`) survives. | Unit-test it: absent file gives False; a stale PID, wrong socket line or wrong cwd refuses; a symlinked `postmaster.pid` refuses; a live matching fixture gives True. |
| F-8 | `src/upms/gateb_entry.py:183–190` | The retirement-request directory check (`protected_transaction_held_by_b0d` when a `.tsv` request exists) has no killing test. Mutant B11 survives. | Add a test that plants a `.tsv` request and expects the hold before any effect. |
| F-9 | B-4 report, Gaps 2 and 3 | The deferrals name "D4" rather than a stage. | Name PGDATA-to-live binding as an **M predecessor** and the readiness-absent §B7.2 composition as an **E.b predecessor**, each with its owning revision. |

### Notes

- **N-1 (lock order).** The daemon takes `.cutover`, then `.lease`, then the S lifecycle lock. Restore and upgrade take the lifecycle lock, then `.cutover`, then `.lease`.
  - This is deadlock-free today. Endpoint acquisitions are non-blocking, except the blocking lease after `_stop_live`, and S–S lifecycle holds never conflict.
  - R13 r6 line 162 asks for the composed order to be reviewed. Write one global order into D6 at its next revision.
- **N-2.** E11 test restore is routed as LAUNCH, where the D3 r4 row says "ordinary entry". LAUNCH is the conservative reading of 0.42 §B3.2's children rule, because the test restore starts a scratch PostgreSQL under `data_dir`. Record it in the routing table.
- **N-3.** Nested guards take a fresh lifecycle acquisition and readiness read for each level, for example `rotate_due` → `rotate` → `keys.*`. This is correct but repetitive. Consider passing the outer admission down.
- **N-4.** `cfg.objects` and other derived paths are not classified separately; only `data_dir` and `pg_data` are. A symlinked `objects` into the instance while `data_dir` sits elsewhere would take the legacy path. This is out-of-profile operator error. Optional: classify `cfg.objects` too.
- **N-5 (owner r6).**
  - Producer contracts r4 §1.1 says "setup-time persistent role inodes". The tool now also checks owner, group, mode and the ext4 inode generation. Say so in the next producer-contracts revision.
  - The generation check is skipped when setup recorded none (stub only, or older private state). A production setup always records it or refuses.
- **N-6 (owner r6).** My mutant O10, which reverts the new wrap in `check_setup_roots`, survives. `observe_directory` already turns the symlinked live role into the same `held:` reason first (my O10b, which reverts that wrap, is killed). Either keep both as defense in depth or drop one.

---

## Part 0 check (owner tool r6)

| Requirement | Done? | Evidence |
|---|---|---|
| F-1: killing tests for state, version, size, no-follow, link count and owner uid | Yes | `tests/test_gateb_owner.py:817–852` cover AUTHORIZE and ACTIVATE: CRC-valid state 6 with no PID file, version 1700 with a valid CRC, 4096 bytes, a hard link and a symlink. `:860–868` is a direct call with the wrong uid. My O1–O5 and O4 kill X3, X4, X7, X8 and X14. |
| F-2: role owner, group and mode at FIRST; inode generation | Yes | `upms-luks.sh:1820–1826`; setup records `setup_role_generations` (`:1543–1557`). My O6 and O7 are killed. TMPDIR here is ext4, so the generation test ran rather than skipped. |
| F-3: one helper for real `fchown` and the stub marker | Yes | `own_formatter_directory` (`:234–238`), called at `:1273`. My O9 (drop only the `fchown`) is killed by the mocked-syscall assertion. |
| F-4: instance `lost+found` stays root-owned | Yes | `test_W44a_instance_formatter_directory_stays_root_owned`. The rule now also requires gid 0 for instance. My O8 is killed. |
| N-3: held reason for symlinked live | Yes | Two wraps (`:1330–1335`, `:1808–1812`). See Note N-6. |
| `_pins` to `pins` accessor, the only B-2 edit | Yes | `gateb_recovery.py:126`. `git diff` shows no other change to any B-0b, B-1 or B-2 file apart from the owner tool and its test. |
| N-4 reservation-scope difference reported, no `/proc` scan | Yes | Report §Repairs; no `/proc` code was added. |

## B-4 scope check against the review's §2.4

| §2.4 item | Status |
|---|---|
| Shared composition: R13 reader under the S shared lifecycle lock, then classification, legacy path, host reader then adapter, refusal before first effect | Built in `gateb_entry.route/admit/guarded`. Defects F-1 and F-2. |
| E01–E09, E11–E18, E20–E22, E24–E34 routed | Placements present, and I found no ungated path to DB open, sweep, removal or credential use before admission. Spot-check mutants on startup, dispatch, worker job, scratch restore, cleanup and E10 idle were killed. Positives after startup are blocked by F-1. |
| E24 handles both `Reconciliation` and the legacy dictionary | Yes (`upgrade.py:495–499`; `test_E24_reconciliation_result_has_no_legacy_restart_prefix`). |
| E10, E19, E23 refusal only | E10: idle-path and idle-lease checks under cutover before sweep (B13 killed), plus a duplicate pre-`_stop_live` check (F-5). E19: parent `start` and direct child `main` with `require_existing` (B14 killed). E23: named refusal, no PostgreSQL child. |
| S ENROLL wiring | `upgrade.enroll` → `begin(ENROLL)` under both endpoint locks. The installed switch is checked before the pending line (`test_W10_…`). |
| Host reader at ordinary entry (W11, W20) | Production marker, mount and topology refusals by link (`test_W11_production…`, `test_W20_production…`). The healthy control reaches the adapter and then holds on F-1's namespace reason. |
| Review F-1 (test lock non-blocking in the cutover window) | Done (`restore_command.py:837–839`); my B3 is killed. The approved legacy change is that a second test restore now refuses `test_restore_running`. |
| Review F-2 (E10 refuses before `_stop_live`) | Done in `_restore_work` (tested). The duplicate in `_run_archive` is untested (F-5). |
| No change to frozen B-0b, B-1 or B-2 files beyond Part 0 | Confirmed by `git diff` against the base. |

---

## Evidence

**Environment.**
- Load average 2.1–5.2 on 32 cores; every run used `nice -n 19`.
- Python and PostgreSQL 16.15 from `R/.dev/env`.
- PostgreSQL sockets are blocked in this sandbox. `initdb` works, but socket-backed suites skip or fail identically on both trees. **Codex's PostgreSQL-backed HEAD comparison (526 vs 545 tests) was not reproduced.**
- Two runs I had started inside a shell call were killed when the call returned. I removed their two `$TMPDIR/upms-luks-test-*` leftovers (created 08:02). No `upmspg*` directory or PostgreSQL process remained.

| Run (from the worktree, `python -m tests`) | Result | Time |
|---|---|---|
| `tests.test_gateb_routing tests.test_gateb_lock tests.test_gateb_recovery tests.test_gateb_host tests.test_gateb_adapter tests.test_gateb_nonce tests.test_restore_assembly` | 218 run, OK, 25 skipped (the `restore_assembly` cases that need a real daemon and PostgreSQL sockets) | 40.0 s |
| `tests.test_gateb_owner` | 71 run, OK (includes the F-1 to F-4 tests; `initdb` fixtures ran) | 930.9 s |
| `tests.test_gateb_protocol` (model unchanged) | 55 run, OK | 2070.9 s |
| Scratch reproduction module `test_review_b4r2` (subclasses of `ProductionRouting`; 6 reproductions and 1 control, run alongside the inherited tests) | All passed. Confirmed: gap 1 (and the cutover-retake conflict), F-2 (with an outside-daemon control), F-3, F-4, the CLI client always holding, and resolution (A) with 4 threads × 3 admissions | 27.6 s, then 16.4 s for the (A) check |

The model and its tests are byte-identical to the base (hashes above; `git diff` is empty for both).

## Mutants

Each mutant was one change in a fresh scratch copy under `$TMPDIR`, run against the named tests. The copy was deleted after the run. Nothing in the worktree was edited.

| ID | Change | Tests | Result |
|---|---|---|---|
| O1 (X3) | Accept state 6 | `test_W10a_…refuse_unproved_stopped_scope` | Killed (3 failures) |
| O2 (X4) | Waive control and catalog version | same | Killed (3) |
| O3 (X8) | Waive `nlink == 1` | same | Killed (2) |
| O4 (X14) | Waive owner uid | `test_W10a_control_file_requires_service_uid` | Killed |
| O5 (X7) | Size `>= 296` | `test_W10a_…refuse_unproved_stopped_scope` | Killed (2) |
| O6 (F-2 mode) | Drop the owner, group and mode check | `test_W10a_role_mode_and_symlink…` | Killed (4) |
| O7 (F-2 generation) | Drop the generation compare | `test_W10a_role_generation_refuses_reused_inode` | Killed |
| O8 (F-4) | Drop the instance gid 0 rule | `test_W44a_instance_formatter_directory_stays_root_owned` | Killed (2) |
| O9 (X13 real) | Remove `os.fchown` from the helper | `test_W44a_setup_makes_formatter_directory_readable_by_service` | Killed |
| O10 (N-3) | Remove the `check_setup_roots` wrap | `test_W10a_role_mode_and_symlink…` | **Survived** (redundant; N-6) |
| O10b (N-3) | Remove the `observe_directory` wrap | same | Killed |
| B1 (≈R26) | Drop the installed-switch check in `route` | early-entry and RPC matrices | Killed (42) |
| B2 (F-5) | Remove the `_run_archive` pre-`_stop_live` check | all of `test_gateb_routing` plus `RestoreLogic` | **Survived** |
| B3 (≈R30) | Blocking test lock in the cutover window | `RestoreLogic.test_second_test_restore…` | Killed |
| B4 | Drop device classification (slot check only) | `test_W12_paths_on_same_filesystem…` | Killed |
| B5 (F-6) | Drop the `pg_data`/live `samestat` | all of `test_gateb_routing` | **Survived** |
| B6 (≈R34) | Drop per-job admission in the worker lane | `test_W12_E07_queued…` | Killed |
| B7 (≈R03) | Drop dispatch admission | RPC matrix | Killed (17) |
| B8 (≈R06) | Scratch admission after `_test_work` | routing plus `RestoreLogic` | Killed |
| B9 (≈R27) | Drop the surviving-ledger check | `test_missing_owner_line…` | Killed |
| B10 (F-7) | `_enrolled_postmaster` returns True | all of `test_gateb_routing` | **Survived** |
| B11 (F-8) | Ignore retirement-request files | all of `test_gateb_routing` | **Survived** |
| B12 (≈R37) | Drop the `_remove_stage` guard | `test_W12_E12_cleanup…` | Killed |
| B13 (≈R08) | Drop the E10 idle-path check | `test_W12_E10_busy…` | Killed |
| B14 | Drop `require_existing` for the E19 child | `test_W12_E19_direct_transfer…` | Killed |
| B15 (≈R01) | Startup sweep before the route | `test_W12_E01_E04_startup…` | Killed |

**Totals.**
- Owner: 11 of 12 killed. The survivor is redundant.
- B-4: 11 of 15 killed. The four survivors are F-5 to F-8.
- Codex's claimed kills that I spot-checked by equivalent mutants all held: X3, X4, X7, X8, X14, F2-mode, F2-generation, X13-real, X10, R01, R03, R06, R08, R26, R27, R30, R34 and R37. I did not re-run Codex's other 27 B-4 mutants.

---

## Required statements

**1. Material findings, including from any tools or agents launched.**
- No SERIOUS CHALLENGE. Gap 1 is real and local, and blocks the B-4 exit. Gaps 2 and 3 are local; they must be named as M and E.b predecessors.
- Major findings:
  - F-1: no enrolled ordinary admission after startup;
  - F-2: daemon-lifetime S lifecycle hold starves the owner, including on unenrolled hosts.
- Minor findings F-3 to F-9; Notes N-1 to N-6.
- Owner r6 is PASS.
- I launched no agents. The tools were the shell, Python, the repository test runner and scratch copies.

**2. Realized results or gate evidence: yes.** I ran and reviewed realized test and mutation results. This is inspection-ready review evidence for the B-4 exit decision, not gate evidence.
- **Examined:**
  - both reports;
  - the full diff of the 19 changed files and the new `gateb_entry.py`;
  - the B-1 adapter's `ordinary`, `plan` and snapshot;
  - B-2's `_checked_namespace`, `observe_inventory` and `NoncePublisher`;
  - the prior two reviews' requirement sections;
  - candidate 14's B-4, M and E rows;
  - D3 r4's entry and resumed rows;
  - D6 r2's endpoint and lifecycle rows;
  - R13 r6 lines 160–166 and 179;
  - producer contracts r4 §1.1 and §"Copy discovery";
  - D1 r3 PREPARE and owner-first policy.
- **Not examined:**
  - PostgreSQL-backed suites (sandbox socket block), so Codex's HEAD-versus-candidate regression table is unverified by me;
  - the full D4 r3 witness table and D5 r2;
  - Codex's remaining 27 B-4 mutants;
  - real hosts, reboot, power loss, enrolled M fixtures and performance;
  - every individual copy-owner branch in `backup.py` beyond the guarded entry points.
  
  Absence of a finding there is not evidence.

**3. Variants evaluated: yes.**
- 27 single-change mutants: 12 owner and 15 B-4.
  - I chose them before running, by guard risk and by Codex's claimed kills.
  - Two were re-specified after a mechanical problem, not after seeing a kill result. B3 first failed to apply because the target string occurs twice, so I anchored it to the new block. O10b was added after O10 survived, to locate the real refusal point.
- 7 reproduction tests: 6 reproductions (one is the feasibility check of resolution A, written after the gap-1 reproduction) and 1 control.
- No parameters were tuned and no held-out data exists. No delegated or resumed work.
