# UPMS Gate B: delta check of M revision 4 (F-15 ledger-parent demand repair) and the M exit

18 December 2026 · Reviewer: Claude agent (cross-family), Anthropic, AI, Opus 5.5 · SSDP 7.2.1 (no task assigns another `protocol_version`) · D4 implementation and D4 text delta check · worktree `R/.dev/wt16m`, branch `upms-increment-16c-merged`, base `e753849`, candidate = uncommitted work. The code and texts were written by Codex (GPT-6.2 Sol). This check accepts nothing. It gives verdicts for the owner's and integrator's disposition.

## Verdict

- **M r4: PASS.**
- **M exit under candidate 14: met.** F-15, the only blocker named by the r3 delta review, is closed in text, code and tests. F-16, F-17, A-7 and A-8 are closed too, so nothing has to wait for E.
- **Producer contracts r7: accepted.** The ledger-parent formula is sound for every append on the route. The change map matches the diff against r6.
- **D4 witness table r6: accepted.** The A-7 holder is named, the cited B-1 test exists and covers the three append kinds, and the change map matches the diff against r5.
- **SERIOUS CHALLENGE: none.**
- Remaining items: two notes only (N-6, N-7 below). Neither blocks anything. Both may land at E or be left as they are.

## Inputs

| Input | SHA-256 |
|---|---|
| `R/.dev/wt16m/src/upms/gateb_entry.py` (candidate) | `b68cacc6c49575e680183bf02e828a25efff3130ba87e0987485d7315d587aef` |
| `R/.dev/wt16m/tests/test_gateb_upgrade.py` (candidate) | `755e173d4bda9149851e03e11eb6f10b1537c4c65ce49281520daa3945eca138` |
| `R/.dev/wt16m/tests/test_gateb_integration.py` (candidate) | `dcc4690e593df83f72b062e6363f68046fadea34603000d34db81faa4f37eba2` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r7_2026-12-18.md` | `c60e9c2f3cb95982b085abee6dad4d2321baae4c7de8520cd60de21c79e880e5` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md` | `34754c6dedc92e219cfc3b8cfa0f1a86a3f3505f826a025efcb0afd73d7cb8bd` |
| `R/.dev/wt16m/workplans/active/UPMS_Gate_B_M_Implementation_Report_r4_2026-12-18.md` | `9b050cbdf0a800529d5e59153857616853446ade42b261383bc2fc07fcb4fb75` |
| Predecessor: producer contracts r6 | `e099c15661b7750b83e89815c91e540a751004fb61ce61a1845496ee6af151a1` |
| Predecessor: D4 witness table r5 | `aa0db9ddc740fb8423d9c32c03b101e87f42c382c5d2f7592f3292328b5752a3` |
| Review being repaired: `UPMS_Gate_B_M_R3_Claude_Delta_Review_2026-12-18.md` | `829d58bdd2a48e437a4f40c06b7e6f0b67727972060f78fd1fd9d481d0ed27ed` |
| Brief `R/.dev/runs/s16cm4/brief.md` | `4c14101907b62f7ae8c7f0e26c05a1e8325428d6fdb0907b800784bd2391e96d` |
| My peak oracle script (scratch, `$TMPDIR/m4chk/peak.py`, removed after use) | `9b85a671378a58ad52164bd2b263372b020e0a8f82dab9126ddda5a4906f8981` |

The report's own file hashes match the files I checked. Both change maps bind the r6/r5 predecessors and the r3 review by the hashes above.

## Findings

### Blocking

None.

### Closed items from the r3 review

