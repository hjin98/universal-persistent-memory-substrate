# Cross-family review of Gate B stage B-0b

18 December 2026 (UTC). The reviewer is Claude (Anthropic, Opus 5.5): two subagents, cross-family to the implementer GPT-6.2 Sol (OpenAI). Claude integrated their findings. The review follows SSDP 7.2.1.

**Subject.** Commit `a68eb9d` on `upms-increment-16c-merged`, which changes these files against `4b1e4bc`:
- `ops-draft/upms-luks.sh` (owner tool revision 8);
- `src/upms/gateb_lock.py`;
- `src/upms/gateb_host.py`;
- `src/upms/daemon.py`;
- `tests/test_gateb_owner.py`, `tests/test_gateb_lock.py`, `tests/test_gateb_host.py`.

The implementer's report is `UPMS_Gate_B_B0b_Implementation_Report_2026-12-18.md`.

**Specification.** The B-0b row of candidate 14, and the B-0c package bound by `UPMS_Gate_B_B0c_Exit_Trace_r3_2026-12-18.md`.

| Part | File | SHA-256 |
|---|---|---|
| A: implementation | `UPMS_Gate_B_B0b_Claude_Review_Part_A_Implementation_2026-12-18.md` | `3105338ccc96efd3b24e6bee2acd284e4d99ae8b5424d22724901834b53cc98d` |
| B: tests and coverage | `UPMS_Gate_B_B0b_Claude_Review_Part_B_Tests_Coverage_2026-12-18.md` | `4c4ebd77e3649d807780c7e066df906fb0b027adafc161090a88b72a7747a638` |

## Verdict

**NO-PASS.** Each finding has a local repair, so a delta check of revision 2 is enough.

**What holds:**
- The model is unchanged.
- Hashes match.
- The lock helper keeps revision 7's same-file protocol, and makes no B-0d choice.
- The model and the helper load pinned and isolated, and refuse before any effect if missing or mismatched.
- Every refused or deferred owner row refuses before any owner record.
- Readiness is published last, with file and parent syncs in order.
- The outer switch is scoped to enrollment.
- The test fixtures are fully isolated from the real system.
- Kill cuts land where they are named.

**Rerun results:**
- Parts A and B together ran the lock and host modules: 56 tests passed.
- Part B ran the three fixture modules on a copy with only the `/tmp` path rewritten: 88 tests passed.
- `test_daemon`'s single failure is identical at the parent commit. Its PostgreSQL tests could not run in the sandbox.

**The possible SERIOUS CHALLENGE (W04j) is closed: acceptable, not a defect.**
- Everything the marker asserts is published and synced before the rename, and every reader re-checks it.
- A kill after the rename is equivalent to a completed `publish_readiness`.
- The marker is on `/run`, so power loss removes it and changes the boot ID, which fails closed.
- The withdraw-on-returned-sync-error mitigation stays.

## Repairs for revision 2

1. **Blocker: policy violation with readiness absent (A-F1).** On that path the tool refuses without recording the incident, guard or affected set. Reproduced: a killed boot leaves a live verify key; with swap enabled, `open` refuses and records nothing; once swap is disabled, readiness publishes with that generation untainted. This breaks 0.42 §B3.3 and D1's executable `record_policy_incident`. Repair: whenever a check fails and the affected set is non-empty, take the full owner-first recording path. Add a regression test.
2. **Major: setup publishes before the inner gate (A-F2).** Setup creates directories and publishes `serials.tsv`, `owner-v8.json` and `manifest.tsv` before the gate refuses a leftover teardown or request. Repair: move the gate checks setup can reach ahead of directory creation and `load()`. Add tests.
3. **Major: destructive and key paths untested (B-F1, B-F2, B-F4).** Restore guards that pin each mutant B lists as surviving.
   - Teardown: M1, M2, M3, M8, M12, M13.
   - Setup over an existing key, backing or serials, and an unadmitted backing file: M4, M5, M15.
   - Setup integrity: M6, M7, M9, M10, M14.

   Each test asserts the specific refusal reason. B's kill-and-rerun probes are the model to follow: P1 covers setup and P4 covers boot. Add kill-and-rerun tests at the key, header, backing, map and mount checkpoints, and for the boot path.
4. **Major: kill-cut tests that cannot fail (B-F3).** The W04h, W04i and W04k tests must assert what the next run does after the kill: the named hold, or resumed completion. Asserting only that `ready` is absent is not enough. The W04i boot test must cut the boot path.
5. **Major: W02 owner checks (B-F5).** Test the full W02 owner list that D4 r3 allocates to B-0b, not only the switch withdrawal after a plan.
6. **Liveness: private state and manifest (B-O1).** A kill between the private-state write and manifest publication leaves a permanent "manifest differs" hold: 66 setup cuts and 84 boot cuts. Revision 7 republished the manifest from locked private state.
   - Restore a lawful republish under the exclusive lock, if D1 r3 and R13 r3 permit it.
   - If they do not, report a possible SERIOUS CHALLENGE instead.
   - Also give named holds instead of raw `OSError` (B-O3).
   - Report B-O2 and B-O4 with an explanation or a fix: B-O2 is a current-boot reopen kill misreported as an earlier-boot mapping; B-O4 is a rerun setup exiting 0 with readiness absent.
7. **Minor: specific refusal reasons (B-F6).** Pin W40c's dedicated check (M11). The W04g post-cut assertions must name the hold.
8. **Minor: test configuration and report accuracy.**
   - G02 tests run with the outer switch open (B-F7).
   - Correct the report's claims: W01 at the installed entry (B-F8), and publisher credit for supplied precursors, which is classifier credit only under R14 (B-F9).
9. **Minor: lost lower-risk tests.**
   - W03b gaps (B-F10).
   - The CLI wait on a held lock, a policy failure at the boot entry, and resumed teardown (B-F11).
10. **Minor: lock and loader details.**
    - `runtime_lock` maps a symlinked socket directory to `forbidden`. State or restore the earlier behavior for mode-0644 or hard-linked lock files (A-F3).
    - `Readiness` distinguishes absent from unproved in its type, and the path-to-pin verifier is not left to the caller (A-F5).
    - Isolated Python is started with `-I -S` (A-F7).
    - Name A-F4 holds that never clear within the boot in the report, as known operator-repair cases. Remove A-F6's dead stale-marker branch or document it.
11. **Test portability.** The owner stub mode must accept a fixture root under `$TMPDIR`, not only directly under `/tmp`, so reviewers can run the tests in a sandbox.
12. **D3 question (B).** Does D3 r3's "Resumed teardown" row cover only enrolled teardown? Revision 8 continues a never-enrolled teardown whose intent is durable, which §B7.5 allows. Answer it in the report. If D3 needs a clarification, write `UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` with that one change.

**Noted for the owner, not a defect.** Running `policy-check` on a clean host withdraws readiness until the next reboot. This follows the model's design.

## Scope and limits

- **Executed.** Fixture tests, 15 single-line mutants, four probe sets, and lock probes against both the old and the new code.
- **Not executed.** No real devices, reboot, power loss or systemd ordering. No PostgreSQL daemon tests. The protocol suite was not rerun.
- **Variants.** Old against new code for comparison, and a path-rewritten copy of the fixture. These are reviewer diagnostics only; nothing was selected among them.
- **Accepted authority.** No judgment relied on the accepted D1 theory–evidence formulation or the D2 retrieval method.

**Asserter.** Claude (Anthropic, AI, Opus 5.5).
