# D4 0.85 · Amendment 26, draft 3

26 December 2026 · SSDP 7.2.1 · Codex (AI) · **Candidate, not in force.** Vote on each part separately.

## A. A verdict is not a copy

**Old, core §14.2 (A15 Text 1):** “Every opened copy and uncommitted derivative keeps the earliest of its attempt deadline and its applicable input deadlines.”

**New:** Every opened copy and uncommitted derivative keeps the earliest of its attempt deadline and its applicable input deadlines. A verdict allowed by D4 §15 may outlast that deadline.

**Old, D4 §15 Covered (A15 Text 2):** “A caller's input has no deadline of its own.”

**New:** A caller's input has no deadline of its own. Past expiry an archive, restore or upgrade check may keep only its name, each item's identity and sealed digest, and whether it opened or equalled what it must equal. The verdict counts for those bytes while that check is authorized and renews nothing. Expiry leaves an unfinished item unchecked. Reopen it or report `key_deadline`. A later removal leaves the verdict standing and governs later acts.

**Evidence.** Core T180 adds “Require evidence U11.” Add U11 after U10: “Complete each maintenance check across items past 60 seconds. Inspect all facts carried forward. Reject carried covered keys or opened data. Separately substitute checked bytes, withdraw check authority, expire before verdict and delete a checked item. Require a new check, refusal, unchecked without a damage report, and continued authorized checking, respectively.”

**Code.** Time items and bind verdicts at `archive.py:1488–1565`, `physical_restore.py:218–219` and upgrade.

## B. Keep the restore closed

**Old, D4 §14.4 step 3 (A17):** “An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps its scope closed.”

**New:** An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps the whole restore closed. Its known outcome stands.

**Evidence.** Make the same replacement in A17 C-14.4-14. Add to X17 and C-14.4-16, pending exercise: “Force a committed permission revision to conflict on replay. Require no completed restore record, new disposition, changed outcome or serving, even after restart. With the same log and a usable cut, require the record's cut and applied position.” Keep X17's unknown and damaged outcome controls and C-18-27a's temporary block.

**Code.** `restore.py:272–275,1075–1160` already refuses the whole restore. I-51 keeps its behavior and points to this revised sentence.

Exit by fresh restore with a corrected program or another admissible archive or cut that permits replay. Proof or acknowledgment under §14.4 still applies. An older archive cannot skip a surviving entry. No bypass or general resumption is specified.

## C. The primary database

**Old, D4 §18 `payload_unavailable` (A15 addition):** “`key_deadline`: a refusal for time (§15).”

**New:** `key_deadline`: a refusal for time (§15). `database`: a primary database outage blocks a required step. Requests follow authorization, §14.2 fields and fence precedence, and §13.1 accounting. Give `payload_unavailable{reason: database}` alone for failure to open the first connection or ordinary startup replay blocked with the serving session alive. §5.4 registry refusals, M5 session loss and step 3 `restore_incomplete` keep their answers.

**Evidence.** Add C-18-37, open: “Block first primary connection, first startup replay and replay retry, with standby usable. Require the startup answer. Separately check registry refusal, restore pause, reissue with and without accounting, and M5 with a live connection. Require exact codes and fields, holds and known outcomes.”

**Code.** Map the first connection and replay at `daemon.py:256–282,389–397,471–478,661–666`. Check M5 before accounting at `867–877`. Reuse `restore.py:1494–1502` for reissue.

## D. Warn when the replica stops counting

**Old, core §12.7 (A23, assembled):**

> - no online replica is enabled, there is no verified off-machine archive and one could not be checked: "protection could not be checked";
> - no online replica is enabled and there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count);

**New:**

> - no online replica counts, there is no verified off-machine archive and one could not be checked: "protection could not be checked";
> - no online replica counts and there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count);

After the list add: “Status shows these warnings at once. L0 omits the first two if the same enabled replica last counted less than five elapsed minutes ago in this service run. Time asleep counts.”

**Old, D4 §14.5 (base with A23):** “While a warning holds, L0 carries one line, `Backup: ⟨condition⟩; see upms backup status`, counted within the L0 budget (§11.1). Status and L0 use the same conditions; several warnings share that one line.”

**New:** Show warnings due under core §12.7 on one L0 line, `Backup: ⟨condition⟩; see upms backup status`, within the L0 budget (§11.1).

**Old, BK-6 (A23):** “In every run compare both status commands and the one L0 warning line within budget, with no line where no warning applies.”

**New:** Compare both status commands and L0 within budget. For both warnings, a replica that never counted warns immediately, including after restart. After loss, status warns at once and L0 starts at five minutes since credit, including sleep. Recovery before expiry leaves L0 quiet. T178 and C-14.5-17 use BK-6.

**Code.** Track last credit on the elapsed clock at `daemon.py:449–468,558–589`. Apply the delay only to L0 at `backup.py:2477–2497`.

## Review 2

| Finding | Answer |
| --- | --- |
| F-A26-01 | Check authority governs reuse. |
| F-A26-02 | Expiry is unchecked, with a time refusal if unfinished. |
| F-A26-03 | Fresh restore can exit. |
| F-A26-04 | Core closure governs. |
| F-A26-05 | Record follows completed replay. |
| F-A26-06 | No partial opening. |
| F-A26-07 | Registry refusal stands. First connection is separate. |
| F-A26-08 | M5 comes first. |
| F-A26-09 | Restore pause keeps its name. |
| F-A26-10 | Require prior credit. Count sleep to age stale credit. |
| F-A26-11 | Delay follows the list. |
| F-A26-12 | Replace BK-6's actual sentence. |

## Quoted inputs (SHA-256)

- `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382`
- `UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71`
- `UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Architecture_Manual_Review_Candidate_6_34.md` `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`

## For the owner

- **A, yes.** Long checks can finish. Bare results outlast the minute.
- **B, yes.** A failed replay keeps everything closed, possibly until a repair or another usable backup.
- **C, yes.** The reason names the database. “Payload” is imprecise here, but a new code would cost callers another branch.
- **D, yes.** A replica that never worked gives an immediate warning. After recent success, the first page can stay quiet for five minutes.
