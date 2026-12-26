# D4 0.85 · Amendment 26, draft 5

26 December 2026 · SSDP 7.2.1 · Codex (AI) · **Candidate, not in force.** Five independent votes.

## A. A verdict is not a copy

**Old, core §14.2 (A15):** “Every opened copy and uncommitted derivative keeps the earliest of its attempt deadline and its applicable input deadlines.”

**New:** Every opened copy and uncommitted derivative keeps the earliest of its attempt deadline and its applicable input deadlines. A verdict allowed by D4 §15 may outlast that deadline.

**Old, D4 §15 Covered (A15):** “A caller's input has no deadline of its own.”

**New:** A caller's input has no deadline of its own. Past expiry an archive, restore or upgrade check may keep only its name, each item's identity and sealed digest, and whether it opened or equalled what it must equal. The verdict counts for those bytes while that check is authorized and renews nothing. Expiry leaves an unfinished item unchecked. Reopen it or report `key_deadline`. A later removal leaves the verdict standing and governs later acts.

**Evidence.** Core T180 adds “Require evidence U11.” Add below U10:

| Part | What is done | Required | Fault caught |
| --- | --- | --- | --- |
| U11 | Run each check past 60 seconds across items. Inspect what carries over. Separately change checked bytes, withdraw check authority, expire an item before verdict and delete a checked item. | The authorized control completes. Only §15 facts carry over. Changed bytes need a fresh check. Withdrawal refuses. Expiry leaves the item unchecked with no damage report. After deletion the authorized check continues. | Carried key or text, stale verdict, expiry reported as damage |

**Code.** Time items and bind verdicts at `archive.py:1488–1565`, `physical_restore.py:218–219` and upgrade.

## B. Keep the restore closed

**Old, D4 §14.4 step 3 (A17):** “An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps its scope closed.”

**New:** An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps the whole restore closed. Its known outcome stands.

**Evidence.** Replace the same sentence in A17 C-14.4-14. Extend X17 and C-14.4-16: “Inject a non-outage failure applying a committed permission revision. Require no completed restore record, new disposition, changed outcome or serving, including on restart. Start with the corrected handler and require the same restore to open with its cut and applied position recorded.” Keep X17's unresolved controls and C-18-27a's temporary pause.

**Code.** `restore.py:272–275,1075–1160` already refuses. Rebind I-51 to this sentence.

**Exits today.** A corrected program can finish staged replay at startup (`daemon.py:305–330`). A corruption restore can replace the stopped instance from an admissible base-backup cut and reads its surviving log (`physical_restore.py:278–330,380–408`). Archive replacement starts the old instance for the safety copy and can fail there (`restore_command.py:744–775,822–825`). A fresh archive destination ignores the set-aside local log. §14.4 still requires available copies and acknowledgment if proof fails. Protect the retained data and keys.

## C. The primary database

**Old, D4 §18 (A15 addition):** “`key_deadline`: a refusal for time (§15).”

**New:** `key_deadline`: a refusal for time (§15). `database`: a primary database outage blocks a required step. Requests follow authorization, §14.2 fields and fence precedence, and §13.1 accounting. At startup give `payload_unavailable{reason: database}` if the first connection cannot open or drops before registry admission without a registry refusal, or ordinary replay is blocked with the serving session alive. §5.4 registry refusals, M5 and step 3 `restore_incomplete` keep their answers.

**Evidence.** Add C-18-37, open: “Isolate first connection failure and loss before registry reading, registry refusal, first and retried startup replay, restore pause and M5. With the serving session alive, block a read, a reissue and a correction before entry, before decision and at delivery. Keep accounting usable for those checks. Require the applicable code and exact fields with holds and outcomes preserved. Separately fail accounting and require only the protocol identifier and `release_unavailable`.”

**Code.** `daemon.py:256–282,389–397,471–478,661–666,867–877` distinguishes these failures. Keep reissue's mapping at `restore.py:1494–1502`.

## D. Warn when the replica stops counting

**Old, core §12.7 (A23, assembled):**

> - no online replica is enabled, there is no verified off-machine archive and one could not be checked: "protection could not be checked";
> - no online replica is enabled and there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count);

**New:**

> - no online replica counts, there is no verified off-machine archive and one could not be checked: "protection could not be checked";
> - no online replica counts and there is no off-machine archive that is verified or could not be checked: "no verified off-machine archive" (an owner-declared copy does not count);

