<!-- Recorded by Claude from a Claude (Opus 5.5) subagent review report, .dev/wip/i16c/b0b-review-impl.md. -->

# Gate B B-0b implementation review (Claude, cross-family)

**Reviewer** Claude Opus 5.5 (Anthropic), reviewing GPT-6.2 Sol (OpenAI)
**Subject** `git diff 4b1e4bc a68eb9d` on `upms-increment-16c-merged`: `ops-draft/upms-luks.sh` (owner tool revision 8), `src/upms/gateb_lock.py` (new), `src/upms/gateb_host.py`, `src/upms/daemon.py`. Implementer's report: `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_2026-12-18.md`.
**Governing protocol** SSDP 7.2.1. The review was read-only apart from this file. I did not run the owner tool against the real system.

## Verdict: NO-PASS (repairable; a delta check of the repairs is enough)

The implementation is mostly faithful. The lock helper keeps the revision 7 same-file protocol. The model is pinned and loaded in isolation. The gated and deferred owner rows refuse before any effect, and the readiness marker is published last. The B-0b exit still fails on one confirmed safety-path defect (F1) and one gate-ordering defect (F2). Both have small local repairs.

The digests in the implementer's report match the tree at `a68eb9d`. `src/upms/gateb_protocol.py` is unchanged: its SHA-256 is `7b1cad41…f2ef2f2`, and `git diff 4b1e4bc a68eb9d -- src/upms/gateb_protocol.py tests/test_gateb_protocol.py` is empty. The `MODEL_SHA256` and `LOCK_SHA256` constants in the script equal the file digests.

