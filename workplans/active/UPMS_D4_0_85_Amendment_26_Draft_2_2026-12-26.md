# D4 0.85 · Amendment 26, draft 2

26 December 2026 · SSDP 7.2.1 · Codex (AI) · **Candidate, not in force.** Four separate votes.

## A. A verdict is not a copy (SC-P55-01)

**Old, core §14.2 (A15 Text 1):** “Every opened copy and uncommitted derivative keeps the earliest of its attempt deadline and its applicable input deadlines.”

**New:** Every opened copy and uncommitted derivative keeps the earliest of its attempt deadline and its applicable input deadlines. A verdict allowed by D4 §15 may outlast that deadline.

**Old, D4 §15 Covered (A15 Text 2):** “A caller's input has no deadline of its own.”

**New:** A caller's input has no deadline of its own. An authorized archive, restore or upgrade check may keep a verdict of integrity or required equality obtained in time. Keep only the verdict, its check and the identities and digests of all sealed inputs. Keep no opened bytes, keys, plaintext hashes or comparison to caller-chosen text. Use the verdict only for that check on those exact bytes under current authority. Each use of opened material keeps its own deadline and removal checks. A verdict alone admits no later opening, publication or release and renews no input.

**Evidence.** Core T180 adds “Require U11 of the evidence specification.” Evidence §4.5 T180 adds after U10:

| Part | What is done | Required | Fault caught |
| --- | --- | --- | --- |
| U11 Verdicts | Run archive, restore and upgrade checks past 60 s in total. Inspect what survives each unit. Substitute sealed bytes, withdraw authority and expire a covered input before the verdict in separate runs. | In-time units suffice for the unchanged authorized check. Changed bytes need a new check. Withdrawn authority and expiry before the verdict give no usable verdict. Retained facts meet §15. | Carried key or plaintext, stale verdict, late comparison |

**Code.** Time each unit and bind verdicts at `archive.py:1488–1565`, `physical_restore.py:218–219` and upgrade. Draft 1 leaves core authority and verdict reuse unclear.

## B. How far a restore stays closed (F-B61-09)

**Old, core §12.4:** “A restore applies the log before any serving or new derivation, and the sealed store restores to the same consistent point as the canonical store; otherwise the restore stays closed (U3).”

**New:** Before serving or new derivation, a restore applies the log or keeps every scope affected by an unapplied entry closed under D4 §14.4 step 3. The sealed store restores to the same consistent point as the canonical store. Otherwise the restore stays closed (U3).

**Old, D4 §14.4 step 3 (A17):** “An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps its scope closed.”

**New:** For an authenticated entry proved unable to apply independently of any blocked check, keep the restore closed unless replay proves the complete set of affected scopes. Use the authenticated operation and its handler's effects, checked against the restored state and subsequent log, including targets, dependent representations, fences and later entries that rely on the missing effect. A scope field alone proves nothing about completeness. Keep proved outcomes and bindings. Serve only the independent remainder after replay, purge and barriers. Keep the holds through restart and later restore. Neither set-aside, reissue nor ordinary scope review clears them.

**Old, D4 §14.4 step 4:** “Commit a **restore record** naming the fault class, the archive if any, the cut, the log position applied and the proof (`proven` or `unproven_acknowledged`, with the unproven interval).”

**New:** Commit the **restore record** with the fault class, archive if any, cut and proof (`proven` or `unproven_acknowledged`, with the unproven interval). Record the processed position as `log_position_applied` and list each unapplied position and its affected scopes in the record and log entry (§§5.2, 14.1).

**Evidence.** A17 C-14.4-14 claim becomes “Proved inability to apply closes all affected scopes, or the instance if completeness is unproved. Known outcomes stand. Blocked checks follow C-18-27a.” Mark open. Add to X17 and C-14.4-16 “Force a committed permission revision to conflict in A. Require A held after restart, B usable, unapplied position and scope recorded, and no new outcome or disposition. With deletion across A and B and unproved dependent scopes, require closure.” V-8 checks log integrity.

**Code.** `restore.py:1069–1166` and I-51 need durable holds distinct from unresolved entries. Permission, grant and scope configuration handlers write locally. Start with proved permission conflicts. Replay proves no complete sets today. `deletion.py:623–643` also reaches dependent scopes.

## C. The primary database (F-B59-08)

**Old, D4 §14.2 The refusal (A14):** “A data-replica failure returns `replica_unavailable` where that replica blocks the required step.”

**New:** A data-replica failure returns `replica_unavailable` where that replica blocks the required step. A passing primary database failure returns `database_unavailable` when it blocks the required step. Apply authorization, fence precedence and reply accounting. Use the proved request fields below. Reconcile uncertain writes before repeating them.

**Old, D4 §18 `restore_incomplete` (A17):** “The owner’s authorized restore command reports this code and restore identity.”

**New:** The owner's authorized restore command reports this code and restore identity, except that a primary database block gives `database_unavailable` with `restore_id` when established.

Add §18 row after `replica_unavailable`: “`database_unavailable` | §§14.2, 14.4. At start give the code alone. For requests use only the protocol identifier and applicable §14.2 pending or decided-result fields. For restore commands add only the established authorized restore identity or applicable request fields. No raw diagnostic.” M5 governs serving-session loss. Later requests get `fenced`. Admitted requests failing on that loss get `release_unavailable` for agents and `fenced` for others if the connection survives. If accounting fails, give only `release_unavailable` and the protocol identifier. Exit may close the connection first.

