# D4 0.85 and evidence 1.89 · Amendment 28, draft 5

27 December 2026 · SSDP 7.2.1 · Codex, author; word changes of the Claude review 3 and of the Sol confirmation · Candidate for owner ratification.

Read D4 0.85 and evidence 1.89 with the accepted Amendments 1 to 23 and 25 to 27, and core 6.34 as amended. The owner votes on points 1 to 8 as one package on replies without an entry and on point 9 as a separate D3 decision. Points 5 and 8 use point 3. Bare source names refer to `f154/src/upms/`.

## 1. A deadline that a permission change does not have

**Place.** Evidence, the text that Amendment 26 E adds to W-66 and RETRY-1(e).

**Old:** "Separately withhold the decision after commit, exceed the fence deadline, change arguments, supersede the revision with `manage` still absent, change owner by fixture or retry under a restore hold."

**New:** Separately withhold the decision after commit, change arguments, supersede the revision with `manage` still absent, change owner by fixture or retry under a restore hold.

**Added at the end of the same text:** Hold an earlier send open while the change commits (`release.mid_send`): require the bare acknowledgment without a wait for that send, and no deadline code. A test that gives the change a fence by fixture checks a defence only and does not count for this row.

**Why.** Core §9.4: "Permission narrowing no longer uses it (§6.7)", where "it" is the release fence. So this change has no deadline to exceed. This is Codex's SERIOUS CHALLENGE F-B65-07. The core is right and the evidence row was wrong; D3 does not change.

**Code.** Nothing. W-66 and RETRY-1(e) need the open-send case. The supplied-fence fixture may stay.

## 2. No export exists

**Place.** Evidence, W-93 (c) (Amendment 18).

**Old:** "Every other read and an export: the state, no byte of the text."

**New:** Every other read: the state, no byte of the text.

**Why.** No command of D4 §§19 and 20 exports text. An archive is no reader's export: it holds the sealed text by design (§14.5).

**Code.** Nothing. **Evidence.** W-93 (c) itself.

## 3. Which replies need an entry

**D4 §13.1, old (A14, A16).** “Any other response without memory content (an envelope-only response, a write acknowledgement), other than a `search` answer that §10.5 gives a release record, commits instead a **size-only accounting entry** with its `E_ref`, carrying no content, before it is handed to the send owner, so that the release accounting of §10.10 covers every result.” “A retry follows §6.2 under current release rules.”

**New.** This section covers replies to owner operations, agent sessions and captured turns. Authentication, `begin_send`, `end_send`, the index worker's protocol and refusals before an agent session exists or before a captured turn is tied to a session of its owner are outside this accounting rule. The codes `release_unavailable`, `release_revoked` and `fenced` need no entry.

Keep the release-record rules. Every other reply needs a size-only entry with its `E_ref` before send, except as listed below. The entry carries no content. A same-request retry follows the original binding under §6.2 and current release rules. If required accounting fails, send only `release_unavailable` and the protocol reply identifier.

These replies need no entry. Each gives only what its caller may know; a refusal for missing authorization names nothing else:

- Content-free diagnostics from `ping`, `status`, `hostcheck`, `explain-capture`, backup status, backup inventory without a rescan and rebuild status. Each follows its own admission rules.
- The reauthenticated replies to `restore acknowledge` and `restore attest-continuity` while the restore stays closed or while the instance is open and the §18 gate is still closed for the new secondary. Report the restore identity, state and facts established by the durable restore record. Once open and past the gate, the reply needs an entry.
- A direct owner's refusal that is not itself a stored result, unless §14.2 governs it or an admitted operation replies with an envelope. Give its code and the applicable §18 fields, including for a backup refusal such as `archive_failed`. Give no saved acknowledgment and make no claim that nothing was saved. At the early log-conflict gate send only `recovery_log_unavailable{reason: log_conflict}` and the protocol reply identifier.

A backup rescan, a recovery-kit offer, the outside-copy question and the views shown by `restore resolve` and `restore review` before a choice each need a size-only entry. Deletion status retains its ordinary release rules. The entry holds no kit, code or secret. If the entry cannot commit, withhold the report, offer, question or view. Any durable effect stands.

