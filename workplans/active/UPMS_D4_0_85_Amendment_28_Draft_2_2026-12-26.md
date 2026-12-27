# D4 0.85 and evidence 1.89 · Amendment 28, draft 2 · Small corrections

26 December 2026 · SSDP 7.2.1 · Codex, author · Candidate for Claude review and owner ratification.

The old wording is D4 0.85 and evidence 1.89 with Amendments 1 to 23 and 25 to 27, and core 6.34 as amended. Points 1 to 8 can be decided separately from the D3 challenge in point 9. Point 8 uses point 3's capture rule.

`code/src/upms/` is the supplied F153 snapshot. `p65b/` holds the three files from the P65B change, now merged according to the brief. The local F153 copy lacks P65B's reply wrapper, so code references distinguish the two snapshots. The changes reuse existing checks and records.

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

## 3. Which owner replies need an entry

**Place.** D4 §13.1, the size-only sentence as amended by A16 and the retry sentence from A14.

**Old.** “Any other response without memory content (an envelope-only response, a write acknowledgement), other than a `search` answer that §10.5 gives a release record, commits instead a **size-only accounting entry** with its `E_ref`, carrying no content, before it is handed to the send owner, so that the release accounting of §10.10 covers every result.” “A retry follows §6.2 under current release rules.”

**New.** Any other response without memory content, except a reply listed below or a `search` answer that §10.5 gives a release record, needs a size-only entry with its `E_ref` before send. The entry carries no content. A same-request retry under §6.2 follows the original binding and current release rules.

**Owner replies exempt from a §13.1 entry, after the applicable checks**

- Content-free diagnostics from `ping`, `status`, `hostcheck`, `explain-capture`, backup status, backup inventory without a rescan, and rebuild status.
- A reauthenticated restore acknowledgment or continuity attestation that leaves the instance closed. Report only its state and any acknowledgment or attestation established by the durable restore record.
- The direct owner's early log-conflict refusal under §18.
- A direct capture proved blocked before commit, with no prior committed capture under that identity. Give its applicable refusal without a saved acknowledgment or pending pair. Apply ordinary delivery rules after commit or when the outcome is uncertain. Preserve §18's restore rules.

Other views follow the applicable release checks. This includes `deletion-status` and the pre-choice views of `restore resolve` and `restore review`, which can expose protected targets and settings. Apply ordinary accounting to admitted writes and governed agent and captured-turn replies. Preserve the A14 failure envelope, the A17 rules for `restore_incomplete` and I-78’s agent accounting and framing boundaries.

**Place and old.** D4 §14.4 step 2, after “Step 3 then runs with the latest available log, and the instance opens under containment (§14.6).”

**New addition.** While a reauthenticated restore control leaves the instance closed, its reply follows §13.1's closed-restore exception.

**Place and old.** D4 §18, `recovery_log_unavailable` row. Its description starts “§14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable”.

**New addition.** At the early log-conflict gate, after authentication and applicable authorization and before operation admission, give the direct owner only `recovery_log_unavailable{reason: log_conflict}` and the protocol reply identifier. Governed agent and captured-turn replies follow §13.1. Admitted backup configuration follows ordinary delivery rules even when the conflict blocks its transaction.

**Why.** A9 keeps certain diagnostics reachable while the service is blocked. A16's general wording can require a commit for those replies even then. Acknowledging a durable restore decision is different from claiming that replay finished.

| Choice | Recommended reading and cost | Other reading and cost |
| --- | --- | --- |
| Diagnostics and closed restore | Keep the named diagnostics and the durable closed-restore report available without a second write. | Require an entry for these replies, which can hide why service is blocked and needs an accounting path while the restore stays closed. |
| Early owner log conflict | Show the owner the conflict at the early gate, which needs a small P65B routing change. | Require ordinary accounting at the gate, which leaves the owner with a generic failure and a separate backup status check to learn the cause. |
| Direct capture | Keep the refusal reason when the capture is proved to have stopped before commit, using the existing commit and publication boundaries. | Account even for a proved precommit refusal, which can hide its reason while accounting is blocked. |

