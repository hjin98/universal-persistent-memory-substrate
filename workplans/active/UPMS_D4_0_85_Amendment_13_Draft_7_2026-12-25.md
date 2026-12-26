# D4 0.85 · Amendment 13, draft 7: a note corrected to Chinese, and what is stored as an answer

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text. Codex's fifth review found no price missing on this page. The contradictions that its fifth and sixth reviews found in the texts below are corrected in its words.

# For you

One vote, two subjects. Tick the recommendation to adopt it. No or blank keeps the current rules. Yes accepts the text, not code.

"Script": simplified, traditional or shared characters. "Span": part of a stored note or message in one language. "Reindex": rebuild its search entries.

**1. The correction to Chinese.** When you correct a stored span to Chinese, should the program use its characters to choose a search rule if it has no saved simplified or traditional script?

*Recommended.* Yes lets a search find 部署 in evaluated shared or simplified spans after reindexing. An existing simplified or traditional script stays even if the characters suggest the other one. A traditional span still needs a three-character fragment. Use `zh-Hans` to fix a wrong traditional label. The correction applies to stored event spans, including notes and messages.

*The price.* The correction can read saved text, records the chosen script for recovery, and reindexes the span. Mixed and short Chinese fragments can lose exact hits. The answer can leave the total incomplete even beside exact hits, and an unsettled fragment gives neither a definite no nor a hit when you search for its absence. If a temporary read fault stops classification before the correction is entered, the tag stays as it was. Retry the same request after repair. If the text is established missing, the saved script and coverage warning stay. The code recognizes clearly simplified and traditional text in some cases. The shared-script correction, the handling of failed reads and the full check still need work. How often this correction loses an exact hit has not been measured.

*No or blank.* For the short hit on a note whose script is still unknown, use `zh-Hans` explicitly.

**2. What is kept as the answer to any change.**

*Recommended.* For every change, the first final answer stays recorded, including final errors such as a quota refusal on saving a note. Temporary refusals and failures to deliver an answer do not become that answer. Repeat the same request number and arguments.

*The price.* If the program cannot tell whether the change started, your retry can stay blocked until it settles that question. The change may already have taken effect while the reply is blocked. Getting the answer again uses today's permissions and page limits and may spend the current allowance again. Deleting content also removes it from saved answers that showed it. The answer's identity, outcome and any error code survive. After restore you may receive only a receipt. If the restore lost an unlogged change and its request record, the repeat can run anew.

*No or blank.* The present general rule says to keep the first result, including errors. Existing exceptions already let you retry certain failed capture attempts and try delivery again.

