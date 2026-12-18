# UPMS Gate B M implementation report · revision 4

18 December 2026 · SSDP 7.2.1 · D4 author evidence · Codex, OpenAI

Branch `upms-increment-16c-merged` in `R/.dev/wt16m`, based on `e753849c67661ad2e94315ee30950339dc54268f`. Owner decision Q-1, ratified 0.42 and the Candidate 14 M row govern this repair. The Claude r3 delta review identifies F-15 as the sole M exit blocker. [Q-1](UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md) [Candidate 14](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md) [Claude r3 delta review](UPMS_Gate_B_M_R3_Claude_Delta_Review_2026-12-18.md)

## File bindings

| Changed file, relative to `R` | SHA-256 |
|---|---|
| `.dev/wt16m/src/upms/gateb_entry.py` | `b68cacc6c49575e680183bf02e828a25efff3130ba87e0987485d7315d587aef` |
| `.dev/wt16m/tests/test_gateb_upgrade.py` | `755e173d4bda9149851e03e11eb6f10b1537c4c65ce49281520daa3945eca138` |
| `.dev/wt16m/tests/test_gateb_integration.py` | `dcc4690e593df83f72b062e6363f68046fadea34603000d34db81faa4f37eba2` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r7_2026-12-18.md` | `c60e9c2f3cb95982b085abee6dad4d2321baae4c7de8520cd60de21c79e880e5` |
| `.dev/wt16m/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r6_2026-12-18.md` | `34754c6dedc92e219cfc3b8cfa0f1a86a3f3505f826a025efcb0afd73d7cb8bd` |

The frozen model, owner tool, B-0b/B-1/B-2 implementation and tests, earlier workplans and review records retain their base contents. The three fixture launcher components were bound at `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` (`tests/__main__.py`), `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` (`tests/fixture_host.py`) and `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` (`tests/gateb_site/sitecustomize.py`). These paths are within `.dev/wt16m` relative to `R`.

## Disposition and evidence

| Item | Repair and discriminator |
|---|---|
| F-15 | Producer contracts r7 §1.1 and the M guard charge `ceil(F/u) + ceil(P/u) - ceil(V0/u) + 1` fragments and one inode. `F` is the final replacement, `P` the grown predecessor at INVENTORY and `V0` the sampled visible prefix. The first two charges are rounded independently. The sample already accounts for `V0`. Fragment demand is maximal at the final append because the two document lengths grow monotonically along this route. `PrepareCapacity.test_E23_ledger_reserve_covers_every_encoded_append_peak` encodes every prefix of the enacted model route and checks each replacement peak at 4096 and 512 bytes per fragment. The 4096-byte witness has a five-fragment payload peak and a six-fragment demand with the namespace allowance. `PrepareCapacity.test_E23_ledger_capacity_refuses_one_fragment_below_encoded_peak` uses the actual guard, fixture directory pins and real `host.require_capacity` with controlled counters. It refuses at four and five available fragments and accepts at six with one inode. The ledger bytes are identical before and after. P1–P4 kill undercharging, overcharging and the two-inode variant. |
| F-16 | The same append-peak test independently derives per-file payload sizes from the canonical projections and nonce width, then asserts exact fragments and inodes across all five allocations. It kills K7 and K9. `PrepareCapacity.test_W14c_ledger_reserve_includes_encoded_persistent_intent_renewal` crosses from an older descriptor session into the OD-7 persistent `live` resume and encodes both the renewed intent and the route through INVENTORY. The K8 mutation drops 405 bytes from the modeled final replacement and fails the exact length oracle. |
| F-17 | Only the allocation-unit sample and capacity calls translate their errors to `prepare_capacity_unproved`. `UpgradeEntry.test_E23_capacity_path_loss_refuses_as_target_allocation_unproved` separately displaces the live pin and ledger parent after the final sample in the installed upgrade path. Each refuses as `target_allocation_unproved` before a writer cut, with equal stores after restoration. D17 revives the broad catch and is killed on the diagnostic oracle. The existing E23 plan/apply and late-confirmation tests still cover capacity failures. |
| A-7 | Witness table r6 W04a names B-1 as the holder of all four publisher cuts for initial and renewed nonce-intent, `registered` and INVENTORY appends. This cites the committed `StoreFixture.test_W04a_RB01_each_modeled_append_kind_before_and_after_rename` evidence. The B-1 module was outside the requested rerun. |
| A-8 | Producer contracts r7 §1.1 assigns independently dispatched POLICY appends to the existing policy writer and failure path. The PREPARE route counts the observed policy chain as part of `V0`. Its bound assumes the chain stays fixed during that route. This is a text erratum verified against the policy dispatch and ledger publisher. |
| N-3 | The r7 change map itemizes the r6 stopped-source wording and D1 r4 reference. Verified by predecessor diff. |
| N-4 | `UpgradeEntry.test_E23_prepare_attestation_requires_actual_acquisition_and_descriptor_session` passes a copy of the held acquisition with the same identity. C9 reaches the assertion and fails because the expected refusal is missing. |
| N-5 | `EnrolledHost` now documents the separate reboot fixture convention. Existing W04j and SC-1 reboot cases retain their per-test host construction. |

## Scratch mutation runs

Each row is a single exact replacement in a fresh scratch copy with the committed fixture binding. Exit 1 accompanied the named assertion failure in each run.

| ID | Single change | Distinguishing oracle | Result |
|---|---|---|---|
| K7 | Floor each new payload before adding its namespace fragment. | Five-allocation arithmetic. A one-file scratch demand is one fragment instead of two. | Killed |
| K8 | Omit the renewed persistent nonce intent. | The renewal reserve is 10,192 bytes against 10,597 codec bytes. | Killed |
| K9 | Drop the namespace fragment per file. | Five-allocation arithmetic. Instance demand is six fragments instead of twelve at 4096 bytes. | Killed |
| P1 | Omit the grown predecessor from the ledger guard call. | The actual guard admits four fragments, below the codec peak. | Killed |
| P2 | Round the predecessor's byte difference once. | Exact 4096-byte arithmetic produces seven fragments instead of six. | Killed |
| P3 | Charge the grown predecessor without credit for the sampled prefix. | Exact 4096-byte arithmetic produces seven fragments instead of six. | Killed |
| P4 | Charge a second ledger inode for the already-visible predecessor. | Exact 4096-byte ledger demand contains two inodes instead of one. | Killed |
| D17 | Classify post-sample path revalidation `OSError` as a capacity failure. | Lost paths produce the wrong reason. | Killed |
| C9 | Drop the acquisition object identity predicate. | Same-identity copy is erroneously accepted. | Killed |

## Runs and sentinel

The command below runs from `.dev/wt16m` relative to `R`, with `R/.dev/env/bin` first in `PATH`, `PYTHONPATH=src` and the committed fixture binding. The protocol helpers serve as codec trajectory fixtures in the upgrade tests. No protocol suite or full suite was selected.

```sh
nice -n 19 python -m tests tests.test_gateb_integration tests.test_gateb_upgrade tests.test_fixture_host
```

| Run | Result |
|---|---|
| Three-module regression above | 84 passed in 1980.134 s, exit 0. The run selected 29 integration, 52 upgrade and 3 fixture-host tests. |
| Final focused capacity selectors | Seven passed in 102.832 s, exit 0. Selected `PrepareCapacity` and the `UpgradeEntry` plan/apply, late confirmation, path-loss and acquisition/session checks. |
| Nine scratch mutant selectors | Nine killed. All produced the expected assertion failures without sentinel violations. The runner removed every scratch copy. |

The initial scratch-pin rename triggered the existing aggregate readiness check before that pin's own lookup. The revised test removes the first pin (`live`) to exercise the raw path error and checks the ledger parent separately. The first isolated cutoff run also exposed a group-writable fixture lock directory under the inherited umask. The test now scopes umask `022` to that fixture and passes through the real lock helper.

The launcher reported zero real-host probes. It returned exit 0 without a `violations` entry. All three fixture-host sentinel tests passed, including the isolated negative controls that intercept protected-root operations before the underlying call. The focused runs and all nine scratch mutant runs also emitted no sentinel violations.

## M exit and null envelope

**Candidate 14 M exit** · F-15 is closed in the author evidence. The enrolled route through INVENTORY and the focused capacity selectors pass. The exit is ready for Claude's independent delta check of the r7 formula, implementation and capacity oracles.

Material findings were the missing ledger predecessor growth and the diagnostic scope of the capacity guard. No new upstream `SERIOUS CHALLENGE` arose. The author evaluated one implementation baseline and nine single-change source mutants. The tests examine deterministic codec sizing, the normal migration append peaks, the persistent intent renewal, the before-effect refusal and acquisition/path diagnostics. The input cases are fixture trajectories with controlled allocation units and availability. No statistical fit or held-out dataset is involved.

L1 retains actual target-filesystem allocation and namespace behavior, including metadata and contention. B-5b/L3 retain qualified-profile READER capacity, and later stages retain actual launch, real reboot and power-loss durability. The independent POLICY writer path is outside the pre-launch size envelope. These runs supply fixture gate evidence within those boundaries. All changes are uncommitted for Claude's integration and independent delta review.