**Three separate choices.** The old §13.1 sentence above applies to all three. For inventory, A9 §18 also says “`status`, `hostcheck` and the backup's status, inventory and configuration still answer.” Add the recommended sentences to §13.1 after the exception list. For the recommended rescan choice, also replace the quoted A9 sentence with “`status`, `hostcheck`, backup status and backup inventory without a rescan still answer. Backup configuration keeps its own admission and delivery rules.”

| Reply and what both snapshots do today | Recommended new sentence and code effect | Other reading and cost |
| --- | --- | --- |
| A backup inventory rescan can record missing and verified returning copies, then returns findings without a reply entry. | A rescan accounts for its reply as a write. Use the existing write-reply path for rescans at `daemon.py:1137–1141` and `p65b/daemon.py:910–945,1175–1179`. Findings can stand after failed delivery. | Except rescans too, which keeps the present reply path and lets a write report findings without an entry. |
| A reauthenticated recovery-kit offer can create the first archive signing key and returns fresh private recovery material even when it reuses the signing key. | A recovery-kit offer needs a size-only entry before delivery, with the kit kept under §15's custody rules. Use the existing accounting path at `daemon.py:1198–1205` and `p65b/daemon.py:933–945,1236–1243`. The entry holds no kit, code or secret. The first signing key can stand after failed delivery and the owner can request another offer (`backup.py:840–849`). | Except the whole offer as a reauthenticated custody reply, which preserves today's delivery and also excepts initial signing-key creation. |
| The outside-copy question checks tenant ownership, shows deletion and copy state and returns a confirmation token without a reply entry. The answer uses logged writes. | The outside-copy question follows the protected release rule for deletion status, and the answer keeps §12.6's write and reply rules. Use the existing protected release path at `daemon.py:1745–1757,1780–1787` and `deletion.py:1208–1245,1248–1275`. A blocked release withholds the question and token. | Except the question as a narrowly authorized owner prompt, which keeps the present path and discloses its copy state without a release record. |

**Code.** Bare source filenames above and here are under `code/src/upms/`. The rescan records findings at `archive_ops.py:461–489`. Keep P65B's accounting on admitted writes (`p65b/daemon.py:910–945,2394–2400`). At its early gate (`p65b/daemon.py:839–850,1494–1510`), return the named diagnostic only to the authorized direct owner. Keep the ordinary inventory route open and apply delivery checks to rescans (`daemon.py:839–849`). F153 sends the raw conflict even to captured turns (`daemon.py:839–849,883–884`). Backup configuration passes this gate, and `replica.py:219–221` can block its transaction and reply entry. Use the authorized restore results from `daemon.py:998–1021` and `restore.py:691–714,730–769,839–848` to bound the closed-restore exception. Use existing release checks for the protected pre-choice restore views at `daemon.py:1023–1039,1067–1083`. Point 8 gives the capture boundary.

**Evidence.** In A16's C-13.1-7, old “A response without memory content, other than a page carrying the notice (W-77, awaited) or a `search` answer under §10.5,” becomes “A response without memory content, other than a page carrying the notice (W-77, awaited), a `search` answer under §10.5, or a reply excepted by §13.1,”. Add the following part to the CM-8 ORDER-1 oracle after “and the retry returns the acknowledgement with its entry committed before send”. Use W-68 for the closed restore and W-91 for the outside-copy question.

> Prove each injected fault fired. With reply accounting blocked, check each listed diagnostic and the closed-restore reply for its allowed fields and no reply entry. Verify the restore record separately. At the early conflict compare exact wire fields and durable records for the direct owner, a governed agent call and a valid captured turn. Separately admit backup configuration before blocking its transaction. Require only `release_unavailable` and the protocol identifier on governed replies whose entry cannot commit. Check that backup status still names the conflict. For rescan and both first and later kit offers compare durable effects and reply entries before send, then block only the entry after the operation. Verify the entry holds no kit material. For the outside-copy question, fail protected release after authorization and require no question or token. Verify the release precedes send in the usable control and keep the answer's ordinary write check.

Keep F-B66-07's fixture repair. Use `bare` at the two accounting boundaries in `tests/test_logged.py:799–818` and verify that both controls reach the injected fault. The admitted configuration check in BK-6 expects bare `release_unavailable` when accounting is blocked.

## 4. The table of schema steps

**Place.** D4 §5.4, the table of Amendment 8, a new row before "The steps of this code up to some step below 40, none left out".