| ID | State | Evidence |
|---|---|---|
| F-15 (Major) | **Closed** | r7 §1.1 now demands `ceil(F/u) + ceil(P/u) − ceil(V0/u) + 1` fragments and one inode, where `V0` is the sampled document, `P` the predecessor at the INVENTORY append and `F` the final replacement. The code (`_prepare_file_sizes` returns `(V0, P)`; `_require_prepare_capacity` adds `ceil(P/u) − ceil(V0/u)` for the ledger parent only) is the same formula. Soundness: at append k the extra use above the sample is `ceil(V_(k−1)/u) − ceil(V0/u) + ceil(V_k/u)`; the lengths only grow along the route, so this is largest at the last append, which is exactly the demand minus the namespace fragment. My independent replay agrees (below): demand equals peak + 1 at nine fragment sizes on two routes, and covers all 182 intermediate recheck samples. The one-fragment-short test refuses at 5 available fragments (= payload peak) and at 4, and passes at 6, through the real guard and real `host.require_capacity`. |
| F-16 | **Closed** | The append-peak test now computes expected fragments and inodes for all five allocations from independently derived payloads, and the renewal test checks the reserve against the encoded route after a persistent `live` intent renewal. K7, K8 and K9 are killed on oracles (table below). |
| F-17 | **Closed** | The `try` now holds only the per-descriptor capacity calls. `ledger.check()`, `session.revalidate()` and the ledger-parent open sit outside it and keep their own reason. The new path-loss test displaces the live pin and the ledger parent after the last sample; both refuse as `target_allocation_unproved` before any writer cut, with stores byte-equal after restore. Reverting to the broad catch (X4) is killed. |
| A-7 | **Closed** | r6 W04a names B-1 `StoreFixture.test_W04a_RB01_each_modeled_append_kind_before_and_after_rename` for the cuts at initial and renewed nonce-intent, `registered` and INVENTORY appends. I read that test: it keys nonce intents by the classified operation (begin and resume), asserts 33 representative append kinds and runs all four cuts on each. |
| A-8 | **Closed** | r7 states that policy-chain appends are outside the pre-launch envelope, that a later check counts them in `V0`, and that a POLICY write failure fails closed on its writer path. |
| N-3 | Closed | r7 adds the missing r6 change-map row. |
| N-4 | Closed | The lock subtest now passes `copy(entry.lock)`, so C9 fails on the missing refusal rather than on an `AttributeError`. |
| N-5 | Closed as a note | `EnrolledHost` docstring now states the separate-host convention for reboot cases. |

### New notes (not blocking; may land at E or be left)

| ID | Location | Note |
|---|---|---|
| N-6 | r7 change map | The first paragraph of "PREPARE capacity (Q-1)" also changed ("pre-launch envelope covers the writes" became "envelope covers the normal migration writes"; "each allocation" became "the instance and each scratch allocation"). These follow from F-15 (the ledger parent now has its own formula) and A-8, and they sit in the mapped location "§1.1 PREPARE capacity", but the map does not itemize them. Cosmetic. |
| N-7 | `tests/test_gateb_upgrade.py` `PrepareCapacity` | The peak oracle replays one route shape (fresh prefix) and the renewal test checks only the reserve equality, not each append's peak on the renewed route. My replay covers the renewed route, three renewals deep, and finds no gap, and the formula's monotone argument does not depend on the route. A peak loop on the renewal route would make the committed tests carry that too. Optional. |

## Evidence

All runs: `nice -n 19`, `R/.dev/env/bin` first in `PATH`, `PYTHONPATH=src`, the committed fixture binding (`tests.fixture_host.ensure_bound`, a fresh temporary root per process). Load average was 5–6 on 32 cores at the start.

### 1. Independent peak replay (F-15)

