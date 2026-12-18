# UPMS Gate B: review of B-5a revision 2 (Part 0) and stage M (integration)

18 December 2026 · Reviewer: Claude agent (cross-family) · SSDP 7.2.1 · D4 implementation review with SERIOUS CHALLENGE judgments. The authors are Codex (GPT-6.2 Sol). Claude cannot accept its own text, and this record accepts nothing; it is review evidence for the integrating session and the owner.

Candidate: the uncommitted work in `R/.dev/wt16m` (branch `upms-increment-16c-merged`) on top of HEAD `52c5600`. The code base is `aeed328`. Paths below are relative to `R/.dev/wt16m` unless they start with `R/`.

## Inputs

| File | SHA-256 |
|---|---|
| `src/upms/gateb_entry.py` (candidate) | `e99b1173776cbd4020129ffa33f72177ba38a9d7f489e2aff2a7fb8c5a04ad92` |
| `src/upms/upgrade.py` (candidate) | `2187bf2fb8a471467b2ef203c3e0c600a27fc5534e7e8da8b77579eadac30a3d` |
| `tests/__init__.py` | `cab6c3bcd929d318a6f98c1bd427f05d0f55bbbe104b989b447dc1e5849d5c79` |
| `tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `tests/test_fixture_host.py` | `52490011fa44ea5f75bfe5e9c05c5e357b3407b6035f0709dc70603855c11509` |
| `tests/test_gateb_upgrade.py` | `d01d936b153631be8cba889776622bb88e8fc3415d62515beb187bdf41f8b4a0` |
| `tests/test_gateb_integration.py` (new) | `fa348fa04d6440d884e67238b8b2ceb17d7bd807ed5307cca03ac0a41a763974` |
| `workplans/active/UPMS_Gate_B_B5a_Implementation_Report_r2_2026-12-18.md` | `1cd13971643228880d7cf3c9f71a86b28e691194cc5fbcef66a309bc68cc2b3e` |
| `workplans/active/UPMS_Gate_B_M_Implementation_Report_2026-12-18.md` | `855eab9f411bad29c32776beee96e92c3e52e4ae679968d67869b3d27810814f` |
| `R/.dev/runs/s16cm/brief.md` | `479fc45f04fedfe6bb7ee51fa0bcd2ca614e2d4897ae10bf6e3d1d970ee4f516` |
| `workplans/active/UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md` | `d57ad31cd03c6e373cdb90fb166d40d3d5eca8a95c0644f2f221968bf4ed1680` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md` | `58ab2bd15645bbd72c5924b2fad339de948ec81e512757570560cdce18bdcff5` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md` | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (ratified) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| `src/upms/gateb_protocol.py` (round 11i, frozen) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` (frozen) | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `ops-draft/upms-luks.sh` (owner tool, frozen) | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `src/upms/gateb_first_write.py` (unchanged since `aeed328`) | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` |
| `src/upms/gateb_adapter.py` (frozen) | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |

**Frozen files.** `git diff --stat aeed328` over `gateb_protocol.py`, `test_gateb_protocol.py`, `ops-draft/upms-luks.sh`, the seven B-0b/B-1/B-2 modules (`gateb_lock`, `gateb_host`, `gateb_adapter`, `gateb_ledger`, `gateb_owner_records`, `gateb_nonce`, `gateb_recovery`) and their seven test modules is empty. The model and model-test hashes match. I therefore skipped the 35-minute protocol suite.

## Verdicts

- **Part 0 (B-5a revision 2): PASS.** F-1 to F-4 and P-1 to P-4 are closed. Each code repair has a test that fails when the repair is removed (14 of my 17 Part 0 mutants killed; the 3 survivors are the explained N02 pair below). Two Minor notes, neither blocking: F-8 (report wording for N02) and F-9 (unreported swallowed probes under plain `python -m unittest`).
- **M: NO-PASS (held).** The composition that exists is sound and honestly reported, and most of the row is met at fixture scope. But the E23 PREPARE positive, the W12 settled-prepared positive, the prepared-route W14/W16/W18 enrolled witnesses and the owner-first receipt item cannot be credited. **The M exit cannot be met without one owner decision (the PREPARE capacity reading, Q-1) and two D4 text amendments (A-2, A-3).** It also needs three M code repairs that current authority already covers (F-1 to F-3). One of them, the registration-nonce producer (F-1), is a missing producer that Codex did not name as a challenge.

## SERIOUS CHALLENGE judgments

### Challenge 1. E23 PREPARE: no qualified capacity input, no PREPARE attestation producer, and different descriptor sessions

**(1a) Capacity. A real conflict in the bound texts. It needs an owner reading of ratified 0.42 and then a D4 amendment. It blocks the M exit.**
- The model's PREPARE check is named `stopped_source_locks_and_capacity` (`src/upms/gateb_protocol.py:74`). D1 r3 PREPARE requires S to verify "pinned topology and capacity" (D1 r3:90). Ratified 0.42 §B5.2–§B5.4 (lines 189–195) defines capacity as remaining worst-case demand. That demand is built from the profile's independent bounds on instance bytes and object count and from failure-state amplification, measured and scaled. It is compared with `statvfs` availability "before each allocation and each write phase".
- 0.15 (line 5) says "zero qualified profiles". M2 (line 38) requires a measured exclusive capacity envelope for the qualified profile.
- Producer contracts r4 §1.1 (line 82) defines only the stopped-source half of the S PREPARE proof. No B-0c text defines where PREPARE's demand comes from.
- D4 r3 W26 places the capacity guard at "each real allocation and writer" at B-3/B-5b and L3 (line 222). Those come after M.
- Yet D4 r3 W12/E23 (line 149), W14a–c (lines 163–165, "lock and capacity preflight at plan/apply") and candidate 14's M row (line 191) require a lawful, genuine PREPARE at M. Candidate 14's L1 row (line 227) also requires a "preparation through a transaction that stops before any launch".
- R14's placement rule (candidate 14 §2) puts a witness at the earliest exit where all its real producers exist, so it cannot place the genuine PREPARE at M. A supplied demand earns classifier credit only (candidate 14:149).
- Codex's control calls `host.require_capacity` with a demand of one block and one inode (`tests/test_gateb_integration.py:246–252`). That is correctly labeled a control.

The defect is not in the code. It is the missing definition of PREPARE's demand, and it rests on how "remaining worst-case demand" in a ratified text is read. Precedent: the §B7.2 reading went to the owner. **Owner:** the owner decides (Q-1); a D4 amendment follows (A-1).

**(1b) PREPARE attestation producer. A local gap, fixable in M code, partly waiting on A-1.**
- The installed path produces only the FIRST attestation (`src/upms/gateb_entry.py:246–256`).
- The stopped-source and lock halves of the PREPARE proof are fully defined: producer contracts r4 §1.1 for the measurement and §4 for canonical digest content. M code can and should produce them now (F-2). The capacity half follows A-1.

**(1c) Different descriptor sessions for PREPARE and INVENTORY. A local D4 witness-table defect, not a safety conflict. Owner: a D4 amendment (A-2). After A-2 it does not block M.**
- D3 r4 E23 (line 110) says "PREPARE ends the fresh attempt action". So the installed route always reaches its first registration intent in a new acquisition and descriptor session.
- In the owner-selected profile that is the lawful OD-7 first intent for persistent roles. For scratch before its intent, 0.42 §B1.4 (line 122) allows "a fresh preflight with empty nonce paths". The composed test registers all six roles that way (`tests/test_gateb_integration.py:743–893`).
- D4 r3 W14a, the "first uninterrupted intent" on the descriptor held since the capture, is allocated "M enrolled". No installed entry can reach it.
- The "same pinned session through … INVENTORY" sentence in the brief comes from Codex's own B-5a gap list (B-5a report:127), not from bound authority.

### Challenge 2. Owner-first policy receipt is not durable before taint and guard. Reproduced. The conflict is in R13 r6's text; the code follows the normative model.

**Reproduced.**
- `test_W04h_RB02_owner_first_policy_witness_and_backchecks` passed in my run. It asserts that at `persist_generation_taint-manifest-after-parent-sync` the manifest has a tainted generation, a raised guard and no receipt (`tests/test_gateb_integration.py:476–483`).
- I also ran the round 11i trajectory in-process: owner incident → S `record_policy_witness` → three `persist_generation_taint` steps → `clear_policy_guard`. Taint is visible with the guard raised and `policy_projected == ()` for three durable steps. Only `clear_policy_guard` adds the receipt (`gateb_protocol.py:1077–1093`).
- In the owner-first order the guard is raised at `record_policy_incident` (`:2313–2325`), before the S witness row even exists. A receipt bound to that row's digest therefore cannot be durable "at or before" guard visibility.
- Supervisor-first is different: `PROJECT_POLICY` writes the receipt in the same step that raises the guard (`:1921–1927`).

**Judgment.**
- R13 r6's `policy_receipt` row (line 114: "O-only publication durable at or before projected guard/taint state is visible") is consistent with the model only for the supervisor-first projection.
- For owner-first it contradicts round 11i, which candidate 14 §1 makes normative for §B6.3.
- D4 r3 RB02 (line 292: "Receipt durable at/before projection and guard clear") agrees with the model in both orders.
- The owner tool (`ops-draft/upms-luks.sh`) follows the model, so no B-0b correction is needed.
- Safety holds at the cut: readiness is withdrawn and the guard is raised, so ordinary entry stays held. Codex's test shows this.

**Route:** an R13 r7 erratum (A-3), Sol writes and Claude reviews. No owner decision and no owner-tool change. It blocks crediting the M item "receipt durability before or with projection visibility" only until A-3 is reviewed. After that, the existing test, reworded (F-6), meets the item for both orders.

### Challenge 3. The installed supervisor path supplies no policy incident attestation. Not a SERIOUS CHALLENGE: a local M code gap inside current authority. It blocks the M exit as a repair (F-3).

- R13 r6 "Supervisor-first witness" (lines 168–175) fixes the entry (the in-process S reconciliation entry), the preconditions, a stable incident identifier that is never reused, and the seven-probe sample with one supervisor POLICY digest in the incident scope.
- Producer contracts r4 §4 (line 112) fixes the canonical digest rules, and §5 (line 133) the scope ("S exact incident proof").
- D4 r3 W24a/W24b (lines 219–220) allocate the actual safety branches to "M/E.b".
- Today `_measure` samples policy but never sets `policy_incident` or produces a POLICY attestation (`src/upms/gateb_entry.py:246–263`). `reconcile_gate_b` executes only projection operations (`src/upms/upgrade.py:505–508`).
- The integration test computes its own digest, `sha256(_record_bytes((incident, statuses)))` (`tests/test_gateb_integration.py:431–436`). That is not the §4 domain encoding. Codex labels it correctly as seam credit.
- **Owner:** M code (Sol) in `gateb_entry`/`upgrade`. Optional A-4 pins the payload field list in the producer-contracts r5 already queued for SC-1.

## Findings

### Major (M; block the M exit)

| ID | Location | Finding | Route |
|---|---|---|---|
| F-1 | `src/upms/gateb_entry.py:246–263`; `tests/test_gateb_integration.py:236, 254` | **No registration-nonce producer on the installed PREPARE path.** 0.42 §B1.4 (line 122) requires each prepared binding to carry a fresh nonce of 32 random bytes. The model refuses PREPARE without `evidence.nonces` (`fresh_registration_nonce_required`, `gateb_protocol.py:877–879`). No module under `src/upms` supplies `nonces`; I searched for `nonces`, `secrets`, `token_bytes` and `urandom`. The fixture supplies `sha256(role)` constants. So every prepared-route nonce in M's W14/W16/W18 evidence is a supplied value. The exit table says "actual durable R13 nonce effects with a supplied PREPARE attestation" and does not say the nonce values are supplied too. Constant values would also refuse at a second attempt. | M code (F-1 below) |
| F-2 | `src/upms/gateb_entry.py:248–256`; `src/upms/upgrade.py:481–490` | No PREPARE attestation producer (Challenge 1b). | M code now, capacity after A-1 |
| F-3 | `src/upms/gateb_entry.py:261–263`; `src/upms/upgrade.py:493–515` | No installed S POLICY producer (Challenge 3). | M code |

### Minor

| ID | Location | Finding | Route |
|---|---|---|---|
| F-4 | `tests/test_gateb_integration.py:538–554` | **The configured-PGDATA guard has only a reason-sensitive oracle.** With C01 (guard removed), the E23 PGDATA test still sees a refusal: PREPARE has no proof, so the guard is not what stops the effect. My scratch probe adds `supplied_prepare` and points PGDATA at the stage role. It passes on the candidate (10.4 s). With C01, the real `upms upgrade` returns status 0 (`{"applied": [], …}`) instead of refusing. The guard is correct, but only a test with an otherwise admissible PREPARE shows that it prevents the effect. | M test |
| F-5 | `src/upms/gateb_entry.py:319` | **The readiness-absent dispatch filter has no killing test.** Mutant X3 executes any plan in the readiness-absent branch of `_Entry.reconcile`, not only `PROJECT_OWNER_DISPOSITION`. It survived the two policy tests and all 73 tests of `tests.test_gateb_upgrade` plus `tests.test_gateb_routing`. The model probably plans nothing else without readiness, so this may be equivalent. R12 still makes the filter a gate. | M test, mirroring B-5a's N25 test at `tests/test_gateb_upgrade.py:624` |
| F-6 | `tests/test_gateb_integration.py:481–483` | The comment calls the owner-first outcome a "frozen B-0b ordering gap". Under the model it is the lawful order (Challenge 2). | Reword after A-3. Assert the model order as the positive oracle. |
| F-7 | M report "Fixture and boundary inventory" and exit rows | **Inventory wording.** The exit table says "no shimming of adapter or ledger effects", but `adapter._different_filesystems` is patched. That patch replaces a check, not an effect, and the inventory does call external-filesystem separation a fixture fact. Two other points are missing from the W18 rows: `host.directory_object_witness` returns the constant generation 123 for every role (`tests/test_gateb_integration.py:163`), and the nonce values are supplied (F-1). Codex does list the generation-change and recreated-directory cuts as remaining. | Report revision |
| F-8 | B-5a r2 report, mutant row N02 | **N02 is a redundant pair.** Removing `head.attempt == 1` alone survives. Removing `history.phases == (head,)` alone also survives. Removing both is killed by `test_FW01_second_attempt_after_never_started_release_is_unknown`. Each guard covers the other on that trajectory, which is the same kind of equivalence argued for N03. | Report wording only |
| F-9 | `tests/fixture_host.py:39–44` | **Swallowed probes are not reported under plain unittest.** Under `python -m unittest`, the P-4 binding is installed and a probe is blocked. But a swallowed probe is not reported: my probe module exited 0 there and 1 under `python -m tests`, with five entries. Nothing touched the real host. | Optional: an `atexit` check of the violations file in `ensure_bound`, or a documented rule that only the launcher reports |

**Note for the SC-1 task (not this candidate).** `_bind(disposition_only=True)` refuses `recovery_copy_allocation_unavailable` when a current manifest row is missing (`src/upms/gateb_entry.py:169–170`). Test `tests/test_gateb_upgrade.py:694` asserts that refusal. A missing owner row is a record defect, not a missing mount, so this probably survives the owner's §B7.2 reading. The producer-contracts r5 work should still check it against "Yes, only those".

## Part 0 closure

| Item | Evidence | Status |
|---|---|---|
| F-1 PREPARE stopped-source hold | Four required tests, plus an identifier changed after planning (`tests/test_gateb_upgrade.py:504–561`), each with a supplied proof and byte-compared stores. Mutants: F1-plan killed by all three missing/PID/running tests. F1-exec and F1-cmp killed by an exact-reason failure: the adapter's whole-live comparison would still refuse, as `target_allocation_unproved`. The PID-appearing case checks the first measurement itself (N01 killed). | Closed |
| F-2 kill tests | Reproduced N01, N04, N06, N13, N19, N25 and N27: all killed by the named tests. N02 see F-8. | Closed |
| F-3 launch guard | Attempts are recorded to a file and failed in cleanup. A positive control swallows a real `subprocess.run`. Mutant F3-guard killed. | Closed |
| F-4 report | The r2 report qualifies the E23 sentence. | Closed |
| P-1 | Absolute PYTHONPATH and a foreign-cwd grandchild test. Mutant P1-abs killed. | Closed |
| P-2 | Wrappers registered in the `os.supports_*` sets. The child asserts `shutil.rmtree.avoids_symlink_attacks`. Mutant P2 killed. | Closed |
| P-3 | My scratch test swallows `listdir`/`scandir`/`statvfs` on `/mnt/upms`, and `listdir`/`scandir` on the other two roots. The launcher exits 1 and logs all five. The extended child test covers 21 calls × 3 roots. Mutant P3 (drop `os.scandir`) killed. | Closed |
| P-4 | `import tests` installs the binding: `gateb_entry._paths().run` lies under the fixture root. `python -m unittest tests.test_daemon.FailedStart` ran bound and passed. | Closed (F-9 optional) |

## Exit-evidence check against the M row (candidate 14:191)

| M row item | My check | Status |
|---|---|---|
| One enrolled host via B-0b owner tool (stub) and B-4 enrollment, fixture keys | Genuine. The owner script is byte-identical to the frozen file and runs as `bash upms-luks.sh --stub ROOT authorize/activate` in separate processes. S ENROLL runs through `cli.main(["upgrade","--enroll"])` → `upgrade.enroll` → adapter. The live role is a real PG16 `initdb`. Key material comes from the owner fixture shims and the scratch `dev/urandom`. The S-side kernel facts are patched in-process (`simulate_kernel`), as the report states. | Met (fixture) |
| Both actor orders for each shared operation; lock through sync and readback; fresh observations | Enrollment: both orders with nonblocking opposite-actor probes at the sync and readback cuts (C12 not reproduced). Policy: both orders reach durable records, but the S POLICY digest is supplied. | Partial: F-3 |
| Mixed-protocol refusal | S protocol mismatch, stores byte-equal | Met |
| Owner-effect plan invalidation | Withdrawn, stale and both conflict orders after a valid activation plan, stores unchanged | Met for FIRST |
| Same-digest reproduction through restart and reacquisition | FIRST across O AUTHORIZE, S CLI and O ACTIVATE processes. C10 and C11 killed. | Met for FIRST; the rest held under R14 (correct) |
| W17 composed with omission controls | B-2 classifier controls plus the W14c stale-receipt control | Partial, correctly labeled |
| Composed rollback with B-2 and B-5a producers | Real A/J/marker with whole-ledger rollback → `custody_residue_without_attempt`. Real copy detection leaves the copy intact. On a supplied-preflight prefix. | Partial (Q-1/A-1, F-1, F-2) |
| §B6.7 classifier controls, missing enrollment | `SuppliedCuts`, and W10 with a missing owner line at the real entry (C02 killed by the launch trap) | Met |
| Receipt durability; back-checks both ways; serials with missing bodies | Supervisor-first met. Owner-first is lawful under the model (Challenge 2). Back-checks and serial-ahead present. | Held on A-3, then met |
| Prepared-route W14, W16, W18 enrolled | Real effects, but the PREPARE proof and the nonces are supplied | Held (Q-1/A-1, F-1, F-2) |
| Enrolled-instance negative per D3 entry | Broad W12 sweep with `first_effect` traps and stores unchanged. Prepared inputs supplied where needed. | Partial, as reported |
| E23 lawful PREPARE through `settle_prepared`, ordinary held | Real CLI; the PREPARE is only lawful with the supplied proof. C03, C06 and C07 killed. | Held (Q-1/A-1, F-1, F-2) |
| W12 settled-prepared positive through INVENTORY | Real B-5a absence and real INVENTORY under a reacquired session. X6 killed. | Held as above. A-2 fixes the session question. |
| Endpoint | INVENTORY reached, then the CLI refuses READER with `protected_transaction_held_by_b0d` | Met |
| W04, W12 early branches, W10 composed | As reported | W10 met. W04 and W12 partial. |

**Over-claim check.** None of the report's "Met" claims is wrong. Two statements need correcting (F-7): "no shimming" overlooks `_different_filesystems`, and the W14/W16/W18 rows omit the supplied nonces. Supplied inputs are otherwise labeled as supplied. **Real-host reach.** Every launcher run reported zero sentinel entries. The only entries came from my deliberate probe, which the guards blocked before any system call.

## Evidence

All runs used `nice -n 19`, the `R/.dev/env` interpreter and the committed launcher. The machine has 32 cores; load average was 3.5–4.8.

| Run | Result |
|---|---|
| `tests.test_fixture_host tests.test_gateb_upgrade` (candidate) | 40 passed in 155.4 s; launcher exit 0, no sentinel entries |
| `tests.test_gateb_integration` (candidate, `-v`) | 18 passed in 811.9 s (13 min 32 s); exit 0, no sentinel entries |
| `tests.test_gateb_upgrade tests.test_gateb_routing` with mutant X3 | 73 passed in 203.0 s (survivor) |
| P-3 probe module, launcher / plain unittest | launcher exit 1 with 5 logged probes / unittest exit 0 (F-9) |
| `python -m unittest tests.test_daemon.FailedStart` from a foreign cwd | 1 passed, bound |
| Round 11i owner-first trajectory (in-process, no files) | guard raised, taint visible, no receipt for three durable steps |
| PGDATA probe (F-4), candidate / C01 | passed in 10.4 s / failed: upgrade exit 0 instead of 3 |

**Not run:** `tests.test_gateb_b2_classifiers`; the protocol suite (frozen, hashes match); PostgreSQL-backed regression modules; any HEAD comparison. Codex's HEAD-versus-candidate totals stay implementer evidence. PostgreSQL `initdb` ran inside the fixtures. No server was started. I created no `/tmp/upmspg*`, and none existed afterwards. All scratch trees under `$TMPDIR/mrev` and the fixture roots my killed run left behind were removed.

## Mutants

Each mutant is one exact replacement in a fresh scratch copy of the candidate (`src`, `tests`, `ops-draft`, `tools`) under `$TMPDIR`, run against the named tests. K = killed, S = survived. "(reason)" means killed only by an exact-reason assertion while a different refusal still prevented the effect.

| ID | Guard changed | Oracle | Result |
|---|---|---|---|
| F1-plan | `upgrade.py:544–546` nonempty identifier before plan | three E23 stopped-source tests | K (UpmsError not raised ×3) |
| F1-exec | execute uses `observe`, not `observe_stopped_source` | identifier changed after planning | K (reason) |
| F1-cmp | identifier comparison disabled at plan and execute | same + PID-appearing | K (reason) |
| N01 | post-read `_no_pid` in `stopped_system_identifier` | PID appears during measurement | K |
| N02 | `head.attempt == 1` only | second attempt after release | S (paired with N02c) |
| N02c | singleton phase history only | same | S |
| N02b | both | same | K |
| N04 | settled-row requirement | stage fence without settled row | K |
| N06 | final namespace recheck | namespace loss after target recheck | K |
| N13 | readiness recheck in disposition chain observation | readiness appears during pin measurement | K |
| N19 | cross-role chain agreement before session | assert no `descriptor_session` call | K |
| N25 | readiness-present projection filter (`and`→`or`) | non-projection plan not executed | K |
| N27 | `_require_no_capture_retry` call | capture retry surfaces hold | K |
| F3-guard | cleanup check replaced by deactivation | swallowed-launch positive control | K |
| P1-abs | abspath of inherited PYTHONPATH | foreign-cwd grandchild | K |
| P2-supports | `os.supports_*` registration | `rmtree.avoids_symlink_attacks` child | K |
| P3-audit | drop `os.scandir` from audited events | stripped-environment child | K |
| C01 | configured PGDATA samestat live pin | E23 PGDATA test | K (reason); see F-4 |
| C02 | ledger with missing owner line | W10 | K (launch trap: `admit`) |
| C03 | J removed from `_PROJECTIONS` | E23 prepared | K |
| C06 | `SETTLE_PREPARED` removed | E23 prepared | K |
| C07 | first-write observer bypassed in `_upgrade_observer` | E23 prepared | K |
| C10 | pending-line FIRST attestation | W10 | K |
| C11 | S ENROLL planned but not executed | W10 | K (missing ledger row) |
| C14 | adapter requires a measured violation | supervisor-first clean sample | K |
| X2 (own) | `_upgrade_observer` measures without configured-live and inventory | E23 PGDATA test | K (reason) |
| X3 (own) | readiness-absent branch executes any plan | both W04h tests; also upgrade + routing | S (F-5) |
| X6 (own) | prepared head re-selects PREPARE, not INVENTORY/READER | W14/W16/W18 endpoint | K |

28 distinct mutants: 25 killed (4 of them only by reason), 3 survived (the explained N02 pair, and X3). Of Codex's 34 claimed kills I reproduced 18: 10 from B-5a r2 and 8 from M.

## Required repairs and amendments, ready for a brief

Numbering is new to this review.

**Owner question Q-1 (before A-1).** For the pre-launch Gate B route (M, L1, L2), should PREPARE's capacity preflight check either:
- **(a)** only the demand of the writes PREPARE through INVENTORY can make (ledger records and reserve, nonce files, projection files), with the full profile-scaled worst-case demand checked at READER before any allocation-using write; or
- **(b)** the full profile-scaled demand, which moves the genuine E23, W12, W14–W18 positives and L1/L2's prepared route until a qualified capacity profile exists?

Reviewer's recommendation: (a). Its cost: an attempt that later fails the READER check stays fenced, with ordinary service held, until Gate A's lawful ABANDON exists. On L1's disposable host that is acceptable. The owner may also prefer (b).

- **A-1 (D4: producer contracts r5 §1.1 and D1 r4 PREPARE, after Q-1).** Define the PREPARE capacity input: the demand formula and its source, per allocation (instance and the three scratch roles) and for the ledger parent. Check it through `host.require_capacity` at plan and at apply. Add it to the PREPARE attestation's §4 content. If (b) is chosen, amend instead the D4 r3 rows W12/E23, W14–W18 and W44b and candidate 14's M and L1/L2 rows to move the genuine positives behind the qualified-profile stage.
- **A-2 (D4 witness table r4: W14a).** W14a's "first uninterrupted intent" cannot be reached through installed entries, because D3 r4 E23 ends the action at PREPARE. Credit M enrolled with W14b and W14c, the OD-7 first and renewed intents, which the installed route does take. Keep W14a at B-2 classifier credit, and as a successor item only if a supervised driver ever holds the capture session through the first intent. No owner decision.
- **A-3 (R13 r7 erratum: `policy_receipt` row).** Replace "durable at or before projected guard/taint state is visible" with the model order:
  - Supervisor-first: the receipt is published with the guard and before any taint (model:1921–1927).
  - Owner-first: the guard is raised at incident record, taints follow the S three-field witness, and the receipt is published with guard clear (model:1077–1093, 2313–2325); readiness stays withdrawn and the guard holds throughout.
  - Cite D4 r3 RB02, which already reads this way. No owner-tool change.
- **A-4 (optional, with r5).** Pin the supervisor POLICY digest payload in producer contracts r5 §4/§5: domain and version, check, origin, instance, enrollment, incident ID, exact affected set and the seven measured statuses. Pin the incident-ID rule: fresh, random, never reused, stable within one acquisition.
- **F-1 (M code, Major).** Produce the registration nonces on the installed PREPARE path. Generate 32 random bytes per role once per command, from `secrets.token_bytes(32)`, held stable across plan and apply validation in that acquisition and never derived from role names. Remove the fixture's `nonces=` supply (`tests/test_gateb_integration.py:236, 254`). Add tests:
  - the values differ across two commands;
  - a second attempt after release refuses on reuse;
  - plan and apply bind the same values.
- **F-2 (M code, Major).** Produce the S PREPARE attestation on the installed path. Now: the §1.1 stopped-source measurement and the lock/session part, with §4 canonical content. After A-1: the capacity part. Then rerun E23, W12, W14/W16/W18 and W44b with no `supplied_prepare`, and claim genuine credit only for what no longer uses a seam.
- **F-3 (M code, Major).** Wire the supervisor-first POLICY producer at the CLI reconciliation entry, per R13 r6 items 1–4:
  - Produce a fresh incident ID, set `policy_incident`, and add the canonical POLICY attestation.
  - Let `reconcile_gate_b` execute `RECORD_POLICY_WITNESS` only on that restricted branch.
  - Test both orders without patching `observe` or `attest`.
  - Add negatives: a clean sample, a reused incident ID and a wrong scope.
  - Keep the daemon's automatic reconciliation for E.b.
- **F-4 (M test).** Add the PGDATA-to-stage negative under `supplied_prepare` (or under the F-2 producer), asserting `target_allocation_unproved` and an unchanged ledger. C01 must be killed by effect, not by reason.
- **F-5 (M test).** Add a readiness-absent dispatch test for `_Entry.reconcile`: patch `reconcile_one` to return a non-disposition plan and assert that `execute` is not called (kills X3).
- **F-6 (M test and report).** After A-3, replace the "frozen B-0b ordering gap" comment with the model-order oracle, and claim RB02 owner-first.
- **F-7 (M report).** Correct the "no shimming" sentence. In W14/W16/W18/W18.x, state the constant inode generation 123 and the supplied nonces.
- **F-8 (B-5a r2 report, wording).** Record N02 as a redundant pair: each guard alone survives, both together are killed.
- **F-9 (optional).** Report swallowed probes outside the launcher: an `atexit` violations check in `ensure_bound`, or a documented launcher-only rule.

**M exit after these.** Q-1 → A-1, then A-2, A-3 and F-1 to F-7. A rerun of the integration module and the targeted selectors follows, then a delta review. No B-0b, B-1 or B-2 file needs to change for any of these.

## Required statements

**Material findings.**
- Challenge 1a is a real conflict in the bound texts and needs an owner reading (Q-1).
- Challenge 1c is a D4 witness-table defect (A-2).
- Challenge 2 is reproduced. It is an R13 r6 text conflict with the normative model, not an owner-tool defect (A-3).
- Challenge 3 is a local M code gap (F-3).
- New: the installed PREPARE path has no registration-nonce producer, and the fixture supplies constant nonces (F-1).
- Minor test and report items: F-4 to F-9.
- I launched no sub-agents. My tools were the shell, Python, the repository launcher, scratch mutant copies, two scratch probe tests and one in-process model trajectory.

**Realized results and gate evidence.** Yes. I ran and reviewed test, mutant and probe results that bear on the B-5a r2 closure and the M exit.
- **Examined:** the full candidate diff; the new integration module; both reports; the fixture binding; the model's policy and PREPARE ordering; the R13 r6, D1 r3, D3 r4, D4 r3 and producer-contracts r4 rows named above; 0.42 §B1.4, §B5 and §B7.2; 0.15 M2; the frozen-file identity.
- **Not examined:** `tests.test_gateb_b2_classifiers`; the protocol suite (skipped on matching hashes); PostgreSQL-backed regression modules; HEAD comparisons; running or crashed PostgreSQL states; Codex's other 16 claimed mutant kills, including C12, C13 and C15; real host paths, which I deliberately did not touch; and the owner tool's internals beyond the policy ordering.
- Materiality basis: the candidate 14 M row and R14.

**Variants.** Yes: 28 distinct single-change mutants in 31 runs (C11 re-run after a construction error of mine, X3 re-run on two more modules, N02 split into three).
- Selection: claims bearing most on exit evidence, the brief's required F-1 and F-2 mutants, the P-repairs, and guards in the new composition code that no claimed mutant named.
- Separately I ran one probe-test pair (F-4, candidate versus C01) and one sentinel probe module under two launchers.
- No variant was chosen after seeing results, except the reruns named above. One session; no earlier review history reused beyond the B-4 r4/B-5a review's mutant names.