**Old:** no row. A registry with every step up to 45, 46, 47 or 48 falls to "Any other set", which is `REJECT` three times.

**New:**

> | Every step of this code up to 45 or a later one, none left out, with a later step still missing | `REJECT` | `MIGRATE` | `MIGRATE` |

**Why.** §5.4 says "A later step extends this table when it is added." Steps 45 to 49 were added and the table was not extended. Read literally, an instance at one of those steps could not be upgraded.

**Code.** Nothing: `db/migrate.py:165–168` already admits exactly these. **Evidence.** T16(a) U3 covers "every registry that the table admits".

## 5. Which part of the new secondary is named

**Place.** D4 §18, `replica_unavailable` row (A9).

**Old.** “Also, after a restore with the online replica enabled, every read, capture and change of the memory until the new secondary is ready, with the first `reason` that applies: `log_copy_unavailable` (the off-site log copy is missing, unreachable or not yet level), `replacement_standby_required` (no new standby), `secondary_kms_unavailable` (its key service is not ready).”

**New.** After a restore with the online replica enabled, refuse memory reads, captures and changes until the new secondary is proved. If the log copy is unproved, give `log_copy_unavailable`. Otherwise, if the standby is unproved, give `replacement_standby_required`. Otherwise, if the keys are unproved, give `secondary_kms_unavailable`. With all three proved, give `replacement_standby_required` while final secondary proof is still required. Omit the reason if the observation is stale, absent or for a different replacement.

**Why and code.** A silent or behind standby is unproved. The mirror or final check can keep the gate closed after the three parts answer. This matches `code/src/upms/replica.py:166–199` and the proof and gate in `code/src/upms/daemon.py:558–571,839–849,1491–1504`. No code change.

**Evidence.** W-39 (A9), old “No new standby; a standby without its key service; both missing; the log copy unreachable besides → `replacement_standby_required`, `secondary_kms_unavailable`, `replacement_standby_required`, `log_copy_unavailable`, each for a read, a capture and a change, none with a pending request; each of the five operations that A9 excepts answers.”

**New.** For owner reads, captures and changes, check exact reasons and precedence with a missing, silent or behind standby, missing keys with a proved standby, and a missing log copy together with either fault. With all three parts proved, withhold final proof with an incomplete mirror and separately at the final check. Require the standby reason in both cases. With stale, absent or different-replacement evidence omit the reason. Require no pending pair. Check the A9 diagnostic paths under point 3. An agent whose entry cannot commit gets only `release_unavailable` and the protocol identifier.

## 6. "Require no acknowledgement"

**Place.** Evidence, W-67 (Amendment 14).

**Old:** "For the replica-confirmed cut independently prove the log decision can complete while the result still cannot be released. Require no acknowledgement."

**New:** For the replica-confirmed cut independently prove the log decision can complete while the result still cannot be released. While the reply's entry cannot commit, require `release_unavailable` alone and no acknowledgement.

**Why.** Without a condition, the last sentence also forbids the acknowledgement once the entry can commit again. §13.1 allows it then.

**Code.** Nothing. **Evidence.** The row itself.

## 7. What a missed deadline means

**Place.** D4 §18, `barrier_deadline_failed` row (A14).

**Old.** “§13.2. §14.2 gives the fields and precedence”

**New.** The restriction is in force. Confirmation awaits proof that the affected earlier sends and holders have cleared (§13.2). An authorized retry of the same request still has to pass the remaining decision and delivery checks in §14.2. That section gives the fields and precedence.

**Why and code.** A14 and A21 already make the restriction take effect before the wait. Clearance can still leave the decision or delivery blocked. The code and fields stay as they are (`code/src/upms/release.py:702–745`). **Evidence.** T02(b) checks the restriction and original binding. W-66 holds the fence and then checks the remaining dependency or failed accounting.

## 8. A refused direct capture in W-67

**Place.** Evidence, W-67 capture checks (A14), with point 6 applied.

**Old.** “Isolate a capture's mirror failure with accounting usable. Repeat with the standby cut that prevents accounting. Test the capture rule in both cases, independently of the log-writing request and post-restore admission checks.”

