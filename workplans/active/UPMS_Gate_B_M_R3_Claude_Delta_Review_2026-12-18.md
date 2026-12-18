# UPMS Gate B: delta review of M revision 3, the A-1 PREPARE capacity amendment and the M exit

18 December 2026 · Reviewer: Claude agent (cross-family), Anthropic, AI, Opus 5.5 · SSDP 7.2.1 · D4 implementation and D4 text review · worktree `R/.dev/wt16m`, branch `upms-increment-16c-merged`, base `cfabe80`, candidate = uncommitted work. The code and texts under review were written by Codex (GPT-6.2 Sol). This review accepts nothing; it states verdicts for the owner's and integrator's disposition.

## Inputs

| Input | SHA-256 |
|---|---|
| `R/.dev/wt16m/src/upms/gateb_entry.py` (candidate) | `4faec6f143dbfa463ff090f637a6e5bfbddc02be14e34ac1d227d2d2f81c86ca` |
| `R/.dev/wt16m/src/upms/upgrade.py` (candidate) | `895a2f0ed82fa3c0d645ff3039ae72239ada3ff2e121f6aa6ed61e0c1df1d05a` |
| `R/.dev/wt16m/tests/test_gateb_integration.py` (candidate) | `160b62b82bb651f5a2e840c84d339521b883342c73154411cfccd1810ca2aba5` |
| `R/.dev/wt16m/tests/test_gateb_upgrade.py` (candidate) | `99c0d25fcf415876b8027beaff9e8d98632b0425969b35aba515cbca1ce851a6` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r4_2026-12-18.md` | `8b863386ad7099659d3aa35620bdd20b49ccca90aed3f19d11c9b9fc3a033e79` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r5_2026-12-18.md` | `aa0db9ddc740fb8423d9c32c03b101e87f42c382c5d2f7592f3292328b5752a3` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r6_2026-12-18.md` | `e099c15661b7750b83e89815c91e540a751004fb61ce61a1845496ee6af151a1` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_M_Implementation_Report_r3_2026-12-18.md` | `d496bf15245df1020965793a3948b2a060e9509fa80bbd226301fedd830b3f5a` |
| Predecessors diffed: D1 r3 · D4 witness table r4 · producer contracts r5 | `9444d361…3f3a` · `52e0cec4…e1e` · `c774fc00…97d3` |
| Prior review `UPMS_Gate_B_M_R2_and_SC1_Claude_Review_2026-12-18.md` | `0e3811d0acebb75d4289170518310a9af5915bebd5e5166d2676512556cc6d73` |
| Owner decision `UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` (Q-1, option (a)) | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |
| Brief `R/.dev/runs/s16cm3/brief.md` | `562117d06867d3fdf4db008cd6a78103795682138e16f21bd3c2544c60d50e4d` |
| Candidate 14 workplan | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| Ratified 0.42 | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| Round 11i model `src/upms/gateb_protocol.py` / its tests | `7b1cad41…f2f2` / `5f05ed5e…c42d` (unchanged) |
| Frozen `src/upms/gateb_ledger.py` · `gateb_host.py` · `tests/fixture_host.py` | `27590fa4…b2b6` · `9a29cc6b…be46b` · `973b6369…64c1b4` |
| Owner tool `ops-draft/upms-luks.sh` (frozen) | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |

Frozen-set check: `git diff --stat cfabe80` over the owner tool, `gateb_lock`, `gateb_host`, `gateb_adapter`, `gateb_ledger`, `gateb_owner_records`, `gateb_nonce`, `gateb_recovery`, the model, `tests/` other than the two candidate test files, and `tools/` is empty. The whole tracked diff touches only the four candidate code files. The protocol suite was skipped because both model hashes match. The report's own code hashes match the files reviewed.

## Verdicts

