# UPMS Gate B B-2 (recovery copies and the nonce): cross-family review

**Reviewer** Claude (Anthropic, Opus 5.5, AI). Independent cross-family review of code by GPT-6.2 Sol (OpenAI).
**Date** 18 December 2026 · **Protocol** SSDP 7.2.1 · **Worktree HEAD** `82a2e40e21ff5bbf04c3661a0a978490c40d7be6`, uncommitted B-2 diff.
**Status** Review record. It is evidence, not acceptance. Owner decisions stay with the owner. R is the repository root.

During the review another session committed B-1 r3 and R13 r5 as `3886431`. The worktree HEAD moved from `82a2e40`. The B-2 files are still uncommitted. The committed adapter bytes (`31a0beb5…`) and the model bytes (`7b1cad41…`) are identical to the ones I reviewed and tested against, so no result below depends on the move.

## Bound inputs

| Path relative to R | SHA-256 |
|---|---|
| `src/upms/gateb_nonce.py` | `be39b82356971efb3dc8813538f9d6afd3c79b1fdb6269ceca066f2130107c14` |
| `src/upms/gateb_recovery.py` | `1ab7841e5a07db92a750e3f3797cae7350b9577bab834a64156208e809c8dbad` |
| `src/upms/upgrade.py` (working tree; HEAD `5013d1e5…8250`) | `a67de9b0fa8dd8516f330b7163e5e16e353e902285832a413e420f983d425120` |
| `src/upms/upgrade_custody.py` (working tree; HEAD `18bb53d5…7e86`) | `856617442918d37612764e55ca1ca303d0d145c8dc4eabf2950d125d6105d148` |
| `tests/test_gateb_nonce.py` | `9bbc977d336d81600f7b060bce1fff4d44f37a2983bdcd208e1001554ee266e0` |
| `tests/test_gateb_recovery.py` | `adedad6463ab43f4374f7b78d77759b1bfc32d99083f39a4146dd49f8a614142` |
| `tests/test_gateb_b2_classifiers.py` | `46cc469aeb9f7a0c60886aaaa4154c4bc265d580af55f5b893a80b7fa39a7977` |
| `workplans/active/UPMS_Gate_B_B2_Implementation_Report_2026-12-18.md` | `7eb561802f26823ce2d9844ef435a33ac0573a55bfa092abcfc86b0c536656fb` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r5_2026-12-18.md` | `2d77931c08ae8df01227333eb48d5dbbcffab9675612fbd7f7a81a0f887d2471` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r2_2026-12-18.md` | `db51dffa1fca936802a5d76a0c049311f1ceb6aad3d2ba75f3f08094b8558d0f` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `src/upms/gateb_protocol.py` (round 11i, normative) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |

The model hash starts `7b1cad41`, and `git diff HEAD -- src/upms/gateb_protocol.py` is empty, so the model is untouched. Every hash in Sol's report tables matches the bytes I read. D2 r2, D5 r2, D6 r2, OD-5, OD-6 and OD-7 were read at their B-2-relevant rows; I did not re-hash them.

## 1. Judgments on Sol's three possible SERIOUS CHALLENGEs

### SC-1 · Sync failure: **(a) not a defect.** Lawful under 11i. Needs a text erratum in candidate 14.