When the pinned encoding file is missing, refuse every operation that needs a reply entry at admission with `release_unavailable` before it writes, and keep the listed diagnostics available (I-74).

**D4 §14.4 step 2, add after** “Step 3 then runs with the latest available log, and the instance opens under containment (§14.6).”

> The owner's restore acknowledgment and continuity attestation replies follow §13.1 while the restore stays closed or has opened and is waiting at the §18 gate.

**D4 §18, `recovery_log_unavailable`, old (A13 as amended by A14).** “§14.2. This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2. `pending` is a provisional status (§14.2). §14.2 governs the optional fields and deadline precedence.”

**Add.** At the early log-conflict gate the direct owner's refusal follows §13.1. Admitted backup configuration follows its ordinary delivery rules.

**D4 §18, A9 diagnostic sentence.** Replace “`status`, `hostcheck` and the backup's status, inventory and configuration still answer.”

> `status`, `hostcheck`, backup status and backup inventory without a rescan still answer. Refuse a rescan until the gate opens. Backup configuration keeps its own admission and delivery rules, including an authorized disable under §14.5. While the gate is closed, a reply entry can commit only if the standby and the keys are ready.

**D4 §18, `restore_incomplete` (A17).** Replace “Apply §13.1 size-only accounting to the daemon’s envelope. If it cannot commit, return `release_unavailable` alone.”

> The direct owner's early refusal follows §13.1. Apply §13.1 size-only accounting to the daemon's envelope and to a captured turn's refusal. If the required entry cannot commit, return only `release_unavailable` and the protocol reply identifier.

**Why.** The owner needs status and authorized refusal reasons when reply accounting is blocked. A durable restore decision can open the instance before the new secondary is proved.

**Code.**

- Give the direct owner the early refusal after checking the right to receive its fields. Omit the `copy` field that `restore_resolve` can get through the generic log-error handler. Account for attributable captured-turn refusals, including the closed-restore and input-refusal paths. Keep the failure reply alone if accounting is blocked (`daemon.py:813–869, 901–908, 1378–1407, 1528–1575`).
- Account for the rescan, kit, question and both pre-choice views before send. Keep the reissue page on its release-record path. Extend the missing-file check to the newly accounted forms and to `set_session_grant`, `set_permissions`, `set_scope_config` and `add_restriction_tag`. `restore_review` and `backup_config_set` stop accounting for the refusals that are now exempt. A restore decision admitted while closed can write and open directly to service. If its reply then needs an entry and accounting is unavailable, preserve the decision and give the accounting failure (`daemon.py:932–953, 1055–1140, 1194–1198, 1256–1263, 1796–1808, 2425–2434`).
- At the gate, diagnostics still pass where admitted and rescans currently pass too. Block the rescan before it starts. Backup configuration can refuse under §14.2 or disable the replica and clear the gate before accounting. The general bypass would also send a returned configuration result while the gate stays closed. Keep the bypass limited to `restore_acknowledge` and `restore_attest_continuity`. While the gate stays closed, attempt a required reply entry, including for backup configuration, only if a current observation proves both the standby and the keys ready. If that proof is missing, send only `release_unavailable` and the protocol reply identifier. Among the other admitted operations, only backup configuration can reach this bypass with a result. The gate still blocks `explain-capture` and rebuild status (`daemon.py:837–869, 941–947, 1265–1308, 1540–1553`, `logged.py:281–296, 695–726`, `replica.py:147–156, 213–249`).

**Evidence.** In A16's C-13.1-7, replace “A response without memory content, other than a page carrying the notice (W-77, awaited) or a `search` answer under §10.5,” with “A response without memory content, other than a page carrying the notice (W-77, awaited), a `search` answer under §10.5, or a reply excepted by §13.1,”. In CM-8 ORDER-1 add after “and the retry returns the acknowledgement with its entry committed before send”:

> Prove each fault was reached. Block accounting and check each diagnostic allowed in that state. For each restore control check the reply and durable facts while closed, after opening with the gate closed, and after the gate opens. At the early conflict check exact fields and entries for an authorized direct owner, an agent and a captured turn. Test admitted backup configuration separately, including a refused change, replay of a known result at the gate and an authorized disable. Check what stands and require an entry for any configuration acknowledgment. With the pinned encoding file absent, check diagnostics and pre-write refusal. Also check that a restore decision admitted while closed stands if it opens directly to service and its reply cannot be recorded. For each newly accounted form prove its entry precedes send. Fail its entry and require no report, kit, question, token or pre-choice view. Check durable effects separately, including rescanned findings and first kit creation. Verify that the entry holds no kit material.