A scratch script used the real record codec (`Chains(...).encode()` over the model's actual records) and the candidate's own `_prepare_file_sizes` and `_require_prepare_capacity`, with `os.fstatvfs` and `host.require_capacity` patched so no file was touched. It walks the model step by step and records the encoded document after each append.

- **Route A, fresh enrolled prefix, PREPARE through INVENTORY** (maximum-width session and object IDs): 15 appends, `V0` = 461 B, `P` = 9889 B, `F` = 10192 B. The reserve equals `F` exactly and the returned predecessor equals `(V0, P)`.
  - At u = 4096: peak at the INVENTORY append = 5 fragments; demand = 6 (5 + namespace). The r6 formula gave 4.
  - At u = 512: peak 39, demand 40 (r6: 21).
- **Route B, longer ledger:** owner-selected settings, PREPARE, the first `live` intent, then three crash-and-resume renewals (three extra intent appends). Sampled at the last restart, as the renewed-intent recheck does: `V0` = 4887 B, 13 appends to INVENTORY, `P` = 11104 B, `F` = 11407 B.
  - At u = 4096: INVENTORY peak 4, demand 5 (r6: 4).
  - At u = 512: peak 35, demand 36 (r6: 24).
- **Fragment sizes** 100, 257, 512, 1000, 1024, 3001, 4096, 8192 and 65536 B on both routes: demand = max over appends of the peak, + 1, every time. No shortfall.
- **Every intermediate state** of both routes used as a recheck sample (182 samples at u = 512 and 4096): demand covers the remaining route's peak + 1 every time. Zero short.

### 2. Candidate run

From W: `python -m tests tests.test_gateb_upgrade tests.test_fixture_host` plus the three integration tests that touch capacity: `EnrolledHost.test_E23_qualified_preflight_missing_and_PGDATA_pin`, `EnrolledHost.test_W14_W16_W17_W18_nonce_effects_and_inventory_under_one_reacquired_pin` and `EnrolledHost.test_W14c_W16_W17e_reacquisition_discards_visible_nonce_receipt`.

Result: **58 passed, OK, exit 0** (52 upgrade, 3 fixture-host, 3 integration), 1034.6 s (wall 17 m 15 s).

Sentinel: the launcher prints the fixture `violations` file and exits 1 if it exists. The run printed no violation entry and exited 0: **zero real-host probes**. The three fixture-host sentinel tests passed. No mutant log contains a violation entry. No `/tmp/upmspg*` directory and none of my scratch copies remain.

### 3. Change maps

- r7 against r6: the diff is the status line, the new r7 change map, one new row in the inherited r6 map (N-3), the first and third paragraphs of "PREPARE capacity", the rewritten "External ledger parent" bullet (F-15, A-8), and one sentence in the following paragraph (F-17). Nothing else changed. Every change is in a mapped location (see N-6).
- r6 against r5: the status line, the new change map and the W04a remainder cell (A-7). Nothing else changed.
- Tracked diff against `e753849`: only `gateb_entry.py`, `test_gateb_upgrade.py` and `test_gateb_integration.py` (docstring only). Untracked: only the three new workplans. At the end of my check, W also showed a modified `workplans/README.md` and a new `UPMS_Owner_Action_Gate_B_Swap_Off_2026-12-18.md`. I did not write them, they appeared during my run, and they are not part of this candidate; I did not review them.

### 4. Frozen set

`git -C W diff --stat e753849 --` over `src/upms/gateb_protocol.py`, `tests/test_gateb_protocol.py`, `ops-draft/upms-luks.sh`, `gateb_lock`, `gateb_host`, `gateb_adapter`, `gateb_ledger`, `gateb_owner_records`, `gateb_nonce` and `gateb_recovery`: **empty**.

## Mutants

Each mutant is one exact replacement in `src/upms/gateb_entry.py` (asserted unique) in a fresh copy of `src`, `tests`, `ops-draft` and `tools` under `$TMPDIR`, removed after its run. Selection run on each: `PrepareCapacity` (3 tests) and the `UpgradeEntry` plan/apply, late-confirmation and path-loss capacity tests. Every failure was an assertion failure; there were no errors and no sentinel violations.

| ID | Change | Killing oracle (first failure) | Result |
|---|---|---|---|
| K7 | Floor instead of ceiling per file | Five-allocation arithmetic: scratch `(1, 1, 4096) != (2, 1, 4096)`; ledger `(5,…) != (6,…)`; refusal test: not refused at 5 | Killed (10 failures) |
| K8 | Renewed persistent intent not reserved | Renewal reserve `(10192,) != (10597,)` | Killed (1) |
| K9 | Namespace fragment per file dropped | Same as K7 | Killed (10) |
| X1 | F-15 predecessor term dropped (`if False:`) | Peak `4 not >= 6`; refusal test not refused at 4 or 5 | Killed (8) |
| X2 | Floor instead of ceiling on the predecessor `P` | Peak `5 not >= 6`; guard tuple `5 != 6`; not refused at 5 | Killed (6) |
| X3 | One fragment less in the predecessor growth term | Same as X2 | Killed (6) |
| X4 | F-17 reverted: `ledger.check` and `revalidate` back under a broad `except OSError` | Path-loss test, both subtests: `'prepare_capacity_unproved' != 'target_allocation_unproved'` | Killed (2) |

Seven of seven killed. Codex's P1–P4, D17 and C9 overlap with X1, X2/X3 and X4.

## Required statements

- **Material findings.** None blocking. F-15, F-16, F-17, A-7 and A-8 are closed on the evidence above. Two notes, N-6 and N-7. No sub-agents were launched. My peak script and mutation runner were my own scratch scripts under `$TMPDIR`.
- **Realized results or gate evidence.** Yes. I ran and reviewed fixture test and mutant results that are M exit evidence, and computed ledger peaks from the real codec.
  - Null envelope, examined: the full code diff against `e753849`; both text diffs against their predecessors; the r4 report; the B-1 W04a test body; the peak replay on two routes, nine fragment sizes and 182 intermediate samples; seven mutants; the upgrade and fixture-host modules and three capacity integration tests.
  - Not examined: the rest of `tests.test_gateb_integration` (26 tests; the only change there is a docstring, and Codex reports them passing); the B-1 ledger module run (unchanged, cited only); the protocol suite (frozen, unchanged); real-filesystem allocation and namespace behavior (L1); the READER full-demand check (B-5b/L3 by design); concurrent POLICY appends (outside the envelope by r7).
  - Materiality basis: the brief's six questions and candidate 14's M row.
- **More than one variant.** Yes: seven single-change source mutants (three re-runs of the r3 survivors K7–K9, three of the F-15 fix, one of the F-17 fix), and one peak replay over two routes and nine fragment sizes. All were chosen before any result. None was added or dropped after seeing outcomes, and every run is reported. No analysis variant, data or held-out set is involved.