- **11i is normative here.** Candidate 14 §1 makes round 11i normative for §B6.3. In 11i, `NonceSync` is caller-held, descriptor-scoped knowledge. A complete temporary with no receipt plans `sync_nonce_temporary` (model 919–939), and only `temporary == "partial"` plans the gated `remove_partial_nonce_temporary` (931–933).
- **D1 r3 already says this.** Row 188 states that a crash or failure loses the receipt, and that receipt loss is equivalent. Row 81 states that a sync failure discards the receipt.
- **Where the candidate 14 wording comes from.** The exit wording, "A sync failure leaves a partial nonce that holds", comes from ratified 0.42 §B3.2: "nonce-temporary cleanup, so a partial nonce left by a sync failure holds". In context, that clause states the effect of gating the cleanup. It does not say that every sync failure leaves a partial. A power loss before the write is durable can leave an empty or truncated temporary after reboot, which is the recognized partial. That partial holds, because cleanup is gated. An `fsync` that returns EIO in a live process leaves the complete bytes visible, and 11i re-syncs them.
- **Erratum for the candidate 14 B-2 row.** "A sync or write failure that leaves a recognized partial temporary holds (cleanup gated). A failure that leaves the complete temporary loses only the receipt and is re-synced under 11i." Sol's tests already witness both branches: short write and kill-before-write give a held partial; EIO on a complete temporary leads to re-sync (`test_W04e_actual_sync_fault…`, `test_W04e_kill_at_each_physical_cut…`, `test_W04e_uncertain_full_temporary_sync…`).
- **Safety consequence.** On Linux, a later `fsync` on a freshly opened descriptor can return success after an earlier writeback EIO, while the failed pages are marked clean but are not on disk. The publisher opens a fresh descriptor at every step (`gateb_nonce.py:219`). In the same boot it can therefore reach `mark_registered` with a final that is not durable.
  - After a later power loss the registered final is absent, empty or wrong. 11i then holds `registered_nonce_missing_or_unverified` (or `unexpected_nonce_file`).
  - aid-1 needs the exact 32 random bytes, so false identity acceptance cannot follow. The consequence is a liveness hold that needs owner re-registration (the L6b route).
  - This is not a B-2 defect. Record it as an R4/§B6.2 qualification item for the successor: same-boot re-sync after EIO is not by itself a durability proof.

### SC-2 · Prepared-route registration on an unenrolled entry: **(a) not a defect.** R14 and the D4 r3 allocation already settle it.

- **The allocation already exists.** Candidate 14 B-2 row: "W14, W16 and W18 at the real nonce callers in unenrolled fixtures, with prepared-route enrolled cases reserved for M". §3: "Exits before M … use isolated, unenrolled fixtures. Anything that needs enrollment earns classifier credit only there." The M row lists "Real enrolled witnesses reserved to M: prepared-route W14, W16 and W18". D4 r3 W14a–c, W16.1–.13 and W18.1–.12 read "B-2 unenrolled; M enrolled".
- **What B-2 earns.** Credit for actual physical effects at the publisher seam, plus classifier credit for the supplied enrollment and attempt history. The tests inject that history by patching `SupervisorAdapter._snapshot` (`tests/test_gateb_nonce.py:45, 51–62`). No further grant is needed.
- **Safety consequence: none.** The injection is test-only. No shipped bypass exists:
  - `NoncePublisher.execute` validates through the real adapter, whose `_snapshot` holds `owner_enrollment_line_missing` on an unenrolled host.
  - The legacy `checked_intent` branch is byte-for-byte unchanged.
  - The registered branch needs a `RegisteredAllocation` whose binding is a durable `registered` row in the ledger. A legacy entry therefore cannot create a second source of intent authority.

### SC-3 · Durable coverage of additional owner destinations: **(c) a contract gap that needs an R13 (and producer-contract) text change.** It does not need a model round or an owner decision if resolved as proposed. It does not block B-2 exit; it is a held remainder under R14.

- **The authority promises a durable binding.** 0.42 §B3.5 keeps "the durable pre-write copy-obligation registration". Producer Contracts r2 §3 says "S registers prospective obligations in the durable prepared attempt". D1 r3 row 121 gives the INVENTORY effect as "inventory append and actual prospective path/copy binding".
- **The record and the grammar do not supply it.**
  - The 11i INVENTORY record is `(prepared digest, generation tuple)` (model 2097–2101). It has no destination fields.
  - R13 r5 fixes the four custody and decompression names deterministically, so INVENTORY plus the owner line make those durable.
  - R13 leaves the verification, stage and diagnostic destination names to the copy owners and gives them no grammar.
  - `prospective_copies` therefore takes those names as caller input, and they live only in memory (`gateb_recovery.py:78–98`).
- **Not a held remainder alone.** The real copy owners arrive at B-5b/L3 (D4 r3 W44b), so the witness is correctly held there under R14. Nothing in the package, however, says how those names become durable. That is a contract gap, not just a placement.
- **Fix (route to the R13 owner in a B-0c revision with a Claude diff check).** Give each additional destination a deterministic, role-scoped name derived from the R13 stem, for example stem plus a fixed suffix per role. Then INVENTORY together with the owner line gives durable coverage with no new record field. If the owners instead want arbitrary names, a durable record field is needed. That becomes a model round with cross-family review.
- **Safety consequence today: none.** The producer holds on every unclassifiable name (`gateb_recovery.py:138`). A surviving destination residue whose obligation was lost on restart therefore still holds; it is not missed.
- **The consequence becomes real if MJ-1 is fixed by loosening that rule.** If populated roots were fixed by ignoring unknown names, residue at a destination whose obligation was lost would become invisible. MJ-1 and SC-3 must be resolved together.

