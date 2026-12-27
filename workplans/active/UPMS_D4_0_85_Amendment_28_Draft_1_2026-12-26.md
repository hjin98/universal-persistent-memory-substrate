# D4 0.85 and evidence 1.89 · Amendment 28, draft 1 · Small corrections

26 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6), author · **Candidate, not in force.** Codex reviews. The owner decides.

It corrects sentences that cannot be true or that can be read in two ways. It adds no mechanism. The old sentences are those in force with Amendments 1 to 23 and 25 to 27. "The code" is F153. "P65B" is the finished repair of the owner's acknowledgements, not yet part of F153. Points 1 to 8 can be ratified without point 9, which also needs one sentence of the core.

| Point | Subject | Behavior changes? |
| --- | --- | --- |
| 1 | A deadline test that cannot be run | No |
| 2 | "An export" of a waiting replacement | No |
| 3 | Which replies to the owner need an accounting entry | Not against F153; two or three lines of P65B |
| 4 | The table of schema steps | No |
| 5 | Which part of the new secondary is named | No |
| 6 | "Require no acknowledgement" in W-67 | No |
| 7 | What a missed deadline means | No |
| 8 | A refused direct capture in W-67 | No |
| 9 | Eight owner commands without a request identity | No; **SERIOUS CHALLENGE to D3** |

## 1. A deadline that a permission change does not have

**Place.** Evidence, the text that Amendment 26 E adds to W-66 and RETRY-1(e).

**Old:** "Separately withhold the decision after commit, exceed the fence deadline, change arguments, supersede the revision with `manage` still absent, change owner by fixture or retry under a restore hold."

**New:** Separately withhold the decision after commit, change arguments, supersede the revision with `manage` still absent, change owner by fixture or retry under a restore hold.

**Added at the end of the same text:** Hold an earlier send open while the change commits (`release.mid_send`): require the bare acknowledgment without a wait for that send, and no deadline code. A test that gives the change a fence by fixture checks a defence only and does not count for this row.

**Why.** Core §9.4: "Permission narrowing no longer uses it (§6.7)", where "it" is the release fence. So this change has no deadline to exceed. This is Codex's SERIOUS CHALLENGE F-B65-07. The core is right and the evidence row was wrong; D3 does not change.

**Code.** Nothing. One test case is needed; the fixture in `test_p47.py:1574–1597` may stay.

## 2. No export exists

**Place.** Evidence, W-93 (c) (Amendment 18).

**Old:** "Every other read and an export: the state, no byte of the text."

**New:** Every other read: the state, no byte of the text.

**Why.** No command of D4 §§19 and 20 exports text. An archive is no reader's export: it holds the sealed text by design (§14.5).

**Code.** Nothing. **Evidence.** W-93 (c) itself.

## 3. Replies to the owner without an accounting entry

**Place.** D4 §13.1, the sentence on the size-only accounting entry (as changed by Amendment 16), which ends: "so that the release accounting of §10.10 covers every result."

**Old (its first words):** "A response without memory content (an envelope-only response, a write acknowledgement)". Amendment 16 changed "A" to "Any other". These words stay.

**New, added after "covers every result.":**

> These replies by direct entry need no entry, because they carry no memory content and acknowledge no write that the entry would have to cover:
> 1. **A view of the state** of the service or of an operation: `status`, `hostcheck`, `explain-capture`, the backup's status, inventory and recovery kit, the state of a rebuild, what `restore resolve` and `restore review` show before a choice, and the question about copies outside UPMS (§12.6). `deletion-status` is not one of them.
> 2. **The answer to an acknowledgment or attestation of an unproven restore that leaves the instance closed.** It gives only the restore's state. The restore's own durable record is the evidence.
> 3. **A refusal before the operation starts.** It names its reason. §18 keeps its own rule for `restore_incomplete`.
> 4. **A refused direct capture** (`upms add`). It keeps the code of §8.2 or §18 and never claims that nothing was saved.
>
> Every other write acknowledgement by direct entry needs its entry. For agent sessions and captured turns nothing changes.

**Why the old text fails.** Read strictly, it asks for an entry on every reply. Then it contradicts §18 (Amendment 9): "`status`, `hostcheck` and the backup's status, inventory and configuration still answer", at a time when no entry can commit.

The five questions behind it, each with the recommended reading first:

| Question (P65B report) | Recommended | What the other reading would cost |
| --- | --- | --- |
| (a) Views of the state | No entry | The owner could not see why nothing commits, and eight commands need new code. Codex reads it this way (F-B65-09) |
| (c) What is acknowledged while a restore stays closed | The restore's state only, without an entry | About ten lines to write the entry as the restore writes; a failure would hide an acknowledgment that stands |
| (d) A conflict between the two copies of the log | The owner hears `recovery_log_unavailable{reason: log_conflict}`; agent sessions and captured turns get `release_unavailable` | The owner hears only `release_unavailable` and must look in the backup's status for the cause. Codex asks for this (F-B66-07) |
| (e) The question about outside copies | A view, not a deletion status. The answer to it is a write and has its entry | A release record for each question, and no question while nothing commits |
| (f) A refused `upms add` | No entry, its own code | With the standby out, the owner hears only `release_unavailable`; about five lines |

