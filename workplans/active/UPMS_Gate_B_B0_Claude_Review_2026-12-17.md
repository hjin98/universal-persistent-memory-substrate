# Cross-family review of the Gate B B-0 deliverables (commit 70d6090)

17 December 2026 · Claude (Anthropic, AI, Opus 5.5): a general-purpose review agent started by the integrating Claude session; this record is that agent's report as delivered. The subject was written by GPT-6.2 Sol (OpenAI), so the review is cross-family. It was read-only: no tests, model, PostgreSQL or owner tool were run, and nothing was changed.

Subject: `UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md`, `..._D2_Owner_Producers_...`, `..._D3_Entry_Matrix_...`, `..._D4_Witness_Table_...`, `..._D5_Reachability_...`, `..._D6_Lock_Descriptor_Lifetimes_...`, `UPMS_Gate_B_B0_Exit_Trace_2026-12-17.md`. Assignment: workplan candidate 4 with the repairs from Sol's closure check.

## Verdict: fit with repairs

D1–D6 are an accurate, carefully cited inventory of the model, owner tool revision 7 and the entry points. Of about 40 citations checked, none contains a factual error that matters. The SHA-256 of every D file matches the exit trace's bindings.

The exit trace's routing and clearance are not fit as written:
- It sends J1–J5 and J9 to a "model round".
- It blocks B-0b (owner tool revision 8) on J1–J4. That is circular, because B-0b exists to build the missing producers.

No model operation lacks a possible producer, no observation lacks a source, and no host fact is unrepresented. Those are the three model-round criteria of candidate 4 §5. The only exception is conditional: it arises if a real reboot cannot change the instance's device number (J3).

Most of J1–J10 are implementation work (class a). The rest are already open in 0.28 §B9, are waiting on OD-2 or OD-5, or need a small D4 clarification. None of the clarifications blocks coding.

Repairs:
- Re-determine clearance by the classes below.
- Remove the model-round routings.
- Collect the D4 clarifications in a small 0.29 amendment.

## J1–J10

**J1 · owner records**
- **Verified:** yes. Revision 7 is "Disposable allocations only" (upms-luks.sh:2). It runs isolated embedded Python (:54–57). Close and destroy refuse (:310–311). Enrollment and bound rows are refused (:900–906). There are no authorize, activate, terminal, dispose, resolve or project-policy commands (:1131–1132). The host reader raises on unknown rows (gateb_host ~394).
- **Class:** (a), high confidence, with one (b) sub-point.
- **What to do:**
  - Build revision 8 (B-0b) with the enrolled manifest line (pending, active, terminal), AUTHORIZE, activation, DISPOSE, RESOLVE_UNBOUND, AUTHORIZE_REREGISTER, PROJECT_POLICY and terminal marking.
  - Extend `parse_manifest` to read them.
  - (b): 0.28 §B6.3 does not say whether the root tool must call the bound model or may implement owner operations natively and be checked by conformance tests. One option is for setup to install a hash-pinned copy of `gateb_protocol.py`.
  - The boot unit not passing `--expect-sha256` is (f): root is trusted under §B0.3.
- **Truly blocks?** No. Blocking B-0b on J1 is circular.

**J2 · tail and serials**
- **Verified:** yes. `Ledger(records, tail)` is a "single atomic document" (gateb_protocol.py:293–306). `generation_serial` (:316) and `restore_serial` (:349) exist. Revision 7 takes the next serial as the last row plus one (~:507) and checks the restore serial against the event count (~:377). The host reader checks only contiguity (gateb_host ~388–393).
- **Class:** mostly (a), with a real (b) residual, medium confidence.
- **What to do:**
  - (a): build the supervisor's ledger and policy-log writers with an expected tail, and independent serials in revision 8.
  - (b): 0.28 line 102 requires that "a lost tail entry or event body is recognized", but the model keeps chain and tail in one atomic document. A lost newest row can then arise only as a rollback of the whole file, which neither the model's loss events nor the §B6.7 witnesses cover.
  - D4 must choose between (i) one atomic document, stating how a lone ledger-file rollback is detected or held, and (ii) rows plus a separately synced tail.