After the list add: “Status warns at once. L0 omits the first two warnings if the same enabled replica counted less than five elapsed minutes ago in this service run. Time asleep counts.”

**Old, D4 §14.5 (base with A23):** “While a warning holds, L0 carries one line, `Backup: ⟨condition⟩; see upms backup status`, counted within the L0 budget (§11.1). Status and L0 use the same conditions; several warnings share that one line.”

**New:** Show warnings due under core §12.7 on one L0 line, `Backup: ⟨condition⟩; see upms backup status`, within the L0 budget (§11.1).

**Evidence.** BK-6 oracle replaces “exactly in the warned cases” with “exactly in the warned cases, apart from the L0 wait of core §12.7”. Keep A23's comparisons. Add: “Exercise both archive warnings with a replica that counted just before restart and never since. Both surfaces warn immediately. After loss in one run, status warns immediately and L0 at five elapsed minutes since last credit, including sleep. Regaining credit earlier keeps L0 quiet.” T178 and C-14.5-17 use this oracle.

**Code.** Age credit at `daemon.py:449–468,558–589`. Delay only L0 at `backup.py:2477–2497`.

## E. Acknowledge the permission change that withdrew its own right

**Old, D4 §14.2 (A14):** “Apply current authorization and the post-restore admission gate before disclosing any phase or result.”

**New:** Apply current authorization and the post-restore admission gate before disclosing any phase or result. The authenticated current scope owner may receive only `result: {outcome: "committed"}` and the protocol identifier for their direct `set_permissions` that itself removed their effective `manage`. Prove the exact binding, matching canonical outcome, durable authenticated commit decision and loss of the right at that still-current revision. Apply to the first reply and identical retries after restore, fence and accounting checks. This authorizes no effect or other disclosure.

**Old, D4 §6.2 (A13):** “Recheck authority before any new effect or disclosure.”

**New:** Recheck authority before any new effect or disclosure. Apply §14.2's limited permission acknowledgment also on retry.

**Evidence.** Add to W-66 and RETRY-1(e): “Self-remove `manage` with and without `read`. Require the bare acknowledgment live, after reply loss and after proven restore with only the receipt. Require one revision. Separately withhold the decision after commit, exceed the fence deadline, change arguments, supersede the revision, change owner by fixture or retry under a restore hold. Require authorization or restore refusal without phase, request ID, outcome or deadline code. Fail only accounting: `release_unavailable` and protocol identifier alone. Withdraw `manage` separately from pending and decided requests: no phase or result. Restore `manage`: ordinary delivery.”

**Code.** Remove the owner-only phase bypass. Share live and retry acknowledgment checks (`logged.py:402–455,473–530,687–722,776–792,1069–1081`, `daemon.py:1334–1349`). Flush the `set-permissions` request ID to stderr before connecting (`cli.py:757–760,873–880,949–951`).

## Review 4

| Finding | Answer |
| --- | --- |
| F-A26-19 | No phase leak. Test restored receipt. |
| F-A26-20 | CLI retry identity. |
| F-A26-21 | Repeated short outages stay off L0 within a run. |
| F-A26-22 | Corrected startup can finish staged replay. |

## Quoted inputs (SHA-256)

- `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad`
- `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`
- `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382`
- `UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71`
- `UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_Architecture_Manual_Review_Candidate_6_34.md` `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`

## For the owner

- **A, yes.** Long checks can finish. Bare results outlast the minute.
- **B, yes.** Failure closes everything. Corrected code can finish the same staged restore. Setting aside the copy and omitting its log can lose changes and bring back deleted notes.
- **C, yes.** The reason names the database. “Payload” is imprecise here. A new code would cost callers another branch.
- **D, yes.** Recovery before five minutes keeps the first page quiet. After sleep it may warn briefly while the replica is checked again. In one run, repeated short outages may appear only in status.
- **E, choose 2.** After reply loss, confirmation would require the same ID and arguments. Today the CLI shows the connection error without ID or outcome. Supply `request_id` in JSON. Refusal can hide a commit. Option 1 leaves it unconfirmed. Option 3 loses confirmation on disconnect. Option 4 needs a §7.3 decision and prevents deliberate surrender. With `read`, check rights using `upms explain-access`. No ordinary command restores `manage`.
