# UPMS increment 16c: readings for the owner to settle

**Status:** Draft for the owner, prepared by Claude (AI, Opus 5.6); not reviewed; decides nothing.

**Basis:** commit `c171385`; D4 specification 0.85 and evidence specification 1.89 with Amendments 1 to 5 (D-209 to D-212, D-214, D-215); core 6.34 and D2 1.18 (D-208). Texts, code and tests were read. No test suite was run.

**Why you are asked.** Increment 16c closes when every test case passes. The status record counts 17 cases as passed only because an implementer chose how to read the contract. Six of them turn out to be answered by texts you have already ratified (last section). The other eleven come down to eight questions.

**How to answer.** "As recommended" settles all eight. Questions 1 to 4 say *no* to the present reading, wholly or in part. Questions 5 to 8 accept it.

## The eight questions

| No. | Question | My recommendation | If you say no to the recommendation |
| --- | --- | --- | --- |
| 1 | Is it enough to check the overview page for commitments only? (T36, T46) | **No.** Build the full check. | The evidence text must be amended to a smaller check. Errors in the other overview lines could pass this check. |
| 2 | May the ten-minute upload stall be simulated in a much shorter time? (BK-2) | **No.** Run it once for ten real minutes, and fix 2 seconds as the limit for confirming a save. | The evidence text must be amended to allow the simulated clock. The time limit is still needed. |
| 3 | Must a search for "部署 deployment" find texts that hold only one of the two words? (W-23) | **No.** Amend the test case; keep the search rule. | The search rule you ratified (D-205) must change, and the product with it. |
| 4 | May a large empty file stand in for real data in the disk-limit test? (W-18) | **Only for the starting fill.** The growth up to the limit must be real. | The evidence text must be amended to allow the shortcut. |
| 5 | Do the reads whose size limit no text names get the 4,000-token limit? (T17, CM-1) | **Yes.** Write it into D4. | You name another limit, probably 8,000. Code and tests change. |
| 6 | May an answer that carries no content leave its level of detail empty? (CM-6, also CM-1) | **Yes.** Add one sentence to the texts. | Such an answer must name the level it would have used. Small code change. |
| 7 | May an unknown event time be stored as "no time", and does "recent" mean recently saved? (V-3) | **Yes, both.** Write them into D4. | You choose another rule for unknown times or for "recent". Code changes. |
| 8 | May a test set up by hand a situation that no product command can produce? (Q4-1, Q4-5) | **Yes, for these two cases.** | New product operations must be designed only for the tests, or the two cases amended. |

**Texts to change if you follow all recommendations:** one amendment of the evidence (questions 2 and 3), and clarifying sentences for the next D4 and evidence revisions (questions 5, 6 and 7). Questions 1, 2 and 4 also need test work before their cases count as passed.

## 1. Checking the overview page (T36, T46)

**Text.** Answers must "match the reference projection's facts" (evidence, T36). That reference is an independent "implementation of the hub projection function (D4 §11) applied to a complete replay of canonical commits" (evidence §2.2). By D4 §11.1 the page also shows decisions, checkpoints, corrections, deletions, recent events and recent changes.

**Today.** Reference and test reader keep commitments only. Other lines have separate tests, but not against this reference.

**Judgment.** The reading narrows a ratified text, so a nod is not enough.

**Alternative.** Amend the evidence to "commitments only". That saves test work and gives up the independent check of the rest. The recommended way changes only tests, unless it finds an error.

## 2. The ten-minute upload stall (BK-2)

**Text.** "Stall an upload for 10 min while capturing at 1 event/s"; saves "are acknowledged within their latency target" (evidence, BK-2). A test clock is allowed only "for due dates, rotation and the 7-day overlay" (evidence §1).

**Today.** The test makes 600 saves in quick succession. Only the archive-maintenance clock runs ahead; other timers, such as the 60-second key expiry, do not live through ten minutes. The 2-second limit is the test author's choice; I found no accepted text that gives a number.

**Judgment.** This goes beyond the permitted uses of a test clock. The review found the limit acceptable, but a review cannot change the text.

**Alternative.** Amend the evidence to allow it. That saves about ten minutes of machine time per run and leaves the other timers unwitnessed.

## 3. A search in two languages (W-23)

**Text.** The case says: 'mixed "部署 deployment" query matches zh-only and en-only spans' (evidence, W-23). A span is a stretch of text in one language. The ratified search rule says the words "must all occur in one span" (D4 §10.3, D-205).

**Today.** The product follows the rule. The test passes only by overriding the language detector.

**Judgment.** The two texts contradict each other. The later, explicit rule should win. Amend the case: search "部署" with "deployment" as an *alternative* wording (D4 §10.1) and expect both texts.

**You should know.** Text is split where the script changes. So even a note reading exactly "部署 deployment" is no exact match for that search, at best a similarity suggestion. The retrieval bench should measure this.

**Alternative.** Change the rule now: a product change that reopens D-205.

## 4. The disk limit (W-18)