Question (b) is point 9.

**Code.** F153: nothing for this point. P65B: in the log-conflict branch of `daemon.py` (its lines 844–847), send only agent sessions and captured turns to `_outage_refusal`; the owner's requests keep the reason, as in F153. The entries that P65B adds for the other acknowledgements stay required. A backup configuration that is admitted and then blocked by the conflict still gets `release_unavailable`, as F-B66-07 asks: it is not refused before it starts.

**Evidence.** C-13.1-7 gets "or a direct-entry reply that §13.1 excepts," after "a `search` answer under §10.5,". CM-8 ORDER-1 adds: "(c) With `account.before_commit` failing, ask for each excepted view, acknowledge a restore that stays closed, send an owner's request during a log conflict, and block a direct capture: each gives its own answer and no memory content. The same failure under `upms config` and a rotation gives `release_unavailable` alone."

## 4. The table of schema steps

**Place.** D4 §5.4, the table of Amendment 8, a new row before "The steps of this code up to some step below 40, none left out".

**Old:** no row. A registry with every step up to 45, 46, 47 or 48 falls to "Any other set", which is `REJECT` three times.

**New:**

> | Every step of this code up to 45 or a later one, none left out, with a later step still missing | `REJECT` | `MIGRATE` | `MIGRATE` |

**Why.** §5.4 says "A later step extends this table when it is added." Steps 45 to 49 were added and the table was not extended. Read literally, an instance at one of those steps could not be upgraded.

**Code.** Nothing: `db/migrate.py:165–168` already admits exactly these. **Evidence.** T16(a) U3 covers "every registry that the table admits".

## 5. Which part of the new secondary is named

**Place.** D4 §18, row `replica_unavailable` (Amendment 9).

**Old:** "`replacement_standby_required` (no new standby)"

**New:** `replacement_standby_required` (the new standby is absent, silent or behind; or the other parts are ready and the payload mirror is absent or incomplete)

**Added after the list of reasons:** While the present state of the parts is not known, no reason is given.

**Why.** The service also waits for a standby that is behind and for the payload mirror. The old list has no word for either, so the owner's reason would be false or missing (F-B42-04, F-B46-06).

**Code.** Nothing: `replica.py:172–179` does this. Its README reading I-159 becomes text. **Evidence.** W-39 adds: "A silent standby, a standby that is behind, and an incomplete mirror with the other parts ready → `replacement_standby_required`. No current look at the parts → no reason."

## 6. "Require no acknowledgement"

**Place.** Evidence, W-67 (Amendment 14).

**Old:** "For the replica-confirmed cut independently prove the log decision can complete while the result still cannot be released. Require no acknowledgement."

**New:** For the replica-confirmed cut independently prove the log decision can complete while the result still cannot be released. While the reply's entry cannot commit, require `release_unavailable` alone and no acknowledgement.

**Why.** Without a condition, the last sentence also forbids the acknowledgement once the entry can commit again. §13.1 allows it then.

**Code.** Nothing. **Evidence.** The row itself.

## 7. What a missed deadline means

**Place.** D4 §18, row `barrier_deadline_failed` (Amendment 14).

**Old:** "§13.2. §14.2 gives the fields and precedence"

**New:** The change is in force and new answers no longer use what it removed or replaced. Its confirmation is still open, because an earlier answer or a worker that may hold the old material has not provably ended (§13.2). It is not a failed change. The same request, sent again, gives the confirmation once they have ended. §14.2 gives the fields and precedence

**Why.** The code's name says "failed", and no text tells the owner that the deletion or correction holds. Amendment 21 settles who is waited for, not this meaning.

**Code.** Nothing; the reply still carries only its code. **Evidence.** T02(b) already checks that the restriction is in force and that the same request later succeeds.

## 8. A refused direct capture in W-67

**Place.** Evidence, W-67 (Amendment 14).

**Old:** "Test the capture rule in both cases, independently of the log-writing request and post-restore admission checks."

**New:** Test the capture rule in both cases, independently of the log-writing request and post-restore admission checks. An owner's direct capture gets `replica_unavailable` in both (§13.1); every other capture gets `release_unavailable` alone in the second.

**Why.** It follows from point 3, exception 4. Without it W-67 asks for `release_unavailable` where §13.1 would not (F-P65B-04).

**Code.** Nothing.

## 9. Eight owner commands without a request identity (needs the core)

**SERIOUS CHALLENGE, D3.** Core §4.3 says: "Every mutation has a principal- and tenant-scoped request identity". Eight owner commands have none: `approve`, `scope_key_rotate`, `backup_run`, `backup_reconcile`, `restore_acknowledge`, `restore_attest_continuity`, `restore_repair_payloads`, `restore_prepare_live`. D4 cannot except them alone.

**Recommended: say so in both texts.**

*Core §4.3.* **Old:** "Every mutation has a principal- and tenant-scoped request identity," **New:** Every mutation, except the owner's direct service controls that D4 §6.2 names, has a principal- and tenant-scoped request identity,

