# D4 0.85 · Amendment 13, draft 4: a note corrected to Chinese, and what is stored as an answer

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

One vote for two subjects. Tick the recommendation to adopt its text. No or blank keeps the current rules. Your yes accepts the text, not code.

"Script" means: simplified, traditional or shared characters. A "span" is a stretch of a stored note or message in one language. To "reindex" is to build its search entries anew.

**1. The correction to Chinese.** When you correct a stored span to Chinese, should the program use its characters to choose a search rule if it has no saved simplified or traditional script?

*Recommended.* Yes lets a search find 部署 in evaluated shared or simplified spans after reindexing. An existing simplified or traditional script stays even if the characters suggest the other one. A traditional span still needs a three-character fragment. Use `zh-Hans` to fix a wrong traditional label. The correction applies to stored event spans, including notes and messages.

*The price.* The correction can read saved text, records the chosen script for recovery, and reindexes the span. Mixed and short fragments can lose exact hits and be reported as not evaluated. If a temporary read fault stops classification before the correction is entered, the tag stays as it was. Retry the same request after repair. If the text is established missing, the saved script and coverage warning stay. The code recognizes clearly simplified and traditional text in some cases. The shared-script correction and its full check still need work. How often this correction loses an exact hit has not been measured.

*No or blank.* For the short hit on a note whose script is still unknown, use `zh-Hans` explicitly.

**2. What is kept as the answer to any change.**

*Recommended.* For every change, the first final answer stays recorded, including final errors such as a quota refusal on saving a note. Temporary refusals and failures to deliver an answer do not become that answer. Repeat the same request number and arguments.

*The price.* If the program cannot tell whether the change started, it checks before starting work again. The change may already have taken effect while the reply is blocked. Getting the answer again uses today's permissions and page limits and may spend the current allowance again. After restore you may receive only a receipt. If the restore lost an unlogged change and its request record, the repeat can run anew.

*No or blank.* The present general rule says to keep the first result, including errors. Existing exceptions already let you retry certain failed capture attempts and try delivery again.

**Still open, whatever you choose:** a surviving replacement text can be listed as lost (F-B11-05); two rules disagree on whether the safety start before a restore decides open changes (SC-P36R-01); a key-store outage can close an area or make a text look lost (F-B29-01).

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10 and 12 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 6.2, 9.1, 10.4, 12.3, 13.1, 14.1 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-6.2-1, -6, -7, -8, V-20, RETRY-1, RL-1, T02; the new row W-58 in §4.10 |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its A2, the row `payload_unavailable` of §18 |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md`, `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6`.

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
| Amendment 9, A2, §18 | The refusal is not stored as the request's result (§6.2), so the same request may be sent again | The refusal is not stored as the request's result (§6.2), so the same request may be sent again. Apply §6.2 and the applicable operation, dependency and release rules. For a bare-zh correction, §12.3 gives the retryable classification refusals and their reasons. |
| Evidence, C-6.2-1 | Same `request_id` and digest returns the first result | Same-identity retry follows §6.2; verify the original result identity and one effect for a completed request |
| Evidence, C-6.2-6 | Retry returns first result under the current bounds of §10.10, current eligibility, paginated | Retry follows §6.2 with current authorization, eligibility, §10.10 bounds, allowance and pagination |
| Evidence, C-6.2-7 | later retry receives the result | later delivery follows §6.2 under current release rules |
| Evidence, C-6.2-8 | First result (success or error) of every mutating call stored as a result record | Keep the first terminal result and identity. Provisional and delivery failures do not replace it. RETRY-1(c) checks both the receipt and the unlogged cut-gap case |
| Evidence, C-6.2-8, note | V-20 (1.3) exercises: Error results of non-logged mutating calls are never retried; | V-20 checks a stored quota error. W-37 and W-58 check attempts that store no result. RL-1 and T02 check a pending decision and fence, and RETRY-1(c) and (e) check restore and delivery; |
| Evidence, V-20 | \| V-20 \| C-6.2-8 \| Error results of non-logged mutating calls are never retried \| | \| V-20 \| C-6.2-8 \| Terminal quota refusal survives a quota increase on same-ID retry \| |
| Evidence, RETRY-1 (e) | the final normal retry returns that original result under current eligibility, charged to the task allowance, with no duplicate effect | the final normal retry returns that original result under current eligibility, charged to the task allowance, with no duplicate effect. On a separate copy withdraw the caller's operation authority before retry. Assert refusal without disclosure and no replacement result. Restore authority and require the original result and one effect. Keep V-5's eligibility and pagination control |
| Evidence, RL-1 | and nothing is acknowledged before its `commit` decision; (k) both end | and nothing is acknowledged before its `commit` decision; for (d), (i) and (j): While admission is uncertain, retry with the same ID. Require no terminal reply stored and no new operation. After reconciliation distinguish a surviving entry from proved absence and rollback, then require one total effect and one terminal result. (k) both end |
| Evidence, T02 (b) | if the stall outlasts the deadline it fails `barrier_deadline_failed` and stays pending, never acknowledged. | if the stall outlasts the deadline it fails `barrier_deadline_failed` and stays pending, never acknowledged. Observe the restriction and retain any already committed outcome and result identity. The deadline reply is not stored as the result. Retry after the fence clears and require the original binding, one barrier and no earlier success. |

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

> | W-58 | §§6.2, 9.1, 10.4, 12.3, 14.1 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. Retry the same correction and require its original outcome and result identity, with one control and one new generation. Resume an earlier job carrying a different label or generation and require the corrected state and no old postings. Check old and new tags and scripts in history. Restore a cut from before the correction with its decided log and a missing target payload. Require the logged tag, script and generation, with no classification read and with the separate missing-payload warning. Use contradictory bytes for each retained script, a stored `Hant` on simplified text and a stored `Hans` on traditional text. Require the saved script and show the classifier and classification read were bypassed. On a `Zyyy` span with both kinds of Han require `Hani`. Run on the D-224 base with S and 4 only. Use W-56's mixed and one-Han atoms on a span corrected to `zh` with script `Hani` or `Hans`, checking the required reason and hint. On each corrected `Hant` case use `部署` and `NOT 部署` as single-atom plans. Require unknown for that span and no hit from the negation. In an OR with a separate confirmed hit keep the exact hit and mark the total incomplete. Observe a real postings skip and repeat the checks. Require normal absence in a fully evaluated empty scope. Compare data and text with and without the hidden span at equal work. For an eligible span with missing bytes, check the availability warning separately. On separate copies block classification of a `Zyyy` Han span by the key store and by other retryable payload I/O. Require exactly `payload_unavailable{reason:kms}` and `payload_unavailable{reason:payload_io}`, unchanged tag, generation and log. Show each injected read fault fired. While it is active, require no operation entry, terminal result or terminal binding for that identity. After repair require one operation entry, its required decision, one terminal binding and one result. A further retry delivers that result. Retry the same request after repair: `Hani`, one new generation, and the exact hit after rebuild. A permanent missing-payload control keeps its recorded script and its unavailable coverage. Use owner direct entry in a §14.6 scope. Require the ordinary correction's tags with no identifier or processor queued or run. Use an agent and a reader without target access separately and check the §14.6 and §7.2 refusals before any classification read or change. In a scope closed as `restore_unresolved` require that refusal and no read for classification, tag change, generation or log entry. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani`; the outage stored as a final `Zyyy` or as the first result; any other code for either fault; absence claimed after a missed fragment |