**Text.** With 12 GiB allowed and "8 GiB used at the start", saves, indexing and clean-up "grow the directory toward the reserve boundary" (evidence, W-18). The limit applies to "the measured size of its data directory" (D4 §16).

**Today.** An empty file fills the directory to a nominal 8 GiB, which the product counts in full. The file is then enlarged to just below the boundary, and the next save is refused.

**Judgment.** The starting fill is sound: the rule is about measured size. The jump is not: the text wants real work to do the growing.

**Alternative.** Amend the evidence to allow the jump. The recommended way needs about 1.6 GiB of real growth (8 to 9.6 GiB), with the size watched throughout: test work only.

## 5. Size limit of four kinds of read (T17, CM-1)

**Text.** Content may not exceed "the class's per-response limit" (D4 §10.10). D2 §7.3 gives recall 4,000 tokens and explanation 8,000. No text says which applies to opening a record, its evidence, its history, or a deletion's status. D4 names recall only for the two nearest relatives: "a key offer and a preview count as recall".

**Today.** All four use 4,000. Longer answers continue on further pages.

**Judgment.** This fills a gap and narrows nothing. The smaller limit protects the agent's working context and loses no content. D2's numbers remain proposed defaults until you set them after calibration.

**Alternative.** 8,000: fewer pages, but up to twice the context per answer.

## 6. Level of detail of an empty answer (CM-6, also CM-1)

**Text.** Reads serve one of three levels of detail, and "the envelope states the layer served" (D4 §10.8). The envelope is the control part sent with every answer. When a task's allowance is used up, the envelope is sent alone.

**Today.** Such an answer leaves the level empty.

**Judgment.** Sound: nothing was served, so there is no level to name, and naming one could suggest that content was sent. Case CM-1, read strictly, expects a level in every envelope. One sentence should therefore be added: "An answer without content states no layer." Amendment 2 (D-211) settled a neighbouring point, not this one.

**Alternative.** State the level the answer would have had. Small code change, with some risk of misreading.

## 7. Unknown event times and "recent" (V-3)

**Text.** An event's own time is stored "separately from commit time", with a precision that may be `unknown` (D4 §5.1). The field list in D4 §5.2 does not mark that time as optional. The overview shows "recent events with attribution" (D4 §11.1), without saying what "recent" means.

**Today.** An unknown time is stored as no time, marked `unknown`. "Recent" means saved within the last seven days; the event's own time is shown beside it.

**Judgment.** Both are sound. Any stored value would invent a time. When "recent" briefly followed the event's own time, events with unknown or old times vanished from the overview (review finding F-16C8A-02).

**Alternative.** Use the event's own time for "recent" and define a rule for unknown times. That needs design and code.

## 8. Situations set up by hand (Q4-1, Q4-5)

**Text.** Q4-1 asks what start-up does with a half-finished deletion if the requester's right is "withdrawn meanwhile". Q4-5 says "run detection again" and expects that this "does not replace the tag".

**Today.** No product command can withdraw the right in that gap, so the test writes the withdrawal into the database. Detection has no "run again" command: it runs at capture, or later, after the review of a closed scope (D4 §8.3). The test uses that later run.

**Judgment.** Sound. The real product code makes both decisions. D4 §14.2 requires the re-check, and D4 §12.3 says "Detection never replaces a corrected tag". An outside review noted that detection after an ordinary correction is unwitnessed; true, but D4 provides no such run.

**Alternative.** Add operations only for the tests. I advise against it.

## Off the list

### Already settled by ratified texts (six cases)

No record names these cases. The answer follows from the wording you ratified with D-208 and D-209 (some of it first decided in D-205). A nod is not needed, but the ledger should cite the text in place of "proposed reading".

| Case | What was thought open | What settles it |
| --- | --- | --- |
| T55 | Whether similar labels such as "db-choice" and "database" get a hint by a similarity score | D4 §12.1 states the rule and the threshold 0.85, provisional until calibration (D-209). |
| T143, CAP-1 | How a search reports that it ran out of time | D4 §16: "the total is a lower bound; coverage records `work_budget` with the unevaluated part". D4 §10.4 forbids "nothing found" in that case (D-209). |
| F1-man | What happens to a note that inherits a restriction | Notes do not inherit restrictions (D4 §8.1), and restricted records are kept from every model-based job (D4 §9.2, from D-205). |
| T04 | What a restore does when the replacement text of a redaction is in no copy | Core 6.34, T04: the replacement "is listed as missing where no copy of it survives" (from D-205; ratified with D-208). D4 §14.4 agrees. |
| V-60 | What is counted when the size of a sent answer is checked | D4 §10.10 counts the exact rendered text that is handed over (D-209). |

**Wording to repair in the next revision (V-60).** The case limits every answer to its content bound plus 256 tokens. A `search` answer also has a structure part with a limit of its own (D4 §10.10), which the case's wording leaves out.

The notes in the source README that still call the F1-man and T04 points open are out of date.

### Waiting for the migration contract (five cases)

T16(a), V-54, X10, X23 and W-21 rest on the rules for upgrading an existing database. Those rules are not ratified as a whole and will come to you as their own contract. Nothing is asked about them here.