## 2. Verdict

**PASS with repairs.**

- The B-2 code meets R13 r5, Producer Contracts r2 §3, D1 r3 rows 184–192 and 0.42 §B3.5 on every guard I probed. There is no Blocker.
- Effects are descriptor-relative. Creation uses `O_EXCL` and rename uses `RENAME_NOREPLACE`, with no fallback. Partial cleanup is refused before any effect, both in the publisher and in the adapter gate.
- Discovery is independent of the ledger and grants no identity.
- Behavior for legacy (non-Gate B) callers of `upgrade.py` and `upgrade_custody.py` is unchanged.
- The repairs are MN-1 and MN-2 in code; the missing tests from the surviving mutants (MN-3); report text (MN-4 and the SC-1 erratum); and the MJ-1 routing.
- MJ-1 does not block B-2's isolated exit. It must be resolved in R13 before B-4 routing and M compose the producer.

## 3. Findings

### Major

**MJ-1 · The inventory producer holds on every real populated root, because R13 has no lawful non-copy name set. This is a routing item for R13, coupled with SC-3.**

- **Where.** `gateb_recovery.py:132–139` and `:190–196`. R13 r5 says "An unclassifiable candidate holds at the producer", and its only exclusion is the B-1 temporaries (T-4). Lawfully present non-copy names are therefore unclassifiable on the real roots:
  - the B-1 projection finals: `authority` and `journal` in custody, `marker` in stage (`tests/test_gateb_adapter.py:71–75`);
  - the nonce final and temporary names in every allocation root (`gateb_nonce.py:107–110`);
  - the stage cluster's own entries, and scratch working content.
- **Effect.** Once B-1 projections or registered nonces exist, which is always the case by INVENTORY on the prepared route, the producer cannot return positive absence.
  - This fails closed, so it is safe.
  - But W44a's composed positive at M and the "Composed rollback exit with the real producers from B-2" are unreachable as specified.
- **Reproduction** (scratch copy, `RecoveryFixture`). Create `custody/authority`, `custody/journal`, `stage/marker`, `custody/.fixture-nonce` or `scratch:verify/.fixture-nonce.tmp`. `observe_inventory` then raises `recovery_copy_name_unclassifiable` for each.
- **Fix: route to the R13 owner as a text repair (T-5) before B-4 and M.**
  - Freeze the nonce final and temporary basenames. R13 does not name them yet; B-2 tests supply them.
  - Define, per root, a closed list of lawful non-copy names under exact role-scoped full match: the B-1 projection finals, the nonce names, and the stage's cluster directory name.
  - Keep the rule that every other name holds.
  - Combine this with SC-3's deterministic destination names, so that relaxing the rule never hides a destination whose obligation was lost.
  - Sol flagged this in the report ("non-copy classification on populated roots belong to the composed producer/entry review"). It is not over-claimed. It is escalated here because it changes R13.

### Minor

**MN-1 · Nonce basenames are not checked to be disjoint from the recovery and B-1 grammars.**

- **Where.** `gateb_nonce.py:107–110` checks only `_basename` and `final != temporary`.
- **Reproduction.** `NoncePublisher(..., {**NAMES, "custody": ("upms-b8-" + "a"*64 + "-1.upmsimg", ".upms-b1-authority-" + "0"*24 + ".tmp")})` is accepted. The publisher would then create a file that the inventory reads as a sealed recovery copy for attempt 1, or a file that discovery skips as a B-1 temporary.
- **Fix.** Refuse nonce names that match `_NAME`, start with `upms-b8-` or `upgrade-`, satisfy `is_projection_temporary` for that role, or start with `.upms-b1-`. Also apply the same reserved-name check to `prospective_copies` destination names. Mutant C18 shows the existing `upms-b8-`/`upgrade-` destination guard is untested.

**MN-2 · The persistent stage and custody pins are not cross-checked against the observation's verified directories.**