*D4 §6.2.* **Old:** "Every mutating call carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`." **New:** the same sentence, followed by: Eight direct-entry controls carry none and store no result for a retry: `approve`, `scope_key_rotate`, `backup_run`, `backup_reconcile`, `restore_acknowledge`, `restore_attest_continuity`, `restore_repair_payloads` and `restore_prepare_live`. If their answer is lost or is `release_unavailable`, what they did stands. The owner looks at the state first. A repeat is a new request, judged against the present state.

*Evidence, W-11.* **Old:** "Call without one → refused, nothing committed (D4 names no code: route the gap to D4)" **New:** Call without one → refused, nothing committed (D4 names no code: route the gap to D4), except the eight controls of §6.2. For each of these, lose the answer and repeat: the state shows what the first did, and the repeat is judged against it. N-11 follows.

**Why.** "A retry follows §6.2" (§13.1) promises a stored result that these eight do not have.

**The other choice** gives all eight an identity and a stored result. It is safer against a double backup or rotation, but it is a design of its own with new code for each.

**Code.** Nothing for the recommended choice.

## Not in this amendment

- **F-B52-05.** The brief names it for the table of point 4, but it is about something else: a checkpoint name that the owner chose, longer than 32 reference tokens, cannot be continued by an agent. It needs a rule and a new refusal.
- **Request identities that are not shown.** `upms add` (F-P65B-05), and also `upms delete`, `correct` and `redact`, choose an identity and do not show it. After a lost answer or the code of point 7 the owner cannot send *the same* request again; a second `upms add` makes a second record. A committed deletion goes on by itself. The repair is small, as for `set-permissions` in Amendment 26 E, but it is a change of the commands. I recommend it as the next small package.
- **P65, order of the key-store and replica steps inside a commit.** The caller cannot see it, and Amendment 14 ("the first required step that is blocked") is enough.
- **P65, stored result `requested` beside the later `serving_blocked`.** Amendment 14 settles it in §14.1.

## Limits

- I read texts and code. I ran nothing and measured nothing. "Nothing" under Code means that reading found no difference.
- What a repeat does for each of the eight commands is read for `approve` and the two restore answers, and only in outline for the others. W-11 as changed tests it.
- Points 3 (a) and (d) decide against Codex's findings F-B65-09 and F-B66-07 in part. Codex should look there first.

## Quoted inputs (SHA-256)

| File | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §§4.3, 6.7, 9.4 |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.4, 6.2, 8.2, 10.10, 12.6, 13.1, 18 to 20 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | W-11, N-11, RETRY-1, CM-8, T02, C-13.1-7 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | §5.4, T16(a) |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | §18, W-39 |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | §§6.2, 13.1, T02(b) |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` | §§8.2, 13.1, 14.1, 14.2, 18, W-66, W-67 |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` | §13.1, C-13.1-7 |
| `UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` | `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71` | §18, W-68 |
| `UPMS_D4_0_85_Amendment_18_Draft_4_2026-12-26.md` | `dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519` | W-93 |
| `UPMS_D4_0_85_Amendment_21_Draft_5_2026-12-25.md` | `a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12` | the deadline |
| `UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md` | `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311` | E |
| `UPMS_Increment_16c_Boost_P65_P66_Sol_Review_2026-12-26.md` | `7e36bd73b079602868017f7be308ef651edb131710a48507727b52a4b954755b` | F-B65-07, -09 |
| `UPMS_Increment_16c_Boost_P65_Report_2026-12-26.md` | `1af69f5275de48f1f138417f694414e237c142d5947e56877a2b345d8018db4d` | its three readings |
| `UPMS_Increment_16c_Boost_P65B_Report_2026-12-26.md` | `9db9809fb48ddcfb939fa65bd80f73863caa41739a3fe283c4bfcc7cc29015a2` | its five questions, F-P65B-04, -05 |
| `UPMS_Increment_16c_Boost_P71_Claude_Review_2026-12-26.md` | `ccf4c8494903157a60a8fb95dd9a1bec8942a6d8e328da99eb31a46afdb47442` | question 3 |

F-B66-07 is in `UPMS_Increment_16c_Boost_P70_Sol_Review_2026-12-26.md`, F-B46-06 and F-B52-05 in the reports under `boost/M/workplans/active`.

## For the owner

1. This amendment repairs sentences; it adds nothing new to the product.
2. Two tests asked for things that do not exist, and they now ask for what can be tested.
3. You can always see the state of the service, even while it cannot record anything.
4. When a request of yours is refused before it starts, or a memory you typed is not accepted, you are told the reason.
5. Agents still get nothing that is not recorded first.
6. When a deletion or correction reports that its confirmation is late, the change already holds; only the proof that older answers have ended is still missing.
7. The upgrade table now lists the versions that the program already upgrades.
8. Eight of your maintenance commands cannot be repeated under the same identity, so after a lost answer you look at the state first; this also needs one sentence in the architecture text.
9. Codex reads two of these points more strictly, which would hide the reason from you in some failures.
10. I recommend all nine points; the eight without the architecture sentence can also be decided alone.