**Still open either way:** a surviving replacement text can be listed as lost; rules disagree on what the safety start before a restore may decide; a key-store outage can close an area or make a text look lost.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10 and 12 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 6.2, 9.1, 10.4, 12.3, 13.1, 14.1, 14.2, 18 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-6.2-1, -6, -7, -8, V-20, C-14.2-12, RETRY-1, RL-1, T02, T10, X22; the new row W-58 in §4.10 |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its A2, the row `payload_unavailable` of §18 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its part V4 of X10 |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md`, `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`, its point 5 for RETRY-1 (e); `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md`, `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6`.

**Scientific record: none material,** because these are rules for a label, for coverage and for retries; no meaning of D1 or method of D2 changes.

Texts S and 4 are one vote.

## Text S: what is stored

It settles D4 §6.2, which stores the first result of a change, an error too, against "send the same request again". Amendment 4's paragraph on the coordination cut follows "Result records" unchanged.

Old (D4 §6.2, "Result records"):
> The first result of every mutating call, success or error, is stored as

New:
> Store the first terminal operation result, including a terminal error, under its original binding. A reply reporting an attempt refusal, uncertain admission, pending decision, unfinished fence or failed delivery never serves as the terminal result. Record an established operation result at the point its operation requires. Preserve any existing entry, outcome, result identity and receipt identity. Complete or deliver a known request under its own rules. After a proved pre-entry refusal that kept no binding, a same-request retry starts under current authority and preconditions. When admission is uncertain, neither store a terminal answer nor start new work until serialized reconciliation establishes the binding or proves absence and rollback. Until then, use the applicable dependency refusal, without claiming that the request had no effect or acknowledging success. Unlogged work lost at the cut follows Amendment 4. The result is kept as

Old (D4 §6.2, "Result records"):
> A retry returns that record.

New:
> A retry follows the same binding and delivers the recorded result if available and authorized, subject to current release rules. If only the restore receipt survives, apply §14.4. Apply the dependency and fence rules in force when the result cannot be delivered. A retry uses the same tenant, authorized principal, request ID and logical arguments. Recheck authority before any new effect or disclosure. Staging and content-free attempt accounting may remain under their own rules.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §6.2 | Same `request_id` and same argument digest returns the first result; same | For an existing binding, the same `request_id` and argument digest follow ‘Result records’ below; the same |
| D4 §6.2 | is the same request: it returns the first result, delivered under | is the same request; when available for release, its result is delivered under |
| D4 §5.2, `idempotency` | Same identity and digest returns the stored result; a different | Retry of the same identity and digest follows §6.2 under current limits and authority; a different |
| D4 §13.1 | so a retry returns the result (§6.2) | and a retry follows §6.2 under current release rules |
| D4 §14.2 step 4 | append; **then** acknowledge the caller. | append. Acknowledge the caller only after the decision is durable, all applicable barrier fences have cleared and the release checks pass (§§6.2, 13.1, 13.2). |
| D4 §14.2, outage of the log copy | A retry with the same `request_id` returns `pending` until the operation is resolved, and the stored result after. | A retry with the same `request_id` follows §6.2. While a known entry is unresolved, return `pending` under current authority. After log resolution, apply §§6.2, 13.1 and 13.2. |
| D4 §18, `recovery_log_unavailable{pending, request_id}` | §14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable | §14.2. This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2. |
| Amendment 9, A2, §18 | The refusal is not stored as the request's result (§6.2), so the same request may be sent again | The refusal is not stored as the request's result (§6.2), so the same request may be sent again. Apply §6.2 and the applicable operation, dependency and release rules. For a bare-zh correction, §12.3 gives the retryable classification refusals and their reasons. |
| Evidence, C-6.2-1 | Same `request_id` and digest returns the first result | Same-identity retry follows §6.2; verify the original result identity and one effect for a completed request |
| Evidence, C-6.2-6 | Retry returns first result under the current bounds of §10.10, current eligibility, paginated | Retry follows §6.2 with current authorization, eligibility, §10.10 bounds, allowance and pagination |
| Evidence, C-6.2-7 | later retry receives the result | later delivery follows §6.2 under current release rules |
| Evidence, C-6.2-8 | First result (success or error) of every mutating call stored as a result record | Keep the first terminal result and identity. Provisional and delivery failures do not replace it. RETRY-1(c) checks both the receipt and the unlogged cut-gap case |
| Evidence, C-6.2-8, note | V-20 (1.3) exercises: Error results of non-logged mutating calls are never retried; | V-20 checks a stored quota error. W-37 and W-58 check attempts that store no result. RL-1 and T02 check a pending decision and fence, and RETRY-1(c) and (e) check restore and delivery; |
| Evidence, V-20 | \| V-20 \| C-6.2-8 \| Error results of non-logged mutating calls are never retried \| | \| V-20 \| C-6.2-8 \| Terminal quota refusal survives a quota increase on same-ID retry \| |
| Evidence, T10 (a) | (a) one event; (b) `idempotency_conflict`; | (a) one event, one result record, and the same outcome and result identity on both replies; (b) `idempotency_conflict`; |
| Evidence, RETRY-1 (e), read with Amendment 4, point 5 (D-214) | the final normal retry returns that original result under current eligibility, charged to the task allowance, with no duplicate effect | Keep D-214's separate accounting-only coordination and content-bearing confirmation branches. In the delivery-failure sequence, the final ordinary coordination retry returns the original acknowledgement and identities with one durable write and no content charge. The final ordinary confirmation retry returns the original void result and recorded preview under current eligibility and pagination, charges the content delivered to the current task allowance, and makes no deletion or new preview. On separate copies use a session allowed to perform each operation, keep its read access, and withdraw its operation right before the same-request retry. Require refusal without disclosure and no replacement result. Restore that right. Require the original result and one coordination write in its branch, and the original void result, with no deletion or new preview, in the confirmation branch. Keep V-5's eligibility and pagination control |
| Evidence, RL-1 | and nothing is acknowledged before its `commit` decision; (k) both end | and nothing is acknowledged before its `commit` decision. In (d), (i) and both copies of (j), hold reconciliation and retry with the same ID. Require the applicable dependency refusal and no success reply. Verify that this refusal creates no terminal result or binding, and that no new entry or effect occurs. On the authenticated-present branch reconcile and complete the original entry. Retry and require its original result and one total effect. On the absent branch establish absence and rollback, verify zero effects and no binding, then retry. Require one new entry, one effect and one terminal result. Show which log copies held an authenticated entry in each case. (k) both end |
| Evidence, T02 (b) | if the stall outlasts the deadline it fails `barrier_deadline_failed` and stays pending, never acknowledged. | if the stall outlasts the deadline it fails `barrier_deadline_failed` and stays pending, never acknowledged. After the deadline and before clearing the held right, verify that the barrier committed, the restriction is in force, and the canonical outcome and original result identity are durable. The deadline reply is absent from the result record. Clear the held right and retry the same request. Require the original binding, outcome and result identity, exactly one barrier, and no earlier success. |
| Evidence, C-14.2-12, clause | Resolver completes pending step when copy returns; retry then returns stored result | The resolver completes the pending step for a known entry when the log copy returns. Retry follows §§6.2, 13.1 and 13.2. |
| Evidence, X22, oracle | They resolve in position order; retries return their stored results | Operations resolve in position order. After resolution, retries deliver their stored results once applicable fences clear and current release checks pass (§§6.2, 13.1, 13.2). |
| Amendment 8, X10, V4 | For every decided case of V1 to V3, retry with the same identity on the live instance; then restore, once from an archive that holds the stored result and once from one that does not, and retry again. | In cases that withdrew the operation right, restore that right before the ordinary delivery checks. For every decided case of V1 to V3, retry with the same identity on the live instance. Then restore, once from an archive that holds the stored result and once from one that does not. After each restore, restore the operation right if the restored grant lacks it, then retry with the same identity. |

## Text 4: the correction

Old (D4 §12.3):
> in place of a detection confidence, and history shows both.

New:
> in place of a detection confidence, and history shows both. On correction to bare `zh`, retain a recorded `Hans` or `Hant`. Otherwise, for available text with Han, use `Hans` or `Hant` when the versioned classifier distinguishes the form, and `Hani` when it does not. For text with no Han, or a payload established to be unavailable, retain the recorded script and report any applicable coverage limit. If a retryable read failure prevents classification for a new correction that has passed authorization and scope admission but has no operation entry, return `payload_unavailable{reason:kms}` for a key-store outage or `payload_unavailable{reason:payload_io}` for other retryable payload I/O. Return this §6.2 attempt refusal before logging, with no terminal result. Allow a retry of the same request. A later successful retry starts one generation. Pin the character tables and classifier version before use. Use the same script classifier as capture, check for Han separately, and use `Hani` when the Han gives both kinds of evidence or neither. The classifier is not a processor. It may run for an otherwise admitted owner correction in §14.6 containment. An ordinary correction to a scope closed as `restore_unresolved` is refused under §14.4 and Amendment 9 A8. Apply §9.1's Parts of Chinese words rule unchanged to corrected spans using the Chinese analyzer. On a corrected span using the fallback with a retained or newly assigned `Hant` script, ignore outer punctuation and spaces. If a Han atom is too short for that fallback, has no confirmed match and can still affect the answer, apply the same per-atom unknown rule, including under negation, after pruning and beside confirmed hits. Report what was not evaluated and any incomplete total. Count only spans the reader is entitled to read. Report byte availability separately.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.1, `correction` | the span's number, the new tag and the analysis generation it starts | the span's number, the new tag and the analysis generation it starts. For a bare-`zh` correction also record the chosen script, including a retained script. Apply that script on replay without reading the payload to classify it. Read older entries without that field under their original rules |
| D4 §9.1 | the share of spans tagged `und` and the spread of detection confidence. | the share of spans tagged `und` and the spread of detection confidence. Apply §12.3's corrected-span rule to atom evaluation and coverage. |
| D4 §10.4 | Similarity and hub routes never support absence (RT2). | Similarity and hub routes never support absence (RT2). Apply §12.3's corrected-span rule to atom evaluation and coverage. |

Evidence §4.10 adds:

> | W-58 | §§6.2, 9.1, 10.4, 12.3, 14.1 | A correction to `zh` | **Setup, short fragments.** Use separate one-scope fixtures for `und`/`Zyyy` spans ‘部署’, ‘网络部署’, ‘後續部署’ and ‘2026’, and for ‘部署’ with saved script `Hant`. Correct each to `zh` and require `Hani`, `Hans`, `Hant`, `Zyyy` and `Hant`, respectively. After rebuild, ‘部署’ hits the first two at the original bytes, and the third and fifth report the atom as not evaluated. Retry the same correction and require its original outcome and result identity, with one control and one new generation. Resume an earlier job carrying a different label or generation and require the corrected state and no old postings. Check old and new tags and scripts in history. Use contradictory bytes for each retained script, a stored `Hant` on simplified text and a stored `Hans` on traditional text. Require the saved script and show the classifier and classification read were bypassed. On `und`/`Zyyy` text ‘络續部署’, show both kinds of script evidence and require `Hani`. For a correction that classifies the text, verify it uses capture's pinned script classifier and character tables. **Long hits.** In the corrected ‘後續部署’ fixture with all tiers ready, require an exact hit for ‘續部署’, and ordinary absence for ‘回滾計’ with the note matched by `NOT 回滾計`. **Read faults.** On separate copies of the `und`/`Zyyy` ‘部署’ fixture block classification by the key store and by other retryable payload I/O. Require exactly `payload_unavailable{reason:kms}` and `payload_unavailable{reason:payload_io}`, unchanged tag, generation and log. Show each injected read fault fired. While it is active, require no operation entry, terminal result or terminal binding for that identity. Retry the same request after repair. Require `zh`/`Hani`, one operation entry and decision, one terminal binding and result, one new generation, and the exact hit after rebuild. A further retry delivers the same result and changes none of those counts. **Loss.** On a separate copy of the first fixture establish that the payload is missing. Require a committed `zh` correction retaining `Zyyy`, with that script in the log and a separate availability warning. **Restore.** For each successful correction fixture, assert the tag, selected script and generation in the operation entry, including the retained `Hant`. Restore the first fixture's pre-correction cut without its payload and replay the decided entry. Require `zh`/`Hani`, the logged generation, no classification read and a separate missing-payload warning. On another copy replay a valid older correction entry without the script field and require its original replay behavior. **Containment.** In §14.6 containment, correct the first fixture through owner direct entry. Require `zh`/`Hani` and one new generation, with no identifier or processor queued or run. Use an otherwise authorized agent session and a caller without target read access separately. Require `scope_contained` and `not_found_or_unauthorized`, respectively, before any classification read or change. In a scope closed as `restore_unresolved` require that refusal and no read for classification, tag change, generation or log entry. **Search.** Run on the D-224 base with S and 4 only. Run W-56's mixed and one-Han atoms and their negations on separate bare-`zh` corrections classified `Hani` and `Hans`. Check `atom_not_representable`, the required hint and no hit made by negating an unknown atom. On each corrected `Hant` case use `部署` and `NOT 部署` as single-atom plans. Require unknown for that span and no hit from the negation. Repeat the same atoms with outer spaces and punctuation and require the same result. In an OR with a separate confirmed hit keep the exact hit and mark the total incomplete. Observe a real postings skip and repeat the checks. Keep the fully evaluated empty-scope absence control. In the two-Han unknown case, hide that corrected span through a read restriction and compare data and text with an otherwise identical world without that span, at equal work. Require no coverage, count or hint contributed by the hidden span. For an eligible span with missing bytes, check the availability warning separately. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani`; the outage stored as a final `Zyyy` or as the first result; any other code for either fault; absence claimed after a missed fragment |