- **Truly blocks?** It blocks the ledger and policy writers until that D4 sentence exists. The model is not in question.

**J3 · lock without readiness; open prefixes; device-number witness**
- **Verified:** partly.
  - `lifecycle_readiness` yields only after `_check_readiness` (gateb_host:640–661): verified.
  - Close refusal: verified.
  - `record_owner_restore` does not withdraw readiness (:1865–1869): verified, but it does not matter. Any restore event holds via `_loss_or_restore` (:917–920) before any other check.
- **Class:** (a) for the refactor and revision 8. The restore sub-claim is (f). The device-number witness is (a), becoming (b)/(c) only if a reboot cannot change the number.
- **What to do:**
  - Split the host helper into lock acquisition and a separate readiness observation.
  - Interrupted open: the model already decides the outcome. `process_crash` marks `interrupted_open` when an open intent has no applied mapping (:1840–1846), leading to `retire_interrupted_open` (`abandoned-open`). Revision 7 instead rolls a present mapper forward (:684–720). Revision 8 must close the stray mapper and record `abandoned-open`, and D4 should say the model governs §B7.4 here.
  - The §B7.3 witness uses the real restart. Revision 8's boot can deliberately change minor numbers. Only a same-boot cycle of the instance mapping would need a new owner transition.
- **Truly blocks?** Only the live device-number witness.

**J4 · policy handshakes**
- **Verified:** yes. Revision 7's `resume_policy` accepts only the three-field owner-first record (:473–480) and has no PROJECT_POLICY. The model appends the supervisor-first four-field record (:1309–1312), and PROJECT_POLICY is an owner action (:1532–1539, :135–136).
- **Class:** (a), plus (e) OD-2 / §B9.2 for the sampling interval.
- **What to do:** revision 8 consumes the four-field witness through PROJECT_POLICY and publishes the guard, the incident and the projected set. The supervisor's policy log shares the J2 layout decision. The window before the supervisor's record is §B9.2, already open.
- **Truly blocks?** Live handshakes, until revision 8 exists.

**J5 · recovery-copy inventory**
- **Verified:** yes. The inventory record holds only (head digest, bound set) (~:1688). INVENTORY has no `Check`. `seal` links, syncs, then unlinks `.partial` by name (upgrade_image.py:155–159).
- **Class:** (a), plus (e) OD-5 for disposition.
- **What to do:**
  - Make the inventory a supervisor-owned path set under custody and `scratch:decompress`, as §B3.2 and 0.15 M3.1 require.
  - Derive the paths from the attempt rather than adding a codec field, which would rebind the model.
  - Before unlinking `.partial`, compare the held descriptor's fstat with fstatat on the name.
  - Pin the verifier destinations.
- **Truly blocks?** OD-5 blocks only removal, disposition, seal and release.

**J6 · descriptor inheritance**
- **Verified:** yes. `pass_fds=(data_fd,)` at upgrade.py:104 and `pass_fds=(self.lease, self._data)` at :322–323, with `pg.log` under `data_dir`. Per daemon.py, an upgrade's server inherits the runtime lock.
- **Class:** (a), with an optional (b) on the scope of §B3.2.
- **What to do:** see the J6 section below.
- **Truly blocks?** No, once a mechanism is chosen and reviewed.

**J7 · host policy, topology and bounds**
- **Verified:** yes. Swap not yet off; OD-2 pending.
- **Class:** (e) OD-2 for live operation; (a) for the measurement producers. Revision 7 already measures `metadata_csum` (:740–746).
- **What to do:** owner action on OD-2; build the measurement producers.
- **Truly blocks?** Live runs only. Blocking `aid-1` callers and capture code on J7 is wrong.

