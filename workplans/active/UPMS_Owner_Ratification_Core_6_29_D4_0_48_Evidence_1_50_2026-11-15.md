# UPMS Owner Ratification of Core 6.29 with Retrieval Annex 6.28, and of D4 0.48 with Evidence 1.50, with Decision D-165, 15 November 2026

15 November 2026 · ratified and decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification.** The author put five questions to the owner, each with a recommendation, in `UPMS_Owner_Questions_9_2026-11-15.md` (SHA-256 `829ab108fcf8d768de916ca53ea9eae871c09de1d20bc736fa57ae18119fd922`). The author then asked: "Shall I ratify core 6.29 and D4 0.48 with the defaults, as recommended?" The owner answered **"Ratify as recommended"** (15 November 2026).

The author reads that answer as covering questions 1 to 3: the two ratifications and the defaults. Questions 4 (which cloud drive, and the owner's own sign-in) and 5 (custody of the recovery kit) ask for facts and arrangements only the owner has; they are not decided here.

## 1. Ratified texts

Ratified at exactly these hashes; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted-current D3 core for UPMS, replacing core 6.26 (`4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14`) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted-current retrieval-and-scale annex, replacing the annex of 6.26 (`8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab`) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.41 (`302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` | Accepted executable evidence specification for Slice 1a-core, replacing evidence 1.43 (`1d519d117d9b133317445e12d624f101908430c992ee5ca4ff6b9575cb65651b`) |

**Unchanged and still accepted at their hashes:**
- the anonymous-review annex 6.7 (`UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md`, `ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e`) and the other annexes core 6.29 names as unchanged parts of it;
- the retrieval bench plan 1.2 (`UPMS_Retrieval_Bench_Plan_Candidate_1_2.md`, `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0`), part of evidence 1.50 as its §6.10;
- the host-check files of `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` (`tools/hostcheck/upms_hostcheck.py` `d2261be4…`, `test_upms_hostcheck.py` `dadd2cdd…`, `TEST_MATRIX.md` `478f6573…`, `mutants.py` `7b4fb9b6…`), verified unchanged on 15 November 2026;
- D1 1.22 and D2 1.11.

**What they change.** They realize D-163 and D-164 (`UPMS_Owner_Decisions_Optional_Backup_2026-11-15.md`):
- **Backup is optional and highly recommended**, through portable archives, an online replica, or both, automatic and manual, switchable at any time.
- **Archives** are compressed, encrypted to the owner's recovery key, signed and complete. They go to a local folder, a cloud drive through rclone, or a folder the owner declares off-machine, as a single updated copy by default or as dated copies keeping the latest N. A publication never overwrites the previous copy.
- **The protection statement** always says what the instance would lose.
- **An unproven restore** opens only on the owner's acknowledgment. Until each scope is reviewed, the instance serves only the owner and runs no model on it, and it discloses the interval that may be missing.
- **An operation whose outcome is unknown at restore is never guessed.** It stays contained until the owner resolves it with `upms restore resolve`. This also repairs a rule D4 0.41 had, which could infer a commit from preconditions holding at an earlier state.
- **Deletion** is "managed copies complete" until no copy can still hold the content, and "complete" only after that, including the owner's attestation where hand-made copies may exist.
- **Gate 0** needs an archive round trip through a real cloud target (probes P-13 and P-14) and no longer needs a second machine. The online replica, if enabled, still needs one.

The change histories quote every edit:
- core: `UPMS_Architecture_Manual_Candidate_6_27_Change_History.md`, `…_6_28_…` and `…_6_29_…` (A.37 to A.39), and the annex's A.38R;
- D4: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42_Change_History.md` to `…_0_48_…`;
- evidence: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44_Change_History.md` to `…_1_50_…`.

**Bound with.** Profile 0.54 (`UPMS_Pilot_Profile_Binding_Candidate_0_54.md`, `c3390717a0fb21889274b7d0b8d0512af0b4a251e8ffc5110b0b87602b7eae8c`) names these texts and stays a **proposal** until Gate 0, as every profile revision has.

**Reading note.** D4 0.48 reads "D1" as D1 1.20. D1 1.22 changed only F-39's retrieval clause, and its ratification records that D4 0.41's retrieval conforms to both; D4 0.48 changes no retrieval rule, so this reading stays conforming. The next D4 revision should name D1 1.22.

## 2. Evidence the owner relied on

All reviews are by Astra (GPT-6 Astra through Codex, OpenAI family), outside the Claude author family. Everything reviewed was written by Claude.

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_Core_6_27_Astra_Review.md` | `90708919ec7a894aa82b4ed535457e89cf8c4547a862ea8a51586a0d84f62e63` | NO-PASS for core 6.27 |
| `workplans/active/UPMS_Core_6_28_Astra_Review.md` | `e0f5abf0b4104c8fb12c4de4d5a1fcd3bcbdda97502a7fb9f31f157fc04f3026` | NO-PASS for core 6.28 |
| `workplans/active/UPMS_Core_6_29_Astra_Review.md` | `f536b1a9d51bccdc793b2c54b62e7e76efb8e74c88664cc87aa793a1504d72f4` | **PASS for core 6.29 with annex 6.28**; nonblocking F629-01 |
| `workplans/active/UPMS_D4_0_42_Optional_Backup_Astra_Review.md` | `f31604bc14acd8431a3122971d46ac3b0ca2293660f23effba5bbcd70735d0aa` | NO-PASS for D4 0.42 (SC-D442-01, F-D442-01 to F-D442-10) |
| `workplans/active/UPMS_D4_0_43_Backup_Repairs_Astra_Review.md` | `f4c4a377d21e96300301af1b53f52227c01fcc2abb15a84fbdd942285b35162a` | NO-PASS for D4 0.43 |
| `workplans/active/UPMS_D4_0_44_Backup_Repairs_Astra_Review.md` | `f482aa5b8c87da037895156b5942de507389eb1c4e4d0a474cf9e37583ebfbc6` | NO-PASS for D4 0.44 |
| `workplans/active/UPMS_D4_0_45_Backup_Repairs_Astra_Review.md` | `709d5011f70bb6d457a9bfd00744ca921f763e5b8724b27c8d3731ff1b16a052` | NO-PASS for D4 0.45 |
| `workplans/active/UPMS_D4_0_46_Backup_Repairs_Astra_Review.md` | `dbcbaa147b105480010720caaab740a9bdf1dd5b56da0e7a3fe50d19d72b5a3f` | NO-PASS for D4 0.46 |
| `workplans/active/UPMS_D4_0_47_Backup_Repairs_Astra_Review.md` | `7f2640a9ae5bfdb60aa89f6c4b8bea2cc1540a75be27675d26358e8d4f375f90` | NO-PASS for D4 0.47 (F-D447-01) |
| `workplans/active/UPMS_D4_0_48_Evidence_1_50_Astra_Review.md` | `6006d0a78cc073cfb3de5bdb7e0daa2d9439d57bf8698ee262d7e0b8854e0dd9` | **PASS for D4 0.48 with evidence 1.50 and profile 0.54**, conditional on core 6.29 and annex 6.28; no new finding |

Astra reviewed the texts, not realized results: no backup code exists yet.

## 3. Decision

| ID | Decision | Basis |
| --- | --- | --- |
| **D-165** | **The backup defaults**, each changeable later by the owner: automatic archives on at setup, daily at 03:00, at orderly shutdown (up to 2 min) and within 10 min after a deletion finishes purging; one updated copy per target (D-164); when dated copies are chosen, keep the latest 3; a one-line warning at session start, never blocking work, when no verified off-machine copy exists, when the newest is older than twice its period, or when the last attempt failed; on cloud drives, rclone's hard-delete option, with provider-kept versions listed until the owner confirms they are gone. | Question 3, accepted as recommended. The schedule, warning threshold and `keep_latest` are D4 0.48's initial defaults (§22), ratified above; the targets, their single-copy policy and the hard-delete flags are profile 0.54's, which bind the instance when a profile is accepted at Gate 0. |

## 4. Consequences and what this does not decide

- The implementation of Slice 1a-core follows D4 0.48, including backup and restore.
- **Gate 0 is not passed.** It still needs probes P-8 (local key store), P-13 (archive round trip through the cloud target) and P-14 (provider behaviour), and the earlier probe residuals.
- **Open owner questions:** question 4 (the cloud drive, and the owner's own sign-in with `rclone config`; Google Drive first needs the owner's own OAuth client) and question 5 (keeping the recovery kit in the password manager with a printed copy away from this machine, as under D-139).
- **Carried debts, nonblocking:** F629-01 (T177's attestation wording is weaker than core §12.7; D4 and evidence already use the stronger rule) goes to the next core revision; F-D122-01 (D1) and F625-01 (D2) as recorded.
- **Unchanged:** D1 1.22, D2 1.11, annex 6.7, the bench plan 1.2, the host-check files, and owner decisions D-1 to D-164.
- **Not accepted:** profile 0.54 and any implementation.