*Kept and shown:* the script, old and new; the chosen one now also in the recovery log. *For* the owner: "Did my correction take effect?" *Ordered:* yes (core §17.2).

## The read-through

I read §§5.2, 6.2, 9.1, 10.4, 12.3, 13.1, 13.2, 14.1, 14.2 and 18, RETRY-1, RL-1, T02, T10 and W-58 as they stand with Amendments 4, 9, 10, 12 and this one.

- **With Amendment 12, vote 1.** Text 4 leaves its rule for the Chinese analyzer unchanged and applies the same per-atom rule to a corrected `Hant` span on the fallback, which §9.1 does not cover. No contradiction.
- **Left open without votes 9 A and 6 with 9 B,** which go to Amendment 14: F-B11-05; SC-P36R-01; F-B29-01. An early `pending` may precede the operation entry. Retry distinguishes uncertain admission, proved absence and an existing entry. C-14.2-12 and X22 keep log resolution separate from delivery under §§6.2, 13.1 and 13.2.

## Limits: what is not proved

- I ran no product test and measured nothing. The code keeps "unknown" for shared characters. The reported P37R3 fault controls left no terminal result on that assembly. Here `lifecycle.py::_chinese_script` suppresses both read failures and returns a script only for `Hans` or `Hant`. The local classifier's codec tables distinguish the proposed mixed example. Neither observation qualifies W-58. Some subject wording originated in Sol's previous reviews, which limits independent authorship of those passages.
- `payload_io` is proposed as a reason for `payload_unavailable` on this correction.
- **Mine:** on the page "For you" its first line, the line on words, the headings and the line on what stays open; the other sentences there are Codex's, rearranged with no word changed. In §6.2 "The result is kept". In §12.3 "The classifier" for "It", because the sentence before is new. In W-58 the headings and the list of mutants.
- What would reopen it: a real collection in which many notes carry a wrong traditional label.