**J8 · common custody boundary**
- **Verified:** yes. `take_upgrade_lease` ends with `require_absent` (upgrade.py:430–440). `_test_work` sweeps without the cutover lease (restore_command.py:823–832).
- **Class:** (a), high confidence.
- **What to do:** add a Gate B-aware enrolled branch to the upgrade CLI using `begin`, not `may_serve`, while ordinary entry holds. Move test-restore admission ahead of `_sweep_test_jobs`. D3 already fixes the refusal points.
- **Truly blocks?** Integration, until built.

**J9 · admissibility and displaced-copy producers**
- **Verified:** yes. ABANDON, DISPOSE, RETAIN and EXCHANGE proofs are supplied attestations.
- **Class:** (a) for the ABANDON producer; (d) §B9.7 for the started route; Gate C for exchange and corrected selection.
- **What to do:** build the no-write proof producer defined in 0.15 M4/M7 (`prepared` row). It depends on the Gate A qualified profile.
- **Truly blocks?** A positive live ABANDON, until the producer and the Gate A profile exist. This restates §B9.1 and §B9.7.

**J10 · enrolled teardown**
- **Verified:** yes. The permit is checked for syntax, challenge and manifest only (:25–37).
- **Class:** already open as §B9.4.
- **What to do:** none in Gate B.
- **Truly blocks?** Enrolled teardown only, correctly held.

## J6: is it real, and is there a §B3.2-compatible mechanism?

**Partly real.** The launcher does violate the §B3.2 children bullet as written. That bullet sits under "Decrypted image content…" and speaks of "the class's scratch". On a fair reading it governs children handling image content. It does not obviously cover the source postmaster or the `pg_ctl` / `pg_controldata` tools. That is a one-line D4 question.

**Overstated threat.** No lawful owner operation closes a mapping a live child uses:
- the instance is closed only at boot or by teardown of a never-enrolled setup;
- a scratch generation is closed only through `rekey` on a request, and a request needs the supervisor's REMOVE fact, which needs every child reaped;
- revision 7 calls `umount` without `-l` (:761), so the kernel refuses with EBUSY while a process uses the mount.

The real gap is that a new supervisor must prove that no orphan still uses a scratch generation before it records REMOVE.

**Compatible mechanisms Sol did not consider:**
1. **Re-open and verify.** The child opens by path. The parent keeps its pin and verifies postmaster.pid and `/proc/<pid>/cwd` against it with `samestat`.
2. **Wrapper with its own locks.** A pipe-only wrapper opens and verifies the endpoint lease and lifecycle lock (or a per-generation use-lock) itself, holds them close-on-exec, fork-execs postgres, and releases them only after waiting for postgres to exit. Exclusion then outlives the supervisor without any descriptor crossing exec.
3. **Positive last-use measurement before REMOVE.** Same-UID `/proc` descriptors, working directories and mappings on the mount. Non-lazy `umount` (EBUSY) is the backstop.

PDEATHSIG is only a nudge.

## D1 spot-checks

| Operation | Result |
|---|---|
| `open_mapping` | Owner, class (ii); `apply` needs the opened directory (:477–493). Correct. |
| `REMOVE_PATHS` | Supervisor, class (iii); settled selection, `current == number`, `Check.REMOVE`. Correct. |
| ABANDON | Supervisor, class (i); preconditions correct. D1 omits that `_begin` first requires reconcile PROCEED. Add it. |
| `RECORD_POLICY_WITNESS`, supervisor-first | Before `_loss_or_restore`; valid chain and shared lock; exempt from the clean sample (:1305–1312, :470–471). Correct. |
| `RECORD_POLICY_WITNESS`, owner-first | Via `_policy_step`, after loss/restore and lifecycle, before the clean-sample hold; needs `Check.POLICY` (:1318–1323, :881–899). Correct. |
| begin/resume nonce registration | PREPARE at plan and at `apply`; resume clears the receipts. Correct. |
| `mark_registered` | Needs the current session's file and directory receipts. Correct. |
| ADMIT | `may_serve`; no state change. Correct. |
| PROJECT_POLICY | Owner; pending supervisor incident; guard, affected set and projected incident; readiness withdrawn; no `Check`. Correct. |
| DISPOSE | Owner; preconditions as stated. Correct. |
| CLOSE | Withdraws readiness, then writes the close intent. Correct. |
| `record_owner_restore` | Correct for the model. D1's "observe absent readiness" comes from §B0.5, not the model; label it so. |