In W-68 check the direct owner's early refusal separately, and use a captured turn to check required accounting. Require an agent's `session_open` to give `restore_incomplete` without an entry. In W-91 check the question's entry and keep the answer's §14.2 checks. For F-B66-07 use `bare` at both accounting fixture boundaries and prove both controls reach the fault. BK-6 expects bare `release_unavailable` for an admitted configuration whose entry cannot commit.

## 4. The table of schema steps

**Place.** D4 §5.4, the table of Amendment 8, a new row before "The steps of this code up to some step below 40, none left out".

**Old:** no row. A registry with every step up to 45, 46, 47 or 48 falls to "Any other set", which is `REJECT` three times.

**New:**

> | Every step of this code up to 45 or a later one, none left out, with a later step still missing | `REJECT` | `MIGRATE` | `MIGRATE` |

**Why.** §5.4 says "A later step extends this table when it is added." Steps 45 to 49 were added and the table was not extended. Read literally, an instance at one of those steps could not be upgraded.

**Code.** Nothing: `f154/src/upms/db/migrate.py:165–168` already admits exactly these. **Evidence.** T16(a) U3 covers "every registry that the table admits".

## 5. Which part of the new secondary is named

**Place.** D4 §18, `replica_unavailable` row (A9).

**Old.** “Also, after a restore with the online replica enabled, every read, capture and change of the memory until the new secondary is ready, with the first `reason` that applies: `log_copy_unavailable` (the off-site log copy is missing, unreachable or not yet level), `replacement_standby_required` (no new standby), `secondary_kms_unavailable` (its key service is not ready).”

**New.** After a restore with the online replica enabled, refuse memory reads, captures and changes until the new secondary is proved. If the log copy is unproved, give `log_copy_unavailable`. Otherwise, if the standby is unproved, give `replacement_standby_required`. Otherwise, if the keys are unproved, give `secondary_kms_unavailable`. With all three proved, give `replacement_standby_required` while final secondary proof is still required. Omit the reason if the observation is stale, absent or for a different replacement.

**Why and code.** A silent or behind standby is unproved. The mirror or final check can keep the gate closed after the three parts answer. The reason selection already works this way (`replica.py:166–199`, `daemon.py:553–581, 857–869`).

**Evidence.** W-39 (A9), old “No new standby; a standby without its key service; both missing; the log copy unreachable besides → `replacement_standby_required`, `secondary_kms_unavailable`, `replacement_standby_required`, `log_copy_unavailable`, each for a read, a capture and a change, none with a pending request; each of the five operations that A9 excepts answers.”

**New.** For owner reads, captures and changes, check exact reasons and precedence with a missing, silent or behind standby, missing keys with a proved standby, and a missing log copy together with either fault. With all three parts proved, withhold final proof with an incomplete mirror and separately at the final check. Require the standby reason in both cases. With stale, absent or different-replacement evidence omit the reason. Require no pending pair. Check that the replies that §18 excepts still answer. An agent whose entry cannot commit gets only `release_unavailable` and the protocol identifier.

## 6. "Require no acknowledgement"

**Place.** Evidence, W-67 (Amendment 14).

**Old:** "For the replica-confirmed cut independently prove the log decision can complete while the result still cannot be released. Require no acknowledgement."

**New:** For the replica-confirmed cut independently prove the log decision can complete while the result still cannot be released. While the reply's entry cannot commit, require `release_unavailable` alone and no acknowledgement.

**Why.** Without a condition, the last sentence also forbids the acknowledgement once the entry can commit again. §13.1 allows it then.

**Code.** Nothing. **Evidence.** The row itself.

## 7. What a missed deadline means

**Place.** D4 §18, `barrier_deadline_failed` row (A14).

**Old.** “§13.2. §14.2 gives the fields and precedence”