**New.** Run the isolated mirror cut with accounting usable and the standby cut with accounting blocked, on both owner direct capture and captured turns. Keep these separate from the log-writing request and post-restore gate. Prove commit state independently of the reply. Test a proved precommit refusal separately from a cut after commit but before payload publication. A proved precommit direct refusal gives `replica_unavailable` without a reply entry. A governed replica refusal gives recorded `replica_unavailable` when accounting can commit and only `release_unavailable` and the protocol identifier when it cannot. Apply governed delivery to an uncertain direct capture too. In these refusal cases require no saved acknowledgment on the wire and no pending pair. Check the durable effect and result separately.

**Why and code.** Mirror publication can fail after commit (`code/src/upms/capture.py:261–280,640–652`). An uncertain standby commit can also raise `replica_unavailable` (`code/src/upms/replica.py:230–255`). F153 can pass either direct error through raw and accounts for replica refusals of captured turns (`code/src/upms/daemon.py:1313–1348`). P65B's wrapper accounts after the handler returns (`p65b/daemon.py:918–945)). Apply point 3 at the existing capture and delivery boundaries for raised refusals too. **Evidence.** W-67 as amended here.

## 9. Separate D3 decision on client request identity

**SERIOUS CHALLENGE — core §4.3.** The core promises a scoped request identity and same-request idempotency for every mutation. Several owner commands can commit an effect without taking a client request identity. After a lost answer the owner can be left with a choice to inspect state or risk another effect. Continuity attestation already binds and stores its result internally, but that does not give its caller the interface promised by the core. D4 alone cannot narrow that promise. Route this point to the D3 owner for a separate decision.

| Choice | Cost |
| --- | --- |
| Recommended. Enumerate the exceptions in D4 and authorize exactly those exceptions in the core. | Keeps the existing interfaces and asks the owner to inspect state before repeating. |
| Require a client identity for every control that can mutate. | Gives a same-request interface and needs a separate design for binding, stored results and recovery, including one-time custody material. |

**Core §4.3, old.** “Every mutation has a principal- and tenant-scoped request identity, an expected revision where applicable, and same-request, same-payload idempotency; reusing an identity with different arguments is an explicit conflict.”

**New.** Every mutation other than the direct owner controls explicitly listed in D4 §6.2 has a principal- and tenant-scoped request identity, an expected revision where applicable, and same-request, same-payload idempotency. For a bound request, reusing its identity with different arguments is an explicit conflict.

**D4 §6.2, old.** “Every mutating call carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`.”

**New.** Every mutating call subject to the request-binding rule carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`. The direct owner controls without a client-chosen request ID are `approve`, `scope_key_rotate`, `backup_run`, `backup_reconcile`, `restore_acknowledge`, `restore_attest_continuity`, `restore_repair_payloads` and `restore_prepare_live`. Backup inventory with a rescan and recovery-kit offers also take no client-chosen request ID and can write state. Both forms belong to the same exception whichever accounting choice is made. Preserve existing internal bindings and operation-specific recovery. A lost reply or `release_unavailable` can leave the outcome unknown to the caller. Inspect state before repeating. A repeat can have another effect.

**D4 §6.2, Result records, old (A13).** “Store the first terminal operation result, including a terminal error, under its original binding.”

**New.** For calls subject to the request-binding rule, store the first terminal operation result, including a terminal error, under its original binding.

**Why and code.** The eight P65B controls omit a client ID at admission (`code/src/upms/daemon.py:998–1021,1085–1111,1143–1170,1880–1886`). The two additional forms can also write, as point 3 shows. Continuity uses an internal binding and a durable attestation (`code/src/upms/restore.py:730–769,839–848`). The recommended core decision keeps those interfaces and their recovery paths. Point 3 separately changes reply accounting.

**Evidence.** W-11 old heading “Every mutating call carries `request_id`” and oracle “Call without one → refused, nothing committed (D4 names no code: route the gap to D4)” become:

> Calls subject to the request-binding rule carry `request_id`. For those calls, omit the ID and require refusal and no commit (D4 names no code: route the gap to D4). For each listed owner control, cut before effect and separately after effect before delivery. Check durable state independently of the wire reply. Repeat the request and check its operation-specific outcome separately. For continuity attestation verify the existing internal binding and stored result. Include both the first kit offer and an offer with an existing signing key.