**Evidence.** W-68 replaces “Require the authorized restore report to carry `restore_incomplete` and the same restore identity.” with “Require the same restore identity and `database_unavailable` for a primary database block, otherwise `restore_incomplete`.” Add to W-68's reissue run and C-18-27a “Check the primary database refusal under §18.” Add C-18-37, open: “Block only the primary at first start, start retry, live request and reissue. Check fields before entry, awaiting decision and at decided-result delivery where accounting works. Check holds and one effect on retry. Separately fail accounting, lose the serving session under M5, and block only the standby.”

**Code.** Map the cause at `daemon.py:256–272,389–397,471–478,661–666,867–877` and `restore.py:286–319,1494–1502`; carry it through `restore_command.py:37`. Keep the restore gate's report of a held restore.

## D. An enabled replica that does not count (F-A23-20)

**Old, core §12.7 (A23, assembled):**

> - no online replica is enabled, there is no verified off-machine archive and one could not be checked: "protection could not be checked";
> - no online replica is enabled and there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count);

**New:** Use these two cases when the replica does not count:

> - there is no verified off-machine archive and one could not be checked: "protection could not be checked";
> - there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count);

While the replica is enabled, delay these two L0 warnings until it has failed to count for five elapsed minutes from the first such observation in this service run. Status reports the loss of credit immediately. The wait resets when the replica counts again or the service restarts.

**Old, D4 §14.5 (D4 0.85 with A23):** “While a warning holds, L0 carries one line, `Backup: ⟨condition⟩; see upms backup status`, counted within the L0 budget (§11.1). Status and L0 use the same conditions; several warnings share that one line.”

**New:** L0 shows warnings due under core §12.7 on one line, `Backup: ⟨condition⟩; see upms backup status`, within the L0 budget (§11.1).

**Evidence.** Add to core T178, BK-6 and C-14.5-17 “With the replica enabled, check both archive cases before and at five minutes. Status warns at once. L0 stays quiet before the limit and clears once protection returns. Check a short outage, restart, a verified archive and a disabled replica.”

**Code.** Time replica observations at `daemon.py:449–468,558–589`. Filter L0 at `backup.py:2477–2497`. Extend `tests/test_replica.py:1684`.

## Inputs (SHA-256)

A14, A15, A17 and A23 name the ratified drafts below. Old passages checked at their named places through D-236.

`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`  
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`  
`UPMS_Architecture_Manual_Review_Candidate_6_34.md` `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`  
`UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`  
`UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_4.md` `2bd7b1ef57612312f5cd24dc8e953d19450e8b99661335fcc3ae9b775da36793`  
`UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md` `81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d`  
`UPMS_Owner_Ratification_D4_0_85_Amendments_21_22_23_25_2026-12-26.md` `69ca872bb93b65488c452f2c60a753e581e7eb9e163a389ea253fc020791b215`  
`UPMS_Owner_Ratification_D4_0_85_Amendment_11_2026-12-26.md` `f5bf5f3ba9a9fa8ef7f47e5b2c8a69be22318060e526935858a8b8fb465c48bf`  
`UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763`  
`UPMS_D4_0_85_Amendment_26_Draft_1_2026-12-26.md` `219f443debcc6d16dea5bbbbb73816263e55e35228be0dfc4ef11f39225e570f`  
`UPMS_Increment_16c_Boost_P55_Design_2026-12-26.md` `2d1205f626acaf35d0c6cfd213bc000c1e4f10501614c104144af8a3277c738c`  
`UPMS_Increment_16c_Boost_P54M_Sol_Review_2026-12-26.md` `f9b3c20bd7a4fc275142fc90321cd82ccc724dfb1041a58a899565dc21d6cfc5`  
`UPMS_Increment_16c_Boost_T145W_P49U_P33R6_P57_Sol_Review_2026-12-26.md` `42194884facd776d1896f5962412dfe002aa08ba7c68c8ec76013a4ce55aea7d`  
`UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`  
`UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382`  
`UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71`  
`src/upms/archive.py` `127bd2f3d36c0b5581d73d1aedb4716f1b258b9b5bc7fa64306d905304d5087f`  
`src/upms/physical_restore.py` `6ac770983cf64ff19a948c56bb181831c1810dd5fcbb50aed32a2ca6c313a5c3`  
`src/upms/restore.py` `81638357b40cbd8af529f1aec12f6704c18181b96980d6d8383254add5604168`  
`src/upms/logged.py` `4e11b3554d15c8cfc9f2f33dd620bd0c3648acce154df15428578d2e2ee63bad`  
`src/upms/scope_controls.py` `42a067427ee52c2f6e9b12b7e570b4fccea7cc6f1e3ba89c48dfafe81c0eb8f8`  
`src/upms/deletion.py` `87aa8522f9fb851d428aab04d67ffbc8f82bdcf18ecb135ee409474288738d24`  
`src/upms/daemon.py` `7089c14b890585de05c3b454f6cc8daba9a09c07b674d28723bba1efb74ea718`  
`src/upms/backup.py` `710c9e132ce038f93c524ed261bf1c08f673968f719d436d06b270eb03796460`  
`src/upms/README.md` `fc0b35fb672ac85cb5673e71f99797439f5f954ea6081794a3dcedc1e4055052`  
`src/upms/restore_command.py` `9a375e87539dc0df82462caf1dcb81ed3f69714944d4eebac268a2d1cd3f9769`  
`tests/test_replica.py` `caabc82ed0cdac66c0d203c46aa2470c0f22c0d5f8f0623fe4b0a9a13394d5e5`  

## For the owner

- **A, yes.** Large checks can finish. Bare results can live past 60 seconds.
- **B, yes.** Unrelated scopes can open. Affected scopes stay locked. Without proof of the boundary the whole restore stops.
- **C, yes.** A blocked main database gets its own answer. Scripts using the old answer need changing.
- **D, yes.** The first page warns after a lasting outage. For five minutes, or again after restart, only status warns.