**New.** The restriction is in force. Confirmation awaits proof that the affected earlier sends and index workers holding old keys have cleared (§13.2). An authorized retry of the same request still has to pass the remaining decision and delivery checks in §14.2. That section gives the fields and precedence.

**Why and code.** A14 and A21 already make the restriction take effect before the wait. Clearance can still leave the decision or delivery blocked. The code and fields stay as they are (`f154/src/upms/release.py:702–745`). **Evidence.** T02(b) checks the restriction and original binding. W-66 holds the fence and then checks the remaining dependency or failed accounting.

## 8. A refused direct capture in W-67

**W-67, old (A14).** “Isolate a capture's mirror failure with accounting usable. Repeat with the standby cut that prevents accounting. Test the capture rule in both cases, independently of the log-writing request and post-restore admission checks.”

**New.** Run the mirror cut with accounting usable and the standby cut with accounting blocked, on owner direct captures and captured turns. Keep those cuts separate from the log-writing request and the post-restore gate. Make each cut before canonical commit and separately after local commit but before publication. Prove the required replica step was blocked at each cut. A blocked direct capture gives `replica_unavailable` without an entry. A captured turn gives a recorded `replica_unavailable` in the mirror cut and `release_unavailable` alone with the protocol reply identifier in the standby cut. Read what was saved from durable state. Require no saved acknowledgment and neither pending field in these replies.

**Why and code.** The same replica error can follow either cut. Use point 3's refusal rule at the existing boundaries (`replica.py:213–249`, `mirror.py:65–90`, `capture.py:640–652`, `daemon.py:1334–1407`). W-67 checks the reply and durable effect separately.

## 9. Separate D3 decision on client request identity

**SERIOUS CHALLENGE · Core §4.3.** The core promises request identity and same-request idempotency for every mutation. Several owner controls can change durable state without taking a caller's request identity. The owner must decide this exception at D3 before D4 can use it.

**Core §4.3, old.** “Every mutation has a principal- and tenant-scoped request identity, an expected revision where applicable, and same-request, same-payload idempotency; reusing an identity with different arguments is an explicit conflict.”

**New.** Every mutation through the service has a principal- and tenant-scoped request identity and same-request, same-payload idempotency, except the direct owner controls that D4 §6.2 exempts. Require an expected revision where applicable. For a bound request, reusing its identity with different arguments is an explicit conflict. Mutations outside the service follow their own sections.

**D4 §6.2, old.** “Every mutating call carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`.”

**New.** Every mutating call subject to the request-binding rule carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`. These direct owner controls are exempt from the client request-ID requirement: `approve`, `scope_key_rotate`, `backup_run`, `backup_reconcile`, `restore_acknowledge`, `restore_attest_continuity`, `restore_repair_payloads`, `restore_prepare_live`, `backup_inventory` with a rescan and `backup_kit`. Preserve each command's internal bindings and recovery rules. A lost or refused reply can leave the outcome unknown. Inspect state before repeating an unbound call, since it can have another effect.

`deletion_outside_answer` takes no client-chosen request ID. It uses the identity for each deletion carried in its confirmation token and reuses it on retry under §12.6. The work of `init`, `upgrade`, `restore --archive` and `restore test` outside the serving service follows its own sections. When an archive restore prepares a live instance through the service, that call uses the `restore_prepare_live` exception above.

**D4 §6.2, Result records, old (A13).** “Store the first terminal operation result, including a terminal error, under its original binding.”

**New.** For a call subject to the request-binding rule, store the first terminal operation result, including a terminal error, under its original binding. Keep §12.6's binding and result rules for each accepted outside-copy answer.

**Why and code.** The exception keeps the current request interfaces (`daemon.py:1055–1078, 1142–1168, 1194–1263, 1803–1808, 1932–1938`). Continuity has an internal binding (`restore.py:730–769, 839–848`). The outside-copy token binds each deletion (`deletion.py:1224–1285`). Archive restore can call the service before replacement (`cli.py:496–518, 730–795`, `restore_command.py:736–741, 865`).

**W-11, old.** “Every mutating call carries `request_id`” and “Call without one → refused, nothing committed (D4 names no code: route the gap to D4)”.