*Kept and shown:* the script, old and new; the chosen one now also in the recovery log. *For* the owner: "Did my correction take effect?" *Ordered:* yes (core §17.2).

## The read-through

I read §§5.2, 6.2, 9.1, 10.4, 12.3, 13.1, 14.1 and 18 and W-58 as they stand with Amendments 4, 9, 10, 12 and this one.

- **With Amendment 12, vote 1.** Text 4 leaves its rule for the Chinese analyzer unchanged and applies the same per-atom rule to a corrected `Hant` span on the fallback, which §9.1 does not cover. No contradiction.
- **Left open without votes 9 A and 6 with 9 B,** which go to Amendment 14: F-B11-05; SC-P36R-01; F-B29-01. Also D4 §14.2: step 4 can say to acknowledge before the fences of §13.2 clear, and a log-copy failure on a part can say `pending` before the operation entry. Text S keeps such an early `pending` from being stored as a result.

## Limits: what is not proved

- I ran no product test and measured nothing. The code keeps "unknown" for shared characters. P37R3 reported both read-fault controls. This copy's correction path still suppresses those read errors, and W-58 has not run.
- `payload_io` is proposed as a reason for `payload_unavailable` on this correction.
- **Mine:** on the page "For you" its first line, the line on words, the headings and the line on what stays open; in §6.2 "The result is kept"; in RL-1 "for (d), (i) and (j)"; in §12.3 "The classifier" for "It" and in W-58 "a scope" for "one", because the sentence before is new. The other sentences on that page are Codex's, rearranged with no word changed. W-58 is shortened as in draft 2.
- What would reopen it: a real collection in which many notes carry a wrong traditional label.

## Change map: draft 3 to draft 4

| Finding | Where |
| --- | --- |
| F-A13C-01 | §14.1; W-58 |
| -02 | §§12.3, 9.1, 10.4; W-58 |
| -03 | §12.3; A2's row; W-58; Limits |
| -04 | §§6.2, 5.2, 13.1; C-6.2-7 |
| -05 | C-6.2-1, -6, -8, V-20, RETRY-1, RL-1, T02 |
| -06 | "For you", in two parts |
| -07 | Limits |
| Follows from these | The head, the file table, the read-through, the lines "Kept and shown" and "Mine"; no sign ‡ is needed any more |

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
| `UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md` | `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_12_2026-12-25.md` | `51a78995f57d9b40d10a92f78b3b74dec0e18380a7cc14af6256f31986de06d0` |