## Change map: draft 6 to draft 7

| Finding | Where |
| --- | --- |
| F-A13F-01 | X10, V4: Codex's cells, word for word |

Nothing else changed except the head, the line "Mine" under the limits, this map and the lineage. The page "For you" is unchanged.

## Change map: draft 5 to draft 6

Codex's words, taken over word for word. Nothing else changed except the head, the file table, the limits, this map and the lineage. The page "For you" is unchanged.

| Finding | Where |
| --- | --- |
| F-A13E-01 | C-14.2-12; X22 |
| -02 | §14.2, outage; §18; the read-through |
| -03 | RETRY-1 (e) |
| -04 | W-58, Restore; X10, V4 |
| -05 | Nothing to change; it repeats a limit that stands above |

## Change map: draft 4 to draft 5

| Finding | Where |
| --- | --- |
| F-A13D-01 | §14.2, two places; T02 (b) |
| -02 | RL-1 (d), (i), (j) |
| -03 | RETRY-1 (e) with Amendment 4, point 5; T10 (a) |
| -04 to -06 | W-58, now one whole row |
| -07 | "For you", both prices |
| -08 | Limits |
| Follows from these | The head, the file table, the read-through: §14.2's early acknowledgement is settled here and no longer named as open; the line "Mine" |

| Part of W-58 | Answers |
| --- | --- |
| Setup, short fragments | F-A13D-04 (setup), -05 (both kinds of script); F-A13C-01 (retry, old job, history), -03 (saved scripts) |
| Long hits | F-A13D-06 |
| Read faults | F-A13D-05; F-A13C-03; F-A13B-01 |
| Loss | F-A13D-05 |
| Restore | F-A13D-04 |
| Containment | F-A13D-05; the closed scope from draft 2 |
| Search | F-A13D-06; F-A13C-02 |