**New.** For calls that require a client-chosen ID, omit it and require refusal without commit (D4 names no code). For each listed owner control, cut before the effect and separately after the effect but before delivery. Verify durable state and the specified repeat outcome. Include first and later kit offers and continuity's internal binding. Repeat an outside-copy answer with the same token and check each deletion's original binding and result.

**N-11, old.** “§6.2: Every mutating call carries `request_id`”.

**New.** “§6.2: Every mutating call subject to client request binding carries `request_id`. W-11 also checks the listed owner controls and the outside-copy token.”

## For the owner

1. Vote once on points one to eight and separately on point nine.
2. The first vote keeps listed diagnostics and authorized refusal reasons visible when replies cannot be recorded.
3. Your restore decision can be reported while the memory is closed or while it waits for its new secondary.
4. A refusal can follow a saved change, so check what stands before repeating it.
5. Replies to agents and captured turns need a record, and if it fails they get only the accounting failure and the reply number.
6. Rescans, recovery kits, outside-copy questions and restore views before a choice need a record before they can be shown.
7. The checks cover failures before and after a capture is saved, and the upgrade table covers the added versions.
8. A restriction is already in force when its confirmation is late.
9. The second vote keeps ten controls without a caller's request number, so a repeat after a lost reply can act again. A yes also changes the architecture text.
10. Replies sent without an entry leave no reply record.

## Change map