- **Where.** `gateb_recovery.py:172–181` ties each scratch pin to `slot.directory.inode`, but uses the stage and custody pins without comparing them to `observed.directories`.
- **Effect.** The test fixture passes `directories=()` (`tests/test_gateb_recovery.py:48`), and the producer accepts it (reproduced).
- **Fix.** Require `observed.directories` to contain stage and custody with inodes equal to their pins. Add tests for that check and for the scratch inode check. Mutant C19 shows the scratch check is also untested.

**MN-3 · Single guards that no test kills** (see the mutant table). The code is correct in every case; the gaps are in the tests. Add a test for each:

- C05: shared-mode endpoint locks must hold.
- C06: a leading-zero ordinal such as `upms-b8-<tag>-02.upmsimg` must hold. R13 forbids leading zeros, and without this guard two names would map to attempt 2.
- C18: a destination name in the recovery grammar.
- C19: a scratch observation whose inode differs from its pin.
- C20: a foreign-enrollment final passed to `verify_partial_alias`.
- C21: replace the temporary (same bytes, new inode) after `sync_nonce_temporary`. The receipt must not carry over, and the next step must be a re-sync, not a rename. This is the one gap with real false-durability potential.
- C23: an endpoint lock released between acquisition and use.
- C03, C04 and C22 survive because they are redundant with adapter checks or race-only. Treat them as Notes.

**MN-4 · Exit-evidence wording in Sol's report.** Mark these as weak, as in the table below:

- W17c (plan-time omission of REREGISTER and DISPOSE as proxies, with no withdrawal after a lawful plan);
- W46b's "uncertain" cut (represented only by passing `None` as the durability descriptor);
- W47c (only `Inventory.conflicts` generation; the model's REMOVE_PATHS classifier is not exercised);
- W19c (the device-change half of the row).

Add the SC-1 erratum.

**MN-5 · The publisher takes the nonce bytes from the latest intent row for the role, not from the plan.**

- **Where.** `gateb_nonce.py:186–190`.
- **Effect.** In 11i the two agree, and the readback check (`:195–200`) would catch a disagreement, but only after the effect.
- **Fix.** Before `_perform`, require `row.data[1] == after.temporary` (write) or `== after.final` / `before.final` (rename and syncs).

### Note

- **N-1.** `_read_file` and `_lookup` open the candidate before checking its type (`gateb_nonce.py:29`, `gateb_recovery.py:145`). `O_NONBLOCK` covers FIFOs. A device node at a candidate name would still be opened. The roots are owner-controlled, so the risk is low. Consider `O_PATH` with `fstat`, then reopen.
- **N-2.** R13 does not fix the object type of `stem.working`. B-2 treats it as a regular file (`gateb_recovery.py:96`). Fix the type in R13 before the B-5b writers.
- **N-3.** `_checked_namespace` reads the private `_DescriptorSession._pins` (`gateb_recovery.py:115`). Sol reports this as a B-0b integration item; I agree.
- **N-4.** `RegisteredAllocation.require_current` returns the target with `live` replaced by the current observation (`gateb_nonce.py:84`). That is lawful, because aid-1 location and the nonce were just checked against the durable binding.
  - The registered `checked_intent` branch returns an adapter `Reconciliation` instead of a launch record (`upgrade.py:401–406`). B-4 routing must handle both types.
  - The consumer checks identity only. It does not check enrollment status, which the adapter's reconcile does at M.
- **N-5. Legacy behavior is confirmed unchanged.** Every production call site passes no `registration` (`upgrade.py:464–465, 506`; `upgrade_capture.py:220, 324, 417`; `upgrade_custody.py:58, 78`). With `registration=None` each changed function executes the HEAD code path exactly.
- **N-6.** The W04e kill tests kill a forked `_perform`, not the composed `execute` with the writer lease held. That is sufficient for the physical cuts; the composed cut belongs to M.

## 4. Conformance reconstruction (independent of Sol's report)

| Duty (source) | Code | Result |
|---|---|---|
| aid-1 consumers at the lower callers; do not compare historical device (D4 W19a/b/e; R13 Directory observation) | `upgrade.py:223–231, 400–406`; `upgrade_custody.py:23–40`; `gateb_nonce.py:66–89` | Conforms. Pin `samestat`, exact `_aid_location`, current system identifier, `_registered` and the durable `registered` row are all required. The endpoint must equal the publisher's. Mutants C17 and C24 are killed. |
| Nonce progression; write, rename and syncs only after fresh validation under writer lease and endpoint exclusion (D1 r3 184–192; R13 "fresh verified hold/scope") | `gateb_nonce.py:164–203` | Conforms. Validate ×3, `confirm_durable` of chains and projections, session equal to the plan's, `writer.check()` before and after, readback of names and of the exact inode stamp. |
| `rename_nonce`: descriptor-relative, no-replace (D1 r3 189) | `gateb_nonce.py:48–55, 221–222` | Conforms. `renameat2(…, RENAME_NOREPLACE)` with the same `dirfd`. Missing `renameat2` or `EINVAL` refuses; there is no `os.rename` fallback. Mutants C01 and C02 are killed. |
| Partial-temporary cleanup gated and holding (0.42 §B3.2; D1 r3 187; R12) | `gateb_nonce.py:167–168`; adapter `_GATED_OPERATIONS` | Conforms. It is refused before validation and before any effect; the reconcile decision is `protected_transaction_held_by_b0d` and the bytes are preserved. Mutant C12 is killed. |
| Recognized partial versus unexpected (model 907–910) | `gateb_nonce.py:141–151` | Conforms. Only a strict prefix of the current intent nonce counts as partial; 33 bytes or more is unexpected. Mutant C13 is killed. |
| Receipts local to session, role, intent and exact file objects (D1 r3 81, 188–191) | `gateb_nonce.py:152–155, 189, 198–202` | Conforms. A failure clears the receipt before the effect. A new publisher, session or intent discards it. The exact-object binding is untested (C21). |
| Inventory grammar and roots; tag = sha256 of the enrollment; ordinal without leading zeros (R13 r5) | `gateb_recovery.py:17–23, 69–71, 120–139` | Conforms. Wrong root holds (C07 killed). The leading-zero guard is correct but untested (C06). |
| Ledger-independent discovery; current tag passes its ordinal; foreign and legacy names pass 0; legacy UUID never becomes an ordinal | `gateb_recovery.py:125–137`; `project` 58–66 | Conforms. The name grants no authority: the model maps attempts outside the effective PREPARED set to `capture_residue_without_authorization`. Mutant C16 is killed. |
| Exact role-scoped `.upms-b1-*.tmp` exclusion (R13 r5 T-4) | `gateb_recovery.py:194–195`; `gateb_ledger.py:18–28` | Conforms. Mutant C08 is killed. |
| Positive absence only from a complete scan; unavailable, unreadable or ambiguous holds; probe as well as enumerate (0.42 §B3.5; Producer Contracts §3) | `gateb_recovery.py:164–212` | Conforms, subject to MJ-1 on populated roots and MN-2. Mutants C14, C15 and S-I02 are killed. |
| `.partial` against an exact held final link; OD-5 hold after selection (0.42 §B3.5) | `gateb_recovery.py:215–238` | Conforms (namespace precondition only, no unlink). `settled_selection` must be exactly `False`. Mutants C09, C10 and S-I11 are killed. C20 is untested. |
| Residue observation into 11i fields | `gateb_recovery.py:58–66` | Conforms. Custody residue goes to `capture_residue`; decompression staging goes to `capture_staging`; other destinations stay in the custody view only. |
| W17 decision boundaries | Classifier tests only (no B-2 code) | Allocation met at classifier level (see table). |

No false registration was found: `mark_registered` needs model receipts, which are issued only after a successful effect and exact readback. No nonce reuse or overwrite was found: the nonce comes from the ledger intent, creation uses `O_EXCL`, the rename is no-replace, and a lost registered nonce is never republished. No effect precedes the gate or the fresh hold. No discovery grants identity from a name.

## 5. Exit-evidence table (candidate 14 B-2 row against the D4 r3 allocation)

| Item | D4 r3 allocation for B-2 | Evidence | Rating |
|---|---|---|---|
| W04e nonce publisher | B-2; M prepared | Kills at 6 physical cuts; EIO separately on temporary, final and parent; `O_EXCL` and no-replace; readback. The unlink cuts are gated and belong to the successor. | Covered |
| W14a–c | B-2 unenrolled | Supplied-state classifier, both OD-7 routes: PREPARE omitted at plan and at apply, five fields crossed one at a time. Actual recreated-pin hold. | Covered (classifier). Preflight fields are aggregated under Check.PREPARE. |
| W15a–i | B-2 supplied classifier | First, lost-before and lost-after on the re-registration route; release head, role, selected live, retained custody, stage and both. | Covered |
| W16.1, .2, .4 | B-2 unenrolled | Actual files: absent, complete temporary, visible unsynced final; resume after pin reacquisition. | Covered |
| W16.3 | B-2; B-0d refusal before unlink | Actual 11-byte prefix, short write, empty after kill; gated hold; bytes preserved. | Covered |
| W16.5–.7 | B-2 | Actual forged final, unexpected temporary, coexisting final and temporary. | Covered |
| W16.8–.10 | B-2 | Actual delete, change and extra file after a supplied registration; never republished. | Covered |
| W16.11 | B-2 | Equal-witness recreation as classifier only; actual non-equal recreation holds. | Weak. The OD-6/OD-7 residual is accepted; the true equal-witness case is held. |
| W16.12–.13 | B-2 | Actual pin reacquisition on scratch before and after intent. | Covered |
| W17a, W17b, P06 | B-2/M supplied omission | ABANDON omitted and withdrawn at intent append and at A projection; no-write as `migration_writes=None`; RESCIND. | Covered |
| W17c | B-2 classifier | REREGISTER and DISPOSE omitted at plan only. | Weak (proxy; no withdrawal after a lawful plan) |
| W17d | B-2/M supplied | RELEASE omitted at plan and withdrawn at projection apply; ordinary admission held. | Covered |
| W17e | B-2 | Actual lifecycle reacquisition refuses the stale plan, then re-syncs. | Covered |
| W17f | B-2/M supplied | Supplied reboot on both routes. | Covered |
| W18.1 | B-2 | Actual same-filesystem rename holds; resumed under a fresh pin. | Covered |
| W18.2–.3 | B-2 | Classifier only. | Weak (no second fixture filesystem; held) |
| W18.4–.12 | B-2 | Wrong slot and pin at the lower caller; system identifier; nonce loss; inode and generation crossed; same-session stale descriptor; device change by patched `fstat`. | Covered (classifier plus actual pin) |
| W19a, W19b, W19e | B-2 wired seam | Actual lower callers; device change supplied; legacy comparison retained. | Covered (classifier for the change) |
| W19c | B-2 parser/consumer seam | Owner locator read; wrong instance and missing line. | Weak (device-change half not exercised) |
| W19d | Successor (B-5b) | Not claimed. | Correctly held |
| W44a | B-2 producer | Absence, unavailable allocation, unreadable or recreated root, probe-versus-list, wrong root, symlink, directory, mode 0, unknown hard link, foreign, legacy, unlisted attempt, B-1 exclusion. | Covered on fixture roots; MJ-1 blocks the composed positive |
| W44b | B-2 producer | Derivation of every owner's obligations; INVENTORY before READER (classifier); obligations re-supplied after a fault. | Weak (in-memory only; SC-3) |
| W44c | B-2 supplied | Custody view with present and unknown. | Covered |
| W45a–d | B-2 producer/namespace classifier | Enrollment missing or mismatched, empty ledger, unknown filesystem. | Covered |
| W46a, W46b | B-2 namespace/producer | Sole copy, final missing, different inode, `None` descriptor. | Covered; the uncertain cut is weak |
| W46c, W47a | B-2 namespace; B-2 classifier | Exact synced alias passes; `True` and `None` selection hold; bytes preserved. | Covered |
| W47b | B-2 classifier | Apparent absence without IMAGE_GONE is refused. | Covered |
| W47c | B-2 classifier | `conflicts` generation mismatch only. | Weak |
| W47d | B-2 classifier | Overlap reported for present and prospective copies. | Covered (producer side) |
| P09, P10 | B-0b/B-1/B-2 classifier | Re-registration scope; PREPARE at nonce intent plan and apply. | Covered |
| `.partial` rule (uncertain, sole copy, OD-5) | B-2 namespace | As W46 and W47a. | Covered (namespace) |
| Sync failure | Candidate 14 row | Short write and kill give a partial that holds; EIO on a complete temporary loses the receipt and re-syncs. | Covered under the SC-1 reading |

No credit is over-claimed in Sol's report. Supplied inputs are labeled classifier credit, and actual file effects are labeled as such.

## 6. Test results

| Run | Result |
|---|---|
| Required selection: `tests.test_gateb_nonce tests.test_gateb_recovery tests.test_gateb_b2_classifiers tests.test_gateb_adapter tests.test_gateb_ledger` (working tree) | **101 passed** in 23.5 s |
| B-2 modules only (mutation control) | 38 passed in 7.3 s |
| Existing modules for `upgrade.py`/`upgrade_custody.py`: `tests.test_upgrade_image tests.test_migration_contract`, working tree, `UPMS_PG_BIN` set | 55 ran: 5 passed, 50 errors |
| The same modules on a HEAD scratch extraction (`git archive HEAD`) | 55 ran: 5 passed, 50 errors; the same failure set (diff empty) |

- **PostgreSQL is unavailable in this sandbox.** Every one of the 50 errors is `setUpClass`/`Cluster().start()` failing with "could not create Unix socket … Operation not permitted". That is the sandbox's socket restriction.
- **What the comparison shows.** The database-backed legacy behavior was therefore not exercised by me. The HEAD and working-tree runs are identical. The legacy no-change claim rests on code reading (N-5) and on Sol's reported 187-test combined run, which I did not reproduce.
- `tests/test_increment16c6c_db.py` also imports `upgrade` and was not run, because it needs the database.
- The two `upmspg*` directories I created under `$TMPDIR` were removed, and no postgres process remained. Protocol and owner suites were not run.

## 7. Mutant table

Each mutant is one change in a scratch copy under `$TMPDIR`. It was run against the three B-2 modules (38 tests); the control passed. C17 and C19 were first applied as invalid syntax, which is not a kill; they were corrected and rerun, and only the valid runs are listed.

| ID | Guard weakened | Result | Killing test |
|---|---|---|---|
| C01 | `RENAME_NOREPLACE` flag set to 0 | Killed | `test_W04e_rename_never_replaces_a_visible_final` |
| C02 | Plain `os.rename` fallback | Killed | same |
| C03 | Publisher check that session equals the plan's session | Survived | Redundant with adapter `descriptor_session_changed` (Note) |
| C04 | `writer.check()` before the effect | Survived | Untested writer-lease loss before the effect (Note) |
| C05 | Endpoint locks need not be exclusive | Survived | MN-3 |
| C06 | Ordinal admits leading zeros | Survived | MN-3 |
| C07 | Declared-root check | Killed | `test_W44a_wrong_namespace…` |
| C08 | B-1 exclusion by prefix, not exact or role-scoped | Killed | `test_W44a_r13_exclusion_is_exact_and_role_scoped` |
| C09 | `.partial` need not alias the held final | Killed | `test_W46a_W46b_…` |
| C10 | OD-5 accepts `None` selection | Killed | `test_W46c_W47a_…` |
| C11 | File `fsync` failure swallowed | Killed | `test_W04e_uncertain_full_temporary_sync…`, `test_W04e_final_file_and_parent_sync_fault…` |
| C12 | Publisher cleanup gate removed | Killed | `test_W16_partial_temporary_exact_gate_and_forged_paths` |
| C13 | Any short temporary counts as a recognized partial | Killed | same |
| C14 | Hard-link count completeness | Killed | `test_W44a_unknown_hardlink…` |
| C15 | Probe and enumeration agreement | Killed | `test_W44a_checks_expected_names…` |
| C16 | Foreign tag keeps its ordinal | Killed | `test_W44a_found_attempt_and_legacy_names…` |
| C17 | aid-1 consumer accepts any caller descriptor | Killed | `test_W19a_W19b_W19e_…` |
| C18 | Destination may use the recovery grammar | Survived | MN-1/MN-3 |
| C19 | Scratch observation need not match its pin | Survived | MN-2/MN-3 |
| C20 | Foreign-enrollment final accepted by `verify_partial_alias` | Survived | MN-3 |
| C21 | Sync receipt not bound to exact file stamps | Survived | MN-3 (false-durability potential) |
| C22 | Nonce read stability (`fstat`/`stat` stamp) check | Survived | Race-only (Note) |
| C23 | Endpoint lock liveness recheck | Survived | MN-3 |
| C24 | aid-1 consumer ignores the endpoint | Killed | `test_W19a_W19b_W19e_…` |
| S-I02 | Sol I02: complete root set (drop `scratch:diag`) | Killed | `test_W44a_found_attempt…`, `test_W44a_unreadable_scan…` |
| S-I11 | Sol I11: OD-5 hold removed | Killed | `test_W46c_W47a_…` |
| S-N06 | Sol N06: nonce link count | Killed | `test_nonce_rejects_symlink_hardlink_and_wrong_file_mode` |
| S-N08 | Sol N08: short-write check | Killed | `test_W04e_actual_sync_fault…` |

- **My own mutants:** 24, with 15 killed and 9 survived. All 15 kills were on assertion failures, not crashes.
- **Spot-checks of Sol's mutants:** 4 of 4 killed, which agrees with Sol's report. My versions were reimplemented independently from Sol's one-line descriptions.

## 8. Scope and limits

- **Read.** All B-2 code and tests in full, and Sol's report. Candidate 14 §1–§5 and the B-2 and M rows. R13 r5 interface sections. 0.42 §B3.2 and §B3.5. Producer Contracts r2 §§1–6. The D4 r3 rows W04e, W14–W19, W44–W47, P06, P09, P10 and RB01. The D1 r3 nonce and inventory rows. D3 r4 rows E23, E24 and "Resumed partial nonce". The D5 r2 and D6 r2 B-2 rows. OD-6 and OD-7 (both). The 11i model at 150–200, 330–372, 800–945, 1175–1210 and 2097–2104.
- **Read partially.** The B-1 adapter (`_snapshot`, gates and execute), only as B-2 calls it.
- **Not reviewed.** The B-1 r3 delta (another reviewer has it). The full model. D2 r2 beyond its re-registration row. Host and daemon code.
- **Not executed.** The database-backed suites (sandbox restriction). Real power loss, real reboot, a second filesystem, the enrolled route, and installed entries. All of these are outside B-2 by allocation, except that the database runs were requested and failed for the sandbox reason.
- **Read-only.** Nothing in the worktree was edited, staged or committed. All scratch work was under `$TMPDIR` and was deleted.

## 9. Required statements

**Material findings.**
- **SC judgments:** SC-1 (a) with a candidate 14 erratum and a successor R4 note on fsync-after-EIO; SC-2 (a); SC-3 (c), an R13 and producer-contract text change, not blocking B-2.
- **Major:** MJ-1. The producer holds on every populated real root because R13 defines no lawful non-copy names. Route it as R13 T-5 before B-4 and M, jointly with SC-3.
- **Minor:** MN-1 (nonce and destination names not disjoint from reserved grammars), MN-2 (persistent pins not tied to the observation), MN-3 (seven untested guards, including the receipt-to-file binding), MN-4 (four evidence ratings to mark weak, plus the erratum) and MN-5 (nonce bytes taken from the intent row rather than the plan).
- **Notes:** N-1 to N-6.
- **Other:** PostgreSQL-backed legacy tests could not run in this sandbox; results were identical at HEAD and in the working tree.
- I launched no agents.

**Realized results and gate evidence.** Yes. I ran the B-2 and B-1 test selection (101 passed); the legacy modules at HEAD and in the working tree (5 passed and 50 sandbox errors each, identical); a 28-variant mutation campaign plus 2 reruns of corrected variants; and a scratch reproduction module for MJ-1, MN-1 and MN-2. This review is inspection-ready gate evidence for the B-2 exit decision, not acceptance.
- **Null envelope, examined.** The listed B-2 files at the hashes above; the conformance duties in §4; the exit items in §5.
- **Null envelope, not examined.** Database-backed legacy behavior (not runnable here); B-1 r3 changes; host, daemon, owner-script and B-0b code; installed or enrolled paths; real cross-filesystem, power-loss or reboot behavior; performance. Absence of a finding in those areas is not evidence.

**Variants evaluated.** Yes. Two kinds:
1. **Mutation variants.** 28 single-guard mutants (24 my own, 4 reimplementations of Sol's). Two of mine (C17 and C19) were first applied with a syntax error; they were corrected after seeing the import failure and rerun once. That is 30 runs for 28 distinct variants. The selection criterion is guard risk, chosen before any results. The data was the fixed B-2 test modules; there was no held-out set and no reuse question. No variant was selected by outcome.
2. **Legacy test configurations.** Two runs of the same modules: the working tree and the HEAD extraction.

There was no delegated or resumed work. Earlier history: Sol reports 35 of its own mutants and earlier development reruns. I did not examine those beyond the 4 spot-checks, so they lie outside this claim.