## Lineage

Before these: drafts 1 to 7 of Amendment 12 and their reviews.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` |
| `UPMS_D4_0_85_Amendment_13_Draft_1_2026-12-25.md` | `5e8f574b55a40f2afda1f7e9be27720ffae210410b4342d986ca505f3f84c474` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_1_2026-12-25.md` | `1fc9f07baa3e26bdab3ae3a53ed405a1bd35f73a8636127976ec05d5c1eeb214` |
| `UPMS_D4_0_85_Amendment_13_Draft_2_2026-12-25.md` | `f2b87327e2f2c80ab09834a837eedeb4ee8629f28c158e8a1a6ffba67bfa0f67` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_2_2026-12-25.md` | `439e208030e60a53d6b08550ee475194df3aa525e1d24fc74980633193f53e18` |
| `UPMS_D4_0_85_Amendment_13_Draft_3_2026-12-25.md` | `2bd8bb71346d3e5f39e2bc860645fb7143fc620ca20c5decbfbe32724d84953d` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_3_2026-12-25.md` | `1bba406a6b8cad98a5314e9e3bbb879856037608cd2afb6f30691925a95d9a0a` |
| `UPMS_D4_0_85_Amendment_13_Draft_4_2026-12-25.md` | `c18fbf28a06157493b3f876c008403e87c4d91d269dcb741c913c3b4be900eab` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_4_2026-12-25.md` | `cac6f3278ff362e34749679cd1678c359ef458121cde5854a58b13bf36732394` |
| `UPMS_D4_0_85_Amendment_13_Draft_5_2026-12-25.md` | `b72f76a581b50bcac9beae8c307fce02d37383f6f7fd232f97aaf2d98f9f7f43` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_5_2026-12-25.md` | `9bd556b0e57099cbaa09af4f085faf5e0abaa80e6b65ec329b3b3bb5a55e07c9` |
| `UPMS_D4_0_85_Amendment_13_Draft_6_2026-12-25.md` | `84d00cf35c88f9b05200157aca620d3ecf1bd1b118d844adbf6f1862219bcb3b` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_6_2026-12-25.md` | `da504e56a604433651784d3ed70625234f28a1148db4f53118e50c50d95916c6` |
| `UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md` | `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_12_2026-12-25.md` | `51a78995f57d9b40d10a92f78b3b74dec0e18380a7cc14af6256f31986de06d0` |