- **D1 r4: accepted.** The PREPARE row is the only changed cell. It states option (a) exactly (pre-launch writes only, plan and apply, per allocation and ledger parent) and records the READER-time full check on B-5b and L3. The nonce-intent revalidation it keeps was already in r3.
- **D4 witness table r5: accepted with one erratum (A-7).** A-5 restores every r3 W14a text loss and maps every changed cell. The F-13 reallocations each name a later stage that candidate 14 has, with a reason.
- **Producer contracts r6: accepted with errata.** A-6 is correct. The §4 capacity tuple matches the code and an independent digest oracle. The READER obligation is recorded. But the external-ledger byte bound in §1.1 is unsound: it does not budget the growth of the visible predecessor across the route's appends (F-15, Major). Two smaller text gaps: A-8 and N-3.
- **M r3: PASS with repairs.** F-10, F-11, F-12 and F-14 are closed with killing tests; M4 and M5 are now killed. The supplied seam is gone from the installed path and every test. The capacity check runs per allocation and for the ledger parent at plan and apply, refuses `prepare_capacity_unproved` before any effect, and is in the canonical PREPARE digest. But the ledger demand follows the unsound r6 formula (F-15), and three of my mutants of the demand arithmetic survive (F-16).
- **F-13 ledger: truthful on the lines I sampled.** 16 "met" lines checked against the tests; every one has the claimed test and oracle. Every "held" line names a stage that D4 r5 gives it.
- **M exit under candidate 14: not met yet.** Only F-15 blocks it. Everything else in the M row is met on the evidence below. When F-15 lands (r7 text erratum, code fix and a peak oracle), a focused delta check of those three changes and the two capacity selectors is enough; no full review round is needed.

## SERIOUS CHALLENGE

None. F-15 is a D4 defect in the candidate's own demand formula. Q-1, ratified 0.42 and the 11i model are coherent with option (a) and with a correct bound.

## Findings

### Major (blocks the M exit)

| ID | Location | Finding | Route |
|---|---|---|---|
| F-15 | Producer contracts r6 §1.1 "External ledger parent" (line 122): "The largest replacement fits beside the current ledger"; `src/upms/gateb_entry.py:87–90` and `:100` | **The ledger-parent demand misses the growth of the visible predecessor.** The ledger writer (`gateb_ledger.py` `Document.publish`) writes the whole new document to a fresh temporary and renames it over the visible file. At the k-th append, the temporary of size V0+S_k coexists with the visible predecessor of size V0+S_(k-1), and that predecessor has already grown past the V0 that was sampled. So the peak extra use above the sample is ceil((V0+S−r_last)/u) − ceil(V0/u) + ceil((V0+S)/u) fragments, but the code demands only ceil((V0+S)/u) + 1. Measured with the actual codec and the candidate's own `_prepare_file_sizes` on a fresh enrolled prefix with maximum-width sessions: V0 = 461 B, final = 10192 B (equal to the reserve, as the codec test also shows), last row INVENTORY = 302 B. Demand = 4 fragments of 4096 B; peak at the INVENTORY append = 5 fragments. The shortfall is one fragment here and grows with S/u for larger prefixes. The nonce-intent rechecks use the same formula, so they shrink the gap but never close it, and INVENTORY itself has no recheck. The consequence is the one Q-1 accepts only for READER: PREPARE passes, then a later pre-launch append can hit ENOSPC with the attempt fenced. Inodes are correct (one temporary at a time). | r7 text erratum and M code: budget the grown predecessor (for example ceil(final/u) + ceil((final − last row − 1)/u) − ceil(V0/u) + 1, or the simpler 2·ceil(final/u) + 1). Add an oracle that replays the appends and checks the per-append peak against the demand. |

### Minor (may land at E)