| ID | Severity | File:line | Counterexample (reproduced unless stated) | Repair |
|---|---|---|---|---|
| F1 | **Blocker** | `ops-draft/upms-luks.sh:644–680` (`policy`, check-only branch at 661–664 and 679–680). Callers: 925 (`make_mapping`, before every mapping open), 1166, 1207, 1315. | When readiness is absent, the owner tool takes its own policy sample, finds a violation, refuses, and records **no incident, guard or affected set**. Reproduced (Y1): setup; reboot; installed `open` is killed at `observe-open_mapping`, leaving `opening verify 2` with intent, mapped and mounted, so its key is live. Swap is then enabled. Installed `open` fails with `held: host memory policy violated or unknown (active swap)`, and the manifest is byte-identical (`policy_guard no -`). Swap is disabled and `open` is rerun. Readiness is published with `verify 2` current and **untainted**, incident None, guard off. Y2 is the control: the same state under `policy-check` records incident `affected=(('verify', 2),)` with the guard on. This contradicts 0.42 §B3.3 ("the owner's tool, on its own sample, withdraws readiness and durably records the incident and the exact affected set") and the executable D1 row `record_policy_incident` (whose precondition, ready absent, holds here). The window is realistic: swap units are not ordered against `upms-luks.service`, and the boot calls `policy()` between scratch opens. Revision 7 always recorded the affected set (`4b1e4bc:ops-draft/upms-luks.sh:419–453`). | On any failed sample where `model._policy_affected(snapshot)` is non-empty, take the owner-first path whether or not the call is check-only: withdraw readiness if it is present, set the durable `sampling` flag, then `record_policy_incident`, then refuse. Add W23a/W04h witnesses: a violation in the middle of a boot after a scratch open, and an interrupted-open state, must both record the exact affected set, and a later clean boot must hold (`policy incident requires exact projection`) instead of publishing readiness. |
| F2 | Major | `ops-draft/upms-luks.sh:301–318` and 355–376, against the gate at 604–616 | For `setup`, the inner gate runs **after** the first records. `trusted_dir(create_last)` creates the backing store, `directory()` creates the key, public and mount directories, and `load()` publishes `serials.tsv`, `owner-v8.json` and `manifest.tsv`. Only then does `inner_gate` refuse. Reproduced. X1: a residual revision 7 `etc/upms-luks.d/teardown.tsv` gives `B-0d: resumed teardown` after the trace `initial-serials… setup-state-manifest-after-parent-sync`. X2: a residual supervisor request `requests/r1.tsv` gives `B-0d: retirement or close-dependent successor` after the same publications. A rerun stays refused on top of half-provisioned owner state. D3 r3 says "Gate refusal precedes creating work roots", and its E35 setup row says a "gated close-dependent path is refused before its first record or effect". The B-0b exit requires "a refusal test for every refused row" with no owner prefix. No R12 protected prefix or key is reached, so this is not a Blocker. | Run the setup-reachable parts of the gate (request names, `teardown.tsv`, `teardown_pending`, ledger `retirement_request` rows and enrollment) after `check_legacy_and_public_gate` and before `trusted_dir(create_last=True)`, `directory()` or `load()`. Add X1 and X2 as refusal witnesses that assert no owner files and no new directories. |
| F3 | Minor | `src/upms/daemon.py:2448–2461`; `src/upms/gateb_lock.py:29–45, 113–129` | The endpoint lock's behaviour changed at its edges. Direct probe, old against new `runtime_lock`. A symlinked socket parent used to give `UpmsError forbidden/runtime_directory`; it now raises a raw `NotADirectoryError`. Lock files with mode 0644 or `nlink>1`, which revision 7 accepted, are now refused as `forbidden/runtime_directory`. An unknown suffix is now refused; no caller passes one. Fresh acquisition, exclusivity, the `restore_incomplete` contention mapping, fd non-inheritability, and `.cutover`→`.lease` order (unchanged callers `upgrade.py:432–433`, `daemon.py:2560–2561`, `restore_command.py:739–745, 844`) are preserved. | In `runtime_lock`, map `OSError` from the trusted walk to `forbidden/runtime_directory`, or state the raw error as intended. Record the stricter lock-file checks as an intended tightening, with a test. |
| F4 | Minor (liveness, spec-allowed hold) | `ops-draft/upms-luks.sh:404–419, 645–646, 1204–1206, 1238–1242` | Several holds have no exit within the current boot. A crash between `boot-settled` and the marker gives `open` → `held: readiness is unavailable` (the implementer's own test `test_W04j_ready_file_and_parent_sync_kill_cuts`). A kill between the private state and the manifest in any `publish()` gives `held: manifest differs from the durable owner prefix` (reproduced X5, at `boot-intent-state` during installed boot). A kill after the durable `sampling` flag gives `held: interrupted owner policy sample` on every later `policy()` caller. These holds are fail-closed and R13 says they hold. But R13 also says "hold until the exact O prefix is independently observed", and no route to that observation exists. A power cut during boot publication needs manual repair, which makes L4 fragile. | No B-0b code change is required. Record this in the exit trace as a held remainder. Ask the owner whether a successor D4 rule may roll a private-ahead manifest forward (the manifest is a pure projection of synced private state) and re-run readiness in the same boot after a `boot-settled` crash. |
| F5 | Minor (interface hazard) | `src/upms/gateb_lock.py:195–237, 248–273` | `Readiness.projection` is `None` for both `absent` and `unproved`. A caller that reads `.projection` without checking `.status` maps unproved to `None`, which R13 N2 forbids. Path-to-pin re-verification in `revalidate` relies on a verifier the caller supplies, so a permissive callable (`lambda *a: True`) satisfies it. The owner and host callers in B-0b use it correctly. B-1 and B-2 are the exposure. | Add an accessor such as `model_readiness()` that raises on `unproved`, or raise on `.projection` access when unproved. Document in the helper that `verify` must perform the §B2.2 path-to-pin check, and test that a non-matching path invalidates the session. The existing test covers one failing case. |
| F6 | Minor | `ops-draft/upms-luks.sh:1100–1104, 1170–1172` | The boot-time stale-marker withdrawal cannot be reached. An earlier-boot marker makes the owner verifier fail on its boot predicate, so it is observed as `unproved`, and `policy()` → `snapshot()` raises before `begin_boot`. Reproduced (X4): `held: readiness unproved: held: owner readiness predicate fails`, and the marker stays. This is fail-closed and cannot arise when `/run` is tmpfs (§B7.1). The comment at 1101–1103 claims a separate boot classification that does not exist. | Either classify an exact earlier-boot marker (boot mismatch only) as a withdrawable boot observation, or delete the dead branch and state the tmpfs `/run` precondition. |
| F7 | Minor (hardening) | `ops-draft/upms-luks.sh:10` | `python3 -I` still runs `site`, so `.pth` files in root-owned `dist-packages` execute before the pinned modules. The risk is root-equivalent and low. The pinned modules load with `exec` from verified bytes and need only the standard library. The host interpreter is Python 3.10.12, and the model and helper compile under it. | Use `-I -S`. |

**Observation outside B-0b (not a defect).** `policy-check` on a clean host withdraws readiness, and nothing re-publishes it until the next boot (X3: `open` gives `held: readiness is unavailable`). This matches the model: `withdraw_policy_readiness` exists and `publish_readiness` is reachable only while booting. It is an operating cost of the D1 design. I am reporting it for the owner, not asking for a repair.

## Classification of the possible SERIOUS CHALLENGE (W04j, readiness marker visible after rename but before parent sync)

**Classification: acceptable. This is not a real D4 challenge.** No change to R13, 0.42 §B7 or the model is needed.

1. **What the marker asserts is already durable at the rename.** Every predicate it projects is published and synced before `replace_file(self.ready…)` (`upms-luks.sh:1238–1242`): private state with `phase=ready`, the manifest with `boot_state <boot> ready`, and the serials. The marker carries no information beyond that synced state. Each reader also re-verifies the manifest, the serials, `boot_state`, the current kernel boot and the physical topology under its own acquisition: the owner in `verify_readiness`, `upms-luks.sh:1288–1305`, and the host in `gateb_host._verify_readiness`. An observation of `current` is therefore true when it is made, whether or not the parent sync completed.
2. **Process kill.** After `rename(2)` the directory entry is visible to every process and outlives the publisher. Except for a crash, the state is the same as a completed `publish_readiness`. Nothing consumes the publisher's own acknowledgement. The model's single atomic `publish_readiness` step (`gateb_protocol.py:1033–1034`) is realized at the rename, which is the step's linearization point.
3. **Power loss or kernel crash.** §B7.1 places the marker in `/run`, which is tmpfs, so a parent `fsync` does nothing for durability there. After the event the marker is gone and the boot ID is new. The observation is then `absent` and a fresh boot, which is fail-closed. Even on a persistent `/run`, a reverted or surviving marker carries the old boot ID and observes `unproved`, which is also fail-closed (X4).
4. **The mitigation is correct.** Withdrawing on a returned error (`upms-luks.sh:1241–1248`) runs while O still holds the exclusive lock. It unlinks before it syncs, so even a failing parent sync leaves the name absent, and it verifies `absent`. It is harmless and should stay. It cannot cover a killed publisher, but by points 1–3 a killed publisher needs no cover.
5. The related point the implementer raised about manifest consumers needs no new oracle in B-0b. On persistent `/etc`, a renamed-but-unsynced manifest can revert after power loss. Private state is always synced first, so the result is private-ahead, and `check_public` holds. A supervisor append made from a reverted pending line leaves a ledger row with no matching public line, and the owner holds on it. M should still test that composition. W04j should be closed with this rationale and with no extra durability boundary for readiness.

## Coverage of the review questions

**1. Owner entries and operations.** Each D1 r3 executable owner row has a code path:
- `authorize` and `activate`
- `disposition`: DISPOSE and RESOLVE_UNBOUND are refused before any effect while positive proof is absent, as D1 says.
- `project-policy`: PROJECT_POLICY, taint, guard clear and finish.
- `restore`: record_owner_restore with the D4 withdrawal first, then serial, then body.
- `policy-check`: withdraw_policy_readiness and record_policy_incident.
- The boot rows (restart and abandoned-open accounting, reserve, open intent, open, publish generation, publish readiness).
- Never-enrolled teardown.

The GATED and DEFERRED sets (`upms-luks.sh:40–44`) cover every refused-until-B-0d and deferred owner row. They refuse in `run_locked` before any owner record, as the implementer's G02 test shows. The only earlier action is revision 7's lifecycle lock creation, which is not an R12 prefix.
- The close-intent hold precedes interrupted-open classification (`check_legacy_and_public_gate` at 349, then `inner_gate`).
- Enrolled teardown refuses before withdrawal.
- No R12 prefix is reachable on a gated path.
- The exceptions are F1 (a missing safety record) and F2 (setup records before the gate).
- The shell layer is three lines followed by `exec` of a quoted heredoc. `set -e` has no gaps, and nothing expands the Python program.
- No trap or `finally` performs a gated effect.

**2. Lock helper and R13 r3.**
- **Same-file lock.** The helper uses the same file with the same modes: O exclusive, S and H shared, on `run/upms-luks/lifecycle.lock` at mode 0644. This is compatible with revision 7 (`4b1e4bc:ops-draft/upms-luks.sh:305–315`).
- **Identity checks.** The parent and inode are re-checked at every `check()`. Mixed protocols are refused. The fixture flag is refused for root `/`.
- **No B-0d choice.** There is no new lock kind, creation primitive or quiescence.
- **Descriptor sessions.** Each session gets a positive random 256-bit identity and is bound to its pid. Path-to-pin re-verification happens through the verifier, and any failure invalidates the session (see F5).
- **observe_readiness.** absent → `None`. unproved → the owner raises (`upms-luks.sh:1101–1104`) and the host raises (`gateb_host.lifecycle_readiness`). Scratch roles are translated, and the instance row is verified and then dropped.
- **Outer switch.** The switch reader fails closed: root:root, exact mode 0644, exact bytes, under a lifecycle acquisition. The owner reads it only for authorize and activate, both before the plan and in validate-time evidence. Boot, policy, restore and teardown ignore it (N1).

**3. Durability.** `atomic()` writes a temp file, `fsync`s it, renames it, `fsync`s the parent and reads it back, for state, manifest, serials, marker, script and unit. `withdraw()` unlinks, syncs the parent and verifies `absent`. Serials precede bodies (`reserve_generation` at 1271–1275, restore at 1391–1394). The private state precedes the manifest. Readiness is published last. See F4 for liveness.

**4. Pinned loading.** `pinned_module` reads the installation through a root-owned, non-writable, no-follow directory chain, and requires a regular file of mode 0644 with `nlink=1`. It hashes and `exec`s the same bytes, so there is no time-of-check/time-of-use gap. This runs before any lock or effect. A missing or mismatched file refuses. See F7.

**5. daemon.py.** I ran `PYTHONPATH=src nice -n 19 ../env/bin/python -m tests tests.test_daemon` from the work tree. It ran 15 tests: 1 failure, 6 errors and 4 skipped.
- **The 6 errors.** PostgreSQL is unavailable in the sandbox (`UPMS_PG_BIN` is unset and there is no `pg_ctl`).
- **The failure.** `FailedStart.test_a_failed_start_is_followed_by_a_stop` fails with `startup_refused schema_unsupported/maintenance`. It is not caused by this change: the same module with the parent commit's `daemon.py` and `gateb_host.py` gives the identical 15/1/6/4.
- **Lock behaviour.** The PostgreSQL-backed tests did not run, so I probed `runtime_lock` directly, old against new. The results are in F3: behaviour is preserved apart from the stricter checks and the raw `OSError` on a symlinked parent.
- **Other suites.** I also ran `tests.test_gateb_lock tests.test_gateb_host`: 56 tests passed.
- **Not run.** I did not rerun `tests.test_gateb_owner`. The sandbox refuses `/tmp/upms-luks-test-*` roots.
- **Cleanup.** No `/tmp/upmspg*` was created.

**6. Security.**
- Subprocesses use argument lists with a fixed `PATH` and environment. `--owner-user` is validated by a regex whose first character cannot be `-`, and the unit text cannot be injected.
- `--stub` requires a non-root effective UID and a private root under `/tmp`.
- Trusted reads walk directory descriptors without following links, check owner, mode and `nlink`, and re-check stability.
- The external ledger is read only under O's exclusive lock, and its owner must be root or the configured supervisor.
- `atomic()` and `directory()` resolve by path, but only beneath root-owned directories that were verified first. That is acceptable for a root tool.
- I found no injection, and no time-of-check/time-of-use gap on the trusted model, helper or installed bytes.

## How the experiments were run

The X and Y experiments ran in a scratch harness outside the repository. It subclasses `tests.test_gateb_owner.Owner` and moves the fixture root from `/tmp` to the sandbox temporary directory. The only change to the copied script is the stub-root parent check; the shipped file was not modified. No real devices, `sudo` or real owner-tool runs were involved.

## Closing answers

- **Material findings.** F1 (Blocker): an owner-sampled policy violation is not recorded when readiness is absent, and readiness is later published over the affected untainted generation. F2 (Major): setup publishes owner records and creates directories before the inner gate refuses resumed-teardown and request residue. F3–F7 are Minor. The possible SERIOUS CHALLENGE is classified as acceptable. I launched no agents.
- **Realized results and gate evidence.** Yes, I reviewed realized fixture results and ran tests.
  - What I examined: the full diff against B-0c r3 (R13, D1, D3) and the B-0b row of candidate 14. I ran `tests.test_daemon` (results above) and `tests.test_gateb_lock` with `tests.test_gateb_host` (56 passed). I made 7 owner-fixture experiments (X1–X5, Y1–Y2) and direct `runtime_lock` probes in 8 configurations, each run against both the old and new code.
  - What I did not examine:
    - I did not rerun the 88-test owner module or the 55-test protocol module, and I rely on the implementer's report for them.
    - No PostgreSQL-backed daemon tests ran.
    - Out of scope: real block devices, reboot and power loss, systemd ordering, live supervisor composition, B-1, B-2 and M callers of the helper, and the model's internal correctness.
    - I did not audit every kill-cut label in the implementer's tests.
- **Variants.** Yes, two kinds:
  1. Old (`4b1e4bc`) against new (`a68eb9d`) `daemon.py` and `gateb_host.py`, for `tests.test_daemon` and the 8 `runtime_lock` probes.
  2. One fixture-only copy of the owner script with the stub-root parent check relaxed, used for the 7 X and Y experiments.

  There was no tuning or selection among variants.
