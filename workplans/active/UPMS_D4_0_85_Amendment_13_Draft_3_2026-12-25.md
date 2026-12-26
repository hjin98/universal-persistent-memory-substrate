# D4 0.85 · Amendment 13, draft 3: a note corrected to Chinese, and what is stored as an answer

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

Tick the recommendation to adopt its text, or leave it blank to defer it. Your yes accepts the text, not code.

**The question.** You correct a note's language to Chinese. Shall the program then find out whether its characters are simplified, traditional or shared by both? Today a note with the script "unknown" and only shared characters keeps "unknown". "部署" is then not found in it, and the answer says "not evaluated".

**1. Yes (recommended).** Finds 部署 in evaluated shared or simplified spans. A saved traditional label stays even when the letters look shared. Notes routed by a traditional label still need three characters, even if their text looks shared. If that label is wrong, correct the note to `zh-Hans` (simplified) instead. It works for notes and messages, not for additions to a note. And for every change: a passing refusal cannot replace a recorded answer, and is not kept as the final one.

**The price.** New code. The correction may need to read the saved text before it can proceed. It reindexes the span, and mixed or short fragments can lose exact hits and be reported as not evaluated. A temporary read refusal changes nothing. Retry the same request after repair. Permanently unavailable text keeps its saved script and its coverage warning. Built in part: clearly simplified or traditional text is recognized, shared characters are not.

**2. No, or blank.** As now: for shared characters you must correct to `zh-Hans`. By the text, a passing refusal can be kept as the final answer.

**Still open, whatever you choose:** a surviving replacement text can be listed as lost (F-B11-05); two rules disagree on whether the safety start before a restore decides open changes (SC-P36R-01); a key-store outage can close an area or make a text look lost (F-B29-01).

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10 and 12 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`. **‡** marks words of mine for which Codex gave none; the sign is not part of the text.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 6.2, 9.1, 10.4, 12.3 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-6.2-1, -6, -8, V-20; the new row W-58 in §4.10 |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its A2, the row `payload_unavailable` of §18 |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md`, `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6`.

**Scientific record: none material,** because these are rules for a label, for coverage and for retries; no meaning of D1 or method of D2 changes.

Texts S and 4 are one vote.

## Text S: what is stored

It settles D4 §6.2, which stores the first result of a change, an error too, against "send the same request again". Amendment 4's paragraph on the coordination cut follows "Result records" unchanged.

Old (D4 §6.2, "Result records"):
> The first result of every mutating call, success or error, is stored as

New:
> Store the first terminal operation result, including a terminal error, under its original binding. An attempt refusal, uncertain admission, pending decision, unfinished fence or failed delivery named by this section or an applicable operation, dependency or release rule never creates or replaces a terminal result. Keep the existing entry, outcome, result and receipt identity. After a known entry, complete or deliver that request under its own rules. When admission is uncertain, neither store a terminal answer nor start new work until serialized reconciliation establishes the binding or proves absence and rollback. Until then, use the applicable dependency refusal, without claiming that the request had no effect or acknowledging success. Unlogged work lost at the cut follows Amendment 4. The result is kept as

Old (D4 §6.2, "Result records"):
> A retry returns that record.

New:
> A retry follows the same binding and delivers the recorded result if available and authorized, subject to current release rules. If only the restore receipt survives, apply §14.4. Apply the dependency and fence rules in force when the result cannot be delivered. A retry uses the same tenant, authorized principal, request ID and logical arguments. Recheck authority before any new effect or disclosure. Staging and content-free attempt accounting may remain under their own rules.

Small places:

| Place | Old | New |
| --- | --- | --- |
| ‡ D4 §6.2 | Same `request_id` and same argument digest returns the first result; same | Same `request_id` and same argument digest follows the existing binding ("Result records", below); same |
| ‡ D4 §6.2 | is the same request: it returns the first result, delivered under | is the same request; its result is delivered under |
| D4 §5.2, `idempotency` | Same identity and digest returns the stored result; a different | Same identity and digest: Retry follows §6.2 under current limits and authority; a different |
| ‡ Amendment 9, A2, §18 | The refusal is not stored as the request's result (§6.2), so the same request may be sent again | The refusal is not stored as the request's result (§6.2), so the same request may be sent again. Which other refusals keep a request open, and their reasons, is said with each operation; the retry follows §6.2. For a bare-zh correction, §12.3 gives the retryable classification refusals and their reasons. |
| Evidence, C-6.2-1 | Same `request_id` and digest returns the first result | Retry follows §6.2 under current limits and authority |
| Evidence, C-6.2-6 | Retry returns first result under the current bounds of §10.10, current eligibility, paginated | Retry follows §6.2 under current limits and authority: the bounds of §10.10, eligibility, paginated |
| Evidence, C-6.2-8 | First result (success or error) of every mutating call stored as a result record | Keep the first terminal result and identity. Provisional and delivery failures do not replace it. RETRY-1(c) checks both the receipt and the unlogged cut-gap case |
| Evidence, C-6.2-8, note | V-20 (1.3) exercises: Error results of non-logged mutating calls are never retried; | V-20 exercises the stored quota refusal. W-37 exercises the unstored capture identifier refusals. Each operation's own row checks its attempt refusals. Run RETRY-1(e) with the current authorization, pagination and allowance checks; |
| Evidence, V-20 | \| V-20 \| C-6.2-8 \| Error results of non-logged mutating calls are never retried \| | \| V-20 \| C-6.2-8 \| Keep the first terminal result and identity. Provisional and delivery failures do not replace it. RETRY-1(c) checks both the receipt and the unlogged cut-gap case. \| |

## Text 4: the correction

Old (D4 §12.3):
> in place of a detection confidence, and history shows both.

New:
> in place of a detection confidence, and history shows both. On correction to bare `zh`, retain a recorded `Hans` or `Hant`. Otherwise, for available text with Han, use `Hans` or `Hant` when the versioned classifier distinguishes the form, and `Hani` when it does not. For text with no Han, or a payload established to be unavailable, retain the recorded script and report any applicable coverage limit. If a retryable read failure prevents classification for a new correction that has passed authorization and scope admission but has no operation entry, return `payload_unavailable{reason:kms}` for a key-store outage or `payload_unavailable{reason:payload_io}` for other retryable payload I/O. Refuse before logging and allow the same request to be retried under §6.2. This is an attempt refusal of §6.2. A later successful retry starts one generation. The classifier uses fixed character tables. It is not a processor. It may run for an otherwise admitted owner correction in §14.6 containment. An ordinary correction to a scope closed as `restore_unresolved` is refused under §14.4 and Amendment 9 A8. When an eligible span affected by this correction has no confirmed exact hit and the query can affect the answer, report it as not evaluated if its route cannot settle the fragment. This includes a Han fragment outside one normalized run of at least two Han characters on the Chinese route and one too short for the fallback on a retained or newly classified Hant span. Ignore outer punctuation and spaces. Keep this coverage after segment pruning. Count only currently readable spans and report byte availability separately.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §9.1 | the share of spans tagged `und` and the spread of detection confidence. | the share of spans tagged `und` and the spread of detection confidence. Apply §12.3’s corrected-span coverage rule before asserting absence. |
| D4 §10.4 | Similarity and hub routes never support absence (RT2). | Similarity and hub routes never support absence (RT2). Apply §12.3’s corrected-span coverage rule before asserting absence. |

Evidence §4.10 adds:

> | W-58 | §§6.2, 9.1, 10.4, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. A repeated request and a late result of the earlier generation (Q4-5) leave the corrected script. Keep a recorded `Hant` when the available bytes would otherwise classify as `Hans`. Run with only S and 4. For ‘成，然后’ and ‘部’ in ‘完成，然后部署’, run with all otherwise required tiers ready. After a miss, require the affected readable scope to be reported as not evaluated, including after pruning, and withhold absence. On an independent fully evaluated empty scope, require the normal absence statement. Repeat without permission to read that span and require the same coverage as without the hidden span. On separate copies block classification of a `Zyyy` Han span by the key store and by other retryable payload I/O. Require exactly `payload_unavailable{reason:kms}` and `payload_unavailable{reason:payload_io}`, unchanged tag, generation and log. Inspect result rows during refusal and after repair. Retry the same request after repair: `Hani`, one new generation, and the exact hit after rebuild. A permanent missing-payload control keeps its recorded script and its unavailable coverage. In a scope in §14.6 containment require the same tags and no identifier run. In one closed as `restore_unresolved` require that refusal and no read for classification, tag change, generation or log entry. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani`; the outage stored as a final `Zyyy` or as the first result; any other code for either fault; absence claimed after a missed fragment |

*Kept and shown:* the script, old and new. *For* the owner: "Did my correction take effect?" *Ordered:* yes (core §17.2).

## The read-through

I read §§5.2, 6.2, 9.1, 10.4, 12.3 and 18 as they stand with Amendments 4, 9, 10, 12 and this one.

- **With Amendment 12, vote 1.** Its §9.1 already reports unknown parts of Chinese words for every span under the Chinese rule. The coverage rule of Text 4 says the same for a corrected span and adds what §9.1 does not cover: a fragment that is too short for the fallback on a `Hant` span. No contradiction.
- **Left open without votes 9 A and 6 with 9 B,** which go to Amendment 14: F-B11-05; SC-P36R-01; F-B29-01. Also D4 §14.2: step 4 can say to acknowledge before the fences of §13.2 clear, and a log-copy failure on a part can say `pending` before the operation entry. Text S keeps such an early `pending` from being stored as a result.

## Limits: what is not proved

- I ran no product test and measured nothing. W-58 was not run in this form. The code keeps "unknown" for shared characters. The refusal of a correction during a read fault is built in piece P37R3, which did not pass its review as a whole.
- `payload_io` is a new code; no accepted text has it.
- **Mine, beside ‡:** the page "For you" but for the sentences that Codex gave for it; in §6.2 "The result is kept"; in §12.3 "This is an attempt refusal of §6.2"; in C-6.2-8's note "Each operation's own row checks its attempt refusals"; in C-6.2-6 its last words, kept from the old row. W-58 is shortened as in draft 2.
- What would reopen it: a real collection in which many notes carry a wrong traditional label.

## Change map: draft 2 to draft 3

| What | Where |
| --- | --- |
| F-A13B-01 | §12.3; A2's row; W-58; "For you" |
| F-A13B-10 | Of its sentences only "A passing refusal cannot replace a recorded answer" concerns Text S; "For you" |
| F-A13B-11 | The links of §§6.2 and 12.3 stay; draft 2's sentence on P37R3 is out |
| Votes 9 A and 6 with 9 B, Text T, their rows and F-A13B-02 to -09 | Out; Amendment 14 |
| Draft 2 said of this vote "Not built" | Corrected: built in part |
| Amendment 12 and the core's amendment are ratified | The base; the sentences on their pending votes are out |

## Lineage

Before these: drafts 1 to 7 of Amendment 12 and their reviews.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` |
| `UPMS_D4_0_85_Amendment_13_Draft_1_2026-12-25.md` | `5e8f574b55a40f2afda1f7e9be27720ffae210410b4342d986ca505f3f84c474` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_1_2026-12-25.md` | `1fc9f07baa3e26bdab3ae3a53ed405a1bd35f73a8636127976ec05d5c1eeb214` |
| `UPMS_D4_0_85_Amendment_13_Draft_2_2026-12-25.md` | `f2b87327e2f2c80ab09834a837eedeb4ee8629f28c158e8a1a6ffba67bfa0f67` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_2_2026-12-25.md` | `439e208030e60a53d6b08550ee475194df3aa525e1d24fc74980633193f53e18` |
| `UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md` | `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_12_2026-12-25.md` | `51a78995f57d9b40d10a92f78b3b74dec0e18380a7cc14af6256f31986de06d0` |