| Review 2 | Disposition |
| --- | --- |
| F-RA28-01 | Changed the old quote to include A14's later text, “`pending` is a provisional status (§14.2). §14.2 governs the optional fields and deadline precedence.” |
| F-RA28-02 | Took the direct refusal and envelope distinction. Clarified that the refusal itself is not a stored result, since a failed reply can follow durable work. Aligned §18 and kept authorization, §14.2 and captured-turn accounting. |
| F-RA28-03 | Took the size-only rule and the CM-8 changes. The five forms carry no memory text. D4 §13.1 calls for release records “For every response that carries memory content”. The CLI prints these views directly. The reissue page keeps its release record. |
| F-RA28-04 | Took the scope. Specified that the pre-session exception concerns agent refusals and kept A14's failure rule, “send only `release_unavailable` and the protocol reply identifier, with no further accounting entry”. |
| F-RA28-05 | Took the gate, entry and routing changes. Added both pre-choice views and the two restore reply states. Backup configuration can clear the gate by disabling the replica, and a returned result while gated still needs ordinary accounting. Captured-turn accounting requires an attributable authorized session. |
| F-RA28-06 | Took both replacements. W-39 now points to §18 and the introduction names the dependency on point 3. |
| F-RA28-07 | Took the common refusal rule across commit. Added fault-reach checks and the protocol reply identifier. Core §13 says “No saved acknowledgement; retry with the same identity; clean owned staging”. |
| F-RA28-08 | Took the ten controls and separate token binding. Rejected the blanket claim that archive restore never uses the service: “return client.call("restore_prepare_live", credential=proof, reason=args.reason, confirmed=True,” (`restore_command.py:739`). A22 says “Retry an admitted item under its original request identity.” |
| F-RA28-09 | Recorded the limit. An admitted human can see tenant scope and scheduled deletion identifiers in `status` (`daemon.py:985–1043`, `restore.py:1932–1944`). Bootstrap creates one human (`bootstrap.py:54`). This leaves multi-human status unverified. |
| F-RA28-10 | Took the point 7 wording and removed both choice tables. Points 1, 2, 4 and 6 retain their passed changes. |
| New brief | Added the gated restore reply and missing-encoding rule. D4 §22 pins the file. I-74 and the dispatcher give the refusal behavior. The accepted reply text does not state that pre-write rule and the diagnostic exception together. |

| Review 3 | Disposition |
| --- | --- |
| F-RA28-11 to -14 | Took the reviewer's words in §18, §13.1 and W-68, and removed the matching half sentence of the code list. |
| F-RA28-15 | Added both gaps to the code list. The two restore replies behind the gate are already limited in the merged code. |
| Owner sentence 9 | Added the sentence on the architecture text. |
| Sol confirmation of draft 4 | Took its words on the bypass and the current observation into the code list of point 3. |

Static reading only. The evidence above is proposed. No tests, measurements, mutants or delegates ran. No realized results were produced or reassessed. No source or analysis variants were compared. Exact repeat outcomes and all nested status fields remain unverified. The supplied D1/D2 review records cover waiting spans, hidden coverage, marker and predecessor wording, paired studies, repeated offers and D2 §10.8 wording. They record D-209, D-214 and D-208 dispositions, and open F-W26-01, F-D122-01, F-D207-R3-01 and F-A20-23. No new D1 or D2 tension was found in this scope.

## Inputs with SHA-256

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_28_Draft_1_2026-12-26.md` | `51ea65aa3f6cafd401ef23a176042c891882332a3da7baac62eb2a7d9b7c9f7a` |
| `UPMS_D4_0_85_Amendment_28_Sol_Review_1_2026-12-26.md` | `d4d2794a541f0fe957cc8c4fe5e9c40adc337181e11c2e94b3854d5d8b707405` |
| `UPMS_D4_0_85_Amendment_28_Draft_2_2026-12-26.md` | `c30440fa39ba8741a3ac395f0b0369b2f3d2ccd5afe2cb0be73a351b7d6050e6` |
| `UPMS_D4_0_85_Amendment_28_Claude_Review_2_2026-12-27.md` | `50abcb21d50d088e2363c0586ef5de60b32043aff48eee40cac6f710cde4962d` |
| `papers/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `papers/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `papers/UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `papers/UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `papers/UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` |
| `papers/UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `papers/UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `papers/UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `papers/UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |
| `papers/UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` | `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71` |
| `papers/UPMS_D4_0_85_Amendment_18_Draft_4_2026-12-26.md` | `dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519` |
| `papers/UPMS_D4_0_85_Amendment_20_Draft_5_2026-12-25.md` | `0d460470827c7811c0cd9139deeee676985032ac8c8737f6da01a0f039832344` |
| `papers/UPMS_D4_0_85_Amendment_21_Draft_5_2026-12-25.md` | `a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12` |
| `papers/UPMS_D4_0_85_Amendment_22_Draft_14_2026-12-26.md` | `37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c` |
| `papers/UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md` | `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763` |
| `papers/UPMS_D4_0_85_Amendment_25_Draft_4_2026-12-26.md` | `8d11e529b7944ab7793083c206ce1d019172bbe2c379ffb2be060c07f85dcef6` |
| `papers/UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md` | `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311` |
| `papers/UPMS_D4_0_85_Amendment_27_Draft_3_2026-12-26.md` | `4d56d6c604060623c0eefdad0095c2a6925a570a8bf21d870a7ee25b037422f4` |
| `papers/UPMS_Owner_Ratification_D4_0_85_Amendment_9_2026-12-25.md` | `f7e1fc5af55fe79b8b022a214aef3213f6d039a0f4d9ee1f6f269c048bdbdce0` |
| `papers/UPMS_Owner_Ratification_D4_0_85_Amendment_11_2026-12-26.md` | `f5bf5f3ba9a9fa8ef7f47e5b2c8a69be22318060e526935858a8b8fb465c48bf` |
| `papers/UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md` | `7727928c6a890931cb8b13a1dfa5d6361ae5593c8eaa7ad2aa69e2bb22016ef5` |
| `papers/UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md` | `81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d` |
| `papers/UPMS_Owner_Ratification_D4_0_85_Amendment_18_2026-12-26.md` | `22ae1f01cd8c807343f83a50f43f7cb9c57bd4f70a8056ee20f60c32b548ffe6` |
| `papers/UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `papers/UPMS_Owner_Ratification_D4_0_85_Amendments_21_22_23_25_2026-12-26.md` | `69ca872bb93b65488c452f2c60a753e581e7eb9e163a389ea253fc020791b215` |
| `papers/UPMS_Owner_Ratification_D4_0_85_Amendment_26_2026-12-26.md` | `fa1ab75b5b43758120566ca069ae88d946568a1f86e44972dd4bd881c4863ac2` |
| `papers/UPMS_Owner_Ratification_D4_0_85_Amendment_27_2026-12-26.md` | `19cfbfee3efe888abed2850771205b4ee3119f01685c1a7b94fa0896d8b46561` |
| `papers/UPMS_Increment_16c_Boost_P65B_Report_2026-12-26.md` | `9db9809fb48ddcfb939fa65bd80f73863caa41739a3fe283c4bfcc7cc29015a2` |
| `papers/UPMS_Increment_16c_Boost_P65_P66_Sol_Review_2026-12-26.md` | `7e36bd73b079602868017f7be308ef651edb131710a48507727b52a4b954755b` |
| `papers/UPMS_Increment_16c_Boost_P70_Sol_Review_2026-12-26.md` | `bcb2a0d88cc78298cd699b3ebe5e50bed037d1efee60d47e887155c3c7c63691` |
| `f154/src/upms/README.md` | `0e6f417f7c1881b9476f0243de652b2da46e1080ccf03730381455f18eecd0c2` |
| `f154/src/upms/archive_ops.py` | `0144f942d183879cf071e3074b4c880649564417f87a2668234bd16abc3aafe2` |
| `f154/src/upms/bootstrap.py` | `8d07ad41b81782c4290fda43c55fd904ff25eeced6db1146974bac78964f8ee3` |
| `f154/src/upms/capture.py` | `8a054e3085991394a9029474acce15a00282ff26dfbbd4b3f205150458a0d59a` |
| `f154/src/upms/cli.py` | `9a47502a9b66b467c205f2332581518b317dacd517e67fb5f63ef70357f7fdef` |
| `f154/src/upms/committer.py` | `78fe4f5b392e3aa5a2b4db834761aa1ff17fd7515f103e32a93781ac49f5b1e1` |
| `f154/src/upms/daemon.py` | `c16dc63d61837bb29e2e9574e5536df2409a4b6d8eb99c2bc778eb726bc8697e` |
| `f154/src/upms/db/migrate.py` | `5222e6b883599f331ef9ca60cb812f52f3e0e68830dca87b2479fb420fed8db1` |
| `f154/src/upms/deletion.py` | `96c10cc1bfd06b7e95a7f4b9aaa90ea6621cae913c2111e42aff4f4da8e1d147` |
| `f154/src/upms/delivery.py` | `60d6bc2a9bbb5699ad4ca6b913fc22a86419188c7230d67f1253ac3bcfe35934` |
| `f154/src/upms/logged.py` | `7d165b8e4e8d6408c0b34587b98264dc107c088ee80a774bbb0e8dc0da994c5e` |
| `f154/src/upms/mirror.py` | `3895313d1d5fb286511e2b2762da954b5ce2052efb9a5999552e02616d5cc90b` |
| `f154/src/upms/recovery_log.py` | `deca9597961a81e013194ddecf7597ccc284aea574e4c3f987dacfb6d9bf3e39` |
| `f154/src/upms/release.py` | `aeb82480a6aaf9b10f545362e33624a5a5202dcfd9e91fe1086a0fa0c8854749` |
| `f154/src/upms/replica.py` | `d3e602ff030ebb093a79b82e8791155e121e7162dfd78e40c00b38b7bd66af28` |
| `f154/src/upms/restore.py` | `1fc9147a7db25b9dce4d174cec2e06e2e69115e20df97a481bef94533ff7441b` |
| `f154/src/upms/restore_command.py` | `ac20b52043266451bbcf575b19ffc9bfe16afd22a84f0820e0d010e308fb8b4f` |
| `UPMS_D4_0_85_Amendment_28_Draft_3_2026-12-27.md` | `4e7023a086c642b510086c150969b0f0d4039d7cf07b85b4d3daa95a454ba336` | Predecessor |
| `UPMS_D4_0_85_Amendment_28_Claude_Review_3_2026-12-27.md` | `10b43c204ca252d274c116788c05be15d14094db4b6fe407f7d57222ec7ac4b9` | F-RA28-11 to -15 |
| `UPMS_D4_0_85_Amendment_28_Draft_4_2026-12-27.md` | `25029c3dedfc1e5ceba502862d27c4dfdb3695ca220bb519aa289bd764ba3d34` | Predecessor |
| `UPMS_D4_0_85_Amendment_28_Sol_Confirmation_2026-12-27.md` | `39e04a0b93514ced7b49543e8e7f934f9ad815ae0527576fa4147d5ba8e83079` | Bypass at the gate |