## D3 spot-checks

| Entry | Result |
|---|---|
| E01 daemon startup | Correct: cutover, runtime lease, `_service_cluster_running`, then the sweeps (:2563–2567). |
| E34 `--restore-job` | Correct: diverts before any lease is taken. |
| E06 worker | Correct: `require_absent` before `Guard`. |
| E08 archive restore | Correct. |
| E11/E12 test restore | Correct: sweeps without the cutover lease. A genuine defect in current code (J8). |
| E23 upgrade | Correct. |
| E25 abandon-prepared | Correct. |

## Other findings, ranked

1. **High · exit trace clearance (lines 81–86).** B-0b and B-1 are blocked on J1–J4, which those stages build. Clear B-0b and the B-1 adapter, writers and parser for planning, gated on the D4 items below. Keep OD-2, installation, enrollment authorization and restart authorization as operational holds.
2. **High · exit trace J table (lines 62–71).** The "model round" routings do not meet candidate 4 §5. Remove them, except the conditional same-boot instance cycle (J3).
3. **Medium · D4 clarifications (0.29).**
   - Ledger, tail and policy-log layout, and how a lone ledger rollback is handled (J2).
   - Whether the owner tool calls the model, and its installation binding (J1).
   - The scope of the §B3.2 children bullet (J6).
   - §B7.4's "rolled forward" yields to the model's `abandoned-open` (J3).
   - §B7.5's "needs the supervisor's projection, which the tool cannot perform" should read "the owner's projection of the supervisor's incident". In the model PROJECT_POLICY is an owner action.
   - The inventory's path set is derived from the attempt (J5).
4. **Medium · revision 8.** Close the stray mapper and record `abandoned-open` (J3).
5. **Low.** The ABANDON precondition omission in D1.
6. **Low.** The `aid-1` caller rows are blocked on J7 and J6, which affect only live runs. The code and fixture refusal tests can proceed.

Nothing in the package widens 0.28, the model or the owner decisions. The profile, the OD-6 and OD-7 residuals, both OD-7 routes and the exclusion of scratch from OD-7 are stated faithfully. The over-blocking in effect narrows the OD-3 ratification, because it sends a ratified model back without showing it is wrong.

## Disclosures

- **Material findings.** All are above. The agent used only read-only shell reads and greps, launched no agents, changed no files and made no git writes.
- **Realized results.** None; this was a static review. It examined:
  - the seven B-0 documents (D4 in part);
  - candidate 4 and its Sol review;
  - 0.28, the OD-3 ratification and the three owner-decision records;
  - 0.15 lines 36–80;
  - about 70% of `gateb_protocol.py`;
  - parts of `gateb_host.py` and `upms-luks.sh`;
  - the cited parts of `upgrade.py`, `worker.py`, `restore_command.py`, `daemon.py` and `upgrade_image.py`.

  It did not examine:
  - the D3 0.3 text;
  - the round 9 evidence and its table;
  - the tests and `upgrade_capture.py`;
  - the backup, archive, deletion and key sources (D3 rows E17–E22 and E27–E33 unchecked);
  - revision 7's teardown and setup in full;
  - D4 0.77;
  - the installed host.

  The J6 mechanisms were not tested on a real host.
- **Variants.** One subject package. Three J6 mechanisms and two ledger layouts were considered as design options, not evaluated.
- **Accepted D1/D2 authority.** Not relied on; no tension search. "D1" and "D2" here are B-0 document names.