| ID | Location | Finding | Route |
|---|---|---|---|
| F-16 | `src/upms/gateb_entry.py:79`, `:100`; `tests/test_gateb_upgrade.py:494`, `:1062` | **The demand arithmetic has no killing oracle.** Three single-guard mutants survive: K7 (floor instead of ceiling per file), K9 (drop the namespace fragment per file) and K8 (stop reserving a renewed intent for a persistent role, `or role in model.PERSISTENT_ROLES` removed). The plan/apply test sets each counter to "demand − 1" of whatever the code computed, so it cannot see a wrong demand. The only block check is "ledger demand × unit > current ledger size". The codec oracle covers only the first route from an empty prefix, not a renewal. | M tests: an independent expected-fragments computation for each of the five locations from the file sizes and `f_frsize`, and a renewal codec oracle (persistent intent from an older session, then resume) that must kill K8. |
| F-17 | `src/upms/gateb_entry.py:389–400` | **The capacity guard's `except OSError` also catches non-capacity failures.** `trusted_directory` for the ledger parent and `session.revalidate` (`gateb_lock.py:295–298` lets a raw `FileNotFoundError` escape when a pinned path no longer resolves) are inside the `try`. Their failures surface as `prepare_capacity_unproved` instead of `target_allocation_unproved`. Fail-closed, so only a diagnostic, but it is the same kind of misdirection F-12 removed. | M code: limit the `try` to `fstatvfs` and `require_capacity`, and let the rest take the existing paths. |
| A-7 | D4 r5 line 118 (W04a M boundary) | M's route also appends nonce intents, `registered` rows and INVENTORY through the same ledger publisher. r5 names PREPARED, settlement and POLICY for M and "M2 later phase appends" as remainder, so the cuts at these three kinds are neither M nor named elsewhere. B-1 `StoreFixture` covers all 33 append kinds at its lower boundary, so behavior risk is low. | D4 erratum: name B-1 as the publisher-level evidence for those kinds, or run `check_replacement_cuts` on one nonce intent and on INVENTORY. |
| A-8 | Producer contracts r6 §1.1 line 122 ("its unchanged policy chain", "normal pre-launch row") | A supervisor-first POLICY witness can append to the same ledger document between PREPARE and INVENTORY. The bound assumes the policy chain does not change, but the text does not say that such an append is outside the envelope and fails closed through the writer error path. | Text erratum: state the exclusion, or budget one policy row per recheck. |
| N-3 | Producer contracts r6 change map | The S PREPARE row's hold sentence changed ("An enrolled entry with no current proof holds as …" → "A missing or changed stopped-source observation holds as …") and the D1 r3 link became D1 r4. Both belong to F-12/A-1 but are not itemized. | Cosmetic. |
| N-4 | `tests/test_gateb_upgrade.py:566–580` | The lock subtest passes a `SimpleNamespace` with only `identity`. With the acquisition predicate removed (Codex's C9), the code fails on `acquisition.root` with `AttributeError`, so that kill is by breakage. M5 is still killed by the session subtest's oracle. | Optional: use an acquisition-shaped stand-in so the lock subtest fails on its oracle. |
| N-5 | `tests/test_gateb_integration.py:47–63` | The shared `EnrolledHost` setUp restores stores, nonces and projections, but not boot or mount state. Moving W04j to its own host fixed the observed leak. Any future reboot test in this class would leak the same way. | Note. |

## Question-by-question

**1. Texts.**
- D1 r4 changes only the PREPARE row and adds a change map. No scope beyond option (a).
- D4 r5: the W14a row now carries "fresh" stopped source, "Cross one field at a time", the scratch-outside-OD-7 negative and the L4 reboot control. Its change map lists the oracle, negative, start/fixture-exit, live and successor cells, which are all the cells that changed. The new composed-subrow table reallocates only what the fixture cannot express: unlinks with no lawful publisher in this route (W04a–d), the authorized nonce unlink (B-0d), cross-device rename (L1), real equal-tuple recreation (L1/L4) and the signed verifier (B-5b/L4). Each has a reason.
- Producer contracts r6: §1.1 defines the formula, its term sources and the five checks at plan and apply; §4 binds the ordered `[allocation, required_fragments, required_inodes, fragment_bytes]` tuples and keeps available counters out of the digest; the B-5b/L3 paragraph records the READER obligation and the held fence on failure. Every term is measured or derived from the actual codec, except the namespace allowance (one fragment per file), which the text and report mark as a chosen allowance for L1 qualification. No term is supplied. Soundness fails only for the ledger predecessor growth (F-15) and the unstated policy-chain exclusion (A-8). Instance and scratch bounds are sound: each nonce is written to a temporary and renamed (one inode, one file), and J, A and the marker are each published once on this route with any predecessor already counted as used.

**2. Code.**
- `_prepare_capacity` (`gateb_entry.py:385–401`) checks custody (instance), the three scratch pins and the trusted ledger parent independently through `host.require_capacity`, which compares against `f_bavail`/`f_favail`. It runs inside the PREPARE attestation, so it runs at plan and again at the adapter's apply re-observation, under the ledger document with `check()` before and after.
- Refusal is `prepare_capacity_unproved`, raised before any effect. The plan/apply test checks no hook point and byte-equal stores for each location and counter. The late test checks a short ledger parent after durability confirmation and before the first writer cut.
- The capacity tuple is in the canonical PREPARE payload. The E23 test recomputes the digest independently, and K3 (omit it) is killed.
- No `supplied` capacity seam remains in `src`, `tests`, `ops-draft` or `tools`.
- F-10: `test_policy_dispatch_refuses_non_witness_plan` kills M4 on its oracle. F-11: `test_E23_prepare_attestation_requires_actual_acquisition_and_descriptor_session` kills M5 on both subtests. F-12: the capacity reason is distinct. `current_proof_required` is still renamed `stopped_source_unproved` for PREPARE, but the only route left to it is a missing system identifier, which is the right reason. F-14: the SC-1 test now snapshots the owner files around the held open and names the W04i changes: boot-state row, instance current boot, new publication ID and operation. Everything else is byte-equal.
- The non-preparing branch (`:419–431`) produces a PREPARE proof only where the model asks for one: the first intent, or a renewed intent from another descriptor session. Scratch renewals hold in the model (`interrupted_scratch_registration_descriptor_lost`), which matches r6's scratch bullet. K5 (no proof on renewal) is killed.

**3. F-13 ledger.** I checked these "met" lines against the test bodies:
- W04a–d, all four replacement cuts and both sync faults: `check_replacement_cuts`;
- W04e, all cuts: `test_W04e_…`;
- W04f, unlink and parent-sync fault: `publication-*` labels with an `after-unlink` fault;
- W04h, unlink parent-sync fault;
- W04j, double fault: the `tool.point` hits;
- W12/E15: `ordinary_restore`;
- W14b, capacity at plan and apply: main selector `:1191–1194`;
- W14c, capacity at RESUME apply: `:1373`;
- W16.3, 9-byte partial: `protected_transaction_held_by_b0d`;
- W16.5–7 and W16.8–10;
- W16.12 and W16.13: release/reacquire, then `interrupted_scratch_registration_descriptor_lost`;
- W18.4: stage fd and wrong scratch slot;
- W18.5: SC-1 asserts a higher generation and a changed filesystem;
- W18.8: generations 201–206 with only the live generation crossed;
- W18.6/9/10: `check_recreated_live` after intent and after INVENTORY;
- W18.1/11: rename with revalidate refusal, then the recreated directory.

All 16 exist with the claimed oracle and pass (run below). Held lines name L6a, B-5b/M2, L6, L5a, L6a/L6b, B-0d, L1, L4, E2, E.b or Gate C; each is the holder D4 r5 gives that cell. The ledger's own caveat (kills establish visible state, not power-loss durability) is accurate.

**4. The "isolated reboot fixture".** W04j is new in r3; it did not exist at `cfabe80`. Its first version ran inside the shared `EnrolledHost` class, rebooted the owner fixture, and left boot and mount state that setUp does not restore, so eight later enrolled tests refused. Codex moved it, unchanged in kind, into its own `BootReadinessHost` class. That class builds a fresh host through the same `build_host`, `simulate_kernel` and `enroll`. No other test's assertions changed with that move, and `EnrolledHost` has no other reboot. The move strengthens isolation and weakens nothing. The report also lists other oracle corrections made after seeing results. I checked each:
- E25 now expects `current_proof_required` and asserts RESCIND was selected. The old expectation depended on supplied evidence, and the deeper classifier is in the model suite.
- The late-capacity test provisions the ENROLL ledger lease, which the installed path already has.
- The SC-1 bookkeeping names the W04i records, which F-14 allowed.
- The codec oracle uses maximum widths, matching the formula's stated bound.

None of these weakens a protected property.

## Evidence

All runs used `nice -n 19 python -m tests` from W or from a scratch copy, with `R/.dev/env/bin` first in PATH, `PYTHONPATH=src` and the committed fixture binding. Load average was 5–8 on 32 cores.

| Run | Result |
|---|---|
| Candidate, W: `tests.test_gateb_integration tests.test_gateb_upgrade tests.test_fixture_host` | **81 passed, OK, exit 0** (29 integration, 49 upgrade, 3 fixture-host), 2019.7 s (wall 33 m 40 s) |
| Ledger peak computation (`$TMPDIR` script; actual codec and `_prepare_file_sizes`, no file effects) | V0 461 B; final 10192 B = reserve; rows 2967, 242, 404–418 (intents), 604–651 (registered), 302 (INVENTORY); demand 4 fragments; peak 5 fragments at the INVENTORY append (u = 4096) |
| Mutants, 11 runs in scratch copies (table below) | 8 killed, 3 survived (K7, K8, K9) |

Sentinel: the launcher prints the fixture `violations` file and exits 1 when one exists. The candidate run printed no violation entry and exited 0: **zero real-host probes**. No mutant log contained a violation entry. No `/tmp/upmspg*` and none of my scratch copies remain.

## Mutants

Each mutant is one exact replacement (asserted unique) in a fresh copy of `src`, `tests`, `ops-draft` and `tools` under `$TMPDIR`, removed after its run.

| ID | Guard changed | Oracle | Result |
|---|---|---|---|
| M4 | Policy branch executes any plan (prior survivor) | `test_policy_dispatch_refuses_non_witness_plan` | K (execute reached, no refusal) |
| M5 | PREPARE attestation lock/session check `if False:` (prior survivor) | `test_E23_prepare_attestation_requires_…` | K (both subtests: `Refused not raised`) |
| K1 | Skip the apply-time recheck (capacity memoized from plan) | capacity plan/apply test, late test | K (`external_ledger` f_bavail at apply: no refusal, PREPARE appended) |
| K2 | Ledger-parent demand checked on the instance descriptor | capacity plan/apply test | K (five-location set) |
| K3 | Capacity omitted from the canonical PREPARE payload | `test_E23_nonces_are_fresh_and_stable_through_apply` | K (digest differs) |
| K4 | Current ledger document omitted from the ledger bound | `PrepareCapacity` codec oracle | K (9731 ≠ 10192) |
| K5 | No PREPARE proof on a renewed intent from another session | `test_W14c_…` | K (no RESUME plan) |
| K6 | Capacity failure swallowed (`return ()`) | capacity plan/apply test, late test | K (15 failures) |
| K7 | Floor instead of ceiling per file | capacity, late and codec tests | **S** (F-16) |
| K8 | Renewed persistent intent not reserved | `test_W14c_…`, codec, capacity tests | **S** (F-16) |
| K9 | Namespace fragment per file dropped | capacity, late and codec tests | **S** (F-16) |

Codex's 15 kills (C1–C14, M4) are consistent with mine where they overlap: C5 with K2, C8 with K3 and C11 with M5. C9 is killed by breakage (N-4).

## Required repairs, ready for a brief

Numbering continues the prior reviews'.

- **F-15 (blocks the M exit; text, code and test).**
  - Producer contracts **r7** §1.1, "External ledger parent": replace "The largest replacement fits beside the current ledger" with a bound that budgets the grown predecessor at the last append. For example: fragments = ceil(F/u) + ceil((F − r_last − 1)/u) − ceil(V0/u) + 1, where F is the final document length, r_last the last reserved row and V0 the measured current document; or the simpler 2·ceil(F/u) + 1.
  - Change `gateb_entry._prepare_file_sizes` and `_require_prepare_capacity` to match. If the bound is expressed as two files, the ledger inode count must stay 1, because the temporary and visible files are never both new.
  - Add an oracle in `PrepareCapacity` that replays the reserved appends from the measured prefix and asserts max over k of [ceil(V_(k−1)/u) − ceil(V0/u) + ceil(V_k/u)] ≤ the demanded fragments, for u = 4096 and for a small u such as 512.
  - Rerun `UpgradeEntry.test_E23_capacity_held_…`, `test_E23_late_capacity_…`, `PrepareCapacity` and the E23/W14/W14c integration selectors.
- **F-16 (M tests; may land at E).** Add independent expected-fragment and expected-inode oracles for the five locations, and a renewal codec oracle. They must kill K7, K8 and K9 as written above.
- **F-17 (M code; may land at E).** Narrow the `try` in `_prepare_capacity` to the statvfs sample and `require_capacity`. Assert that a vanished pin path reports `target_allocation_unproved`.
- **A-7 (D4 r6 erratum; may land at E).** Name the holder for ledger cuts at nonce-intent, `registered` and INVENTORY appends: B-1 publisher-level evidence, or an M run.
- **A-8 (with F-15's r7).** State that policy-chain appends between PREPARE and INVENTORY are outside the pre-launch envelope and fail closed on the writer path, or budget them.
- **N-3, N-4, N-5.** Optional.

**M exit after F-15.** The integrator applies the F-15 change (or has Sol do it), then reruns the named selectors. A short delta check confirms the r7 text, the code and the new oracle. F-16, F-17, A-7 and A-8 may land at E, but F-16's K8 oracle is best done with F-15, because it touches the same function.

## Required statements

- **Material findings.** F-15 (Major), F-16, F-17, A-7, A-8 and N-3 to N-5, as above. No sub-agents or external tools were launched. The mutation runner and the ledger-peak computation were my own scripts under `$TMPDIR`.
- **Realized results or gate evidence.** Yes. I ran and reviewed fixture test and mutant results that are M exit evidence, and computed the ledger peak from the actual codec.
  - Null envelope, examined: the four candidate code files and their diff against `cfabe80`; the three text diffs against their predecessors; the M r3 report, including 16 sampled ledger lines; the ledger writer and `require_capacity`; the model's nonce-intent and binding-problem paths; the candidate 14 M row; 11 mutants; and the three-module candidate run.
  - Not examined: `tests.test_gateb_recovery`, `test_gateb_b2_classifiers` and `test_gateb_routing` (unchanged since `cfabe80`; Codex reports them passing); the protocol suite (hashes match); real-filesystem metadata and namespace behavior (L1); the READER full-demand check (B-5b/L3, by design); and a line-by-line audit of every integration-test line beyond the sampled selectors.
  - Materiality basis: the brief's five questions and candidate 14's M row.
- **More than one variant.** Yes: 11 single-change source mutants (one replacement each). Two reproduce the prior survivors; the other 9 target the new capacity guard and attestation, chosen from the brief's list and from the formula's terms. They were picked before any results; no mutant was added or dropped after seeing outcomes, and every run is reported. No analysis variant, data or held-out set is involved.