N-11 old “§6.2: Every mutating call carries `request_id`” becomes “§6.2: For calls subject to the request-binding rule, every mutating call carries `request_id`; W-11 also checks the listed owner controls.” The repeat outcomes in W-11 still need evidence.

## Limits

Static reading only. Null envelope: zero tests, measurements, mutants or delegates. The comparison used draft 1, review 1, the supplied F153 snapshot and the P65B files from F147. Earlier run reports supplied source and evidence anchors. This source comparison leaves the merged behavior and the exact repeat outcomes for all owner controls unverified.

The owner CLI's generated IDs are a separate issue. For example, repeating `upms add` makes a new ID (`code/src/upms/cli.py:960–973`, F-P65B-05). Point 7's same-request retry applies where the original identity can be reused. F-B52-05 concerns checkpoint names, outside point 4's schema table.

The supplied records were searched for D1 waiting spans, hidden coverage, markers and predecessor wording, and for D2 paired studies, §10.8 wording and repeated offers. They record D-209 and D-214 as dispositions of the first two D1 matters, with F-W26-01 and F-D122-01 open. They record D-208's disposition of SC-D205-R3-01 and leave F-D207-R3-01 and F-A20-23 open. No new D1 or D2 conflict was found in this scope.

## Quoted inputs (SHA-256)

| File | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_0_85_Amendment_28_Draft_1_2026-12-26.md` | `51ea65aa3f6cafd401ef23a176042c891882332a3da7baac62eb2a7d9b7c9f7a` | Starting text |
| `UPMS_D4_0_85_Amendment_28_Sol_Review_1_2026-12-26.md` | `d4d2794a541f0fe957cc8c4fe5e9c40adc337181e11c2e94b3854d5d8b707405` | F-A28-01 to -08 |
| `UPMS_D4_0_85_Amendment_22_Draft_14_2026-12-26.md` | `37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c` | §12.6, W-91 |
| `UPMS_Increment_16c_Boost_P70_Sol_Review_2026-12-26.md` | `bcb2a0d88cc78298cd699b3ebe5e50bed037d1efee60d47e887155c3c7c63691` | F-B66-07, D1 and D2 |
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

The F153 and P65B `daemon.py` hashes are respectively `45ced851eda2f1d446178f4ad45f0b2fad3d432fb73d3438dee7ad0581f752ea` and `8ac6ebb2c6dc6e6ae34ed9e4f44834ce14d1ffb68b8535851a2623598ff6f3f8`.

## For the owner

1. A refused reply can hide a saved change, and a late confirmation leaves the restriction in force while clearance and other checks finish.
2. Two tests asked for things that do not exist, and they now ask for what can be tested.
3. For diagnostics and closed restores, keep the listed reports available when ordinary writes stop.
4. For an early log conflict or a capture proved stopped before saving, keep the reason visible to you.
5. For a backup rescan, record the reply because the scan can change the findings on file.
6. For a recovery kit, require a reply record before sending the kit and keep the kit out of that record.
7. The upgrade table now lists the versions that the program already upgrades.
8. For the outside-copy question, use the same release checks as for deletion status.
9. When a required agent reply record fails, the agent gets only the failure code and the message number.
10. Decide the request identity exception separately and inspect state before repeating any listed maintenance command.

## Review 1 change map

| Finding of review 1 | What draft 2 does |
| --- | --- |
| Points 1, 2, 4 and 6 passed | Carries their text over verbatim. |
| F-A28-01 | Lists the content-free diagnostics, limits the closed-restore reply to durable facts, keeps protected views under release rules and presents three separate choices. |
| F-A28-02 | Defines the early owner conflict and proved precommit capture exceptions and checks exact replies, durable state and fault reach. |
| F-A28-03 | Uses current replacement evidence, names precedence and final proof, and expands W-39. |
| F-A28-04 | States that the restriction holds and that clearance still leaves applicable decision and delivery checks. |
| F-A28-05 | Separates precommit, committed and uncertain capture effects from whether a reply can be recorded. |
| F-A28-06 | Separates the D3 challenge, preserves internal bindings, names the additional write-capable forms and scopes result records and repeat evidence. |
| F-A28-07 | Gives the owner the effects and choices in ten sentences. |
| F-A28-08 | Records static scope, snapshot limits and the D1 and D2 search without claiming new realized results. |
