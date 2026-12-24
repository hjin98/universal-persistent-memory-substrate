# D4 0.85 · Amendment 4, draft 2: places where a test case and the contract do not meet

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6), with much of the wording taken from Codex's review of draft 1 · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces `UPMS_D4_0_85_Amendment_4_Draft_1_2026-12-24.md`; the review is `UPMS_D4_0_85_Amendment_4_Sol_Review_2026-12-24.md`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §§3.2, 6.2, 10.3, 11.2, 14.4, 15, 19 and readings R-14 and R-44;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), the rows named under each point.

Both are in force by D-209, with Amendments 1 to 3 (D-210 to D-212).

## Why

Increment 16c closes only when every case of evidence sections 3 and 4 passes. For ten cases the evidence and D4 do not say the same thing, or the case does not say enough to be tested. Points 1, 2 and 9 need new product code. The other points repair the texts.

## Text

**1. Keys that a worker holds when a barrier commits (SC-16C7-01).** D4 §15, after the item on index, segment and hub keys, add:

> At a barrier commit, publication and further leases are refused for affected attempts of an older epoch. Before a new release for the affected scope, `upmsd` drops the affected cached keys and decrypted copies, and confirms that each affected worker has dropped its leased keys and the plaintext that depends on them, or has exited. `upmsd` may end a worker that does not confirm. If neither is confirmed by the barrier's deadline, the barrier fails as in §13.2. Workers receive only the keys their current attempt needs. A lease and its plaintext end with their use, and at the latest 60 s after the unwrap that authorized them; a worker that still holds them then exits.

§3.2's row on the KMS says "the data, index, segment and hub keys a job needs" and refers to this rule. The case texts of S-7 and ENC-1 (i) stay as they are. Their test holds a real worker across the barrier and tries a release. This changes the draft's first answer, which would have weakened core §14.2. The work of such a worker is refused after the barrier anyway, so ending it loses nothing that would have been kept.

**2. The surviving log at a restore over an existing instance (BK-3 (viii)).** D4 §14.4 step 2, at the end of the item "A surviving local log", add:

> Before it takes a surviving local log as proof, `upms restore` shows the log's head to the re-authenticated owner and asks whether this is the uninterrupted log of the live writer, never put back from a copied log or volume. Only an explicit yes makes it a witness. No, unknown, invalid input or no answer withholds the proof. The answer is recorded with the restore, the log's identity and its head, and the log is checked again before use. A log that is no witness may still supply entries for the replay. The rules on heads, markers and the replica apply unchanged. If nothing proves the latest position, the instance stays closed as unproven.

BK-3 (i), (iv), (v) and (viii) then run through the command. (viii) runs once with "no" and once with "unknown", with a head at or above every other, and checks that the instance is closed before the acknowledgement and contained after it. C-14.4-16, -25 and -29 name the answer.

**3. A hub line whose sources carry different tags (V-13).** D4 §11.2, replace "A line's tags are the union of its sources' tags; it is served only to readers who satisfy them (OV2, T111)." by:

> Each served line carries the union of the tags of every source used to compute it, and its reader satisfies that union (OV2, T111). A line assembled for a reader is computed only from sources that reader may read: its fields, order, counts and pages too. For that reader the result equals the same assembly without the other sources, opaque tokens aside. A line that cannot be divided and has a source the reader may not read is withheld.

V-13 expects: "the entitled reader gets both sources and the union of tags; the other reader gets exactly the result of a world without the older source; a fixed line with that source is withheld." T111, C-11.2-2 and the overview rows refer to the same rule. The mutant stays.

**4. The answer to a write (V-64).** D4 §19, replace "returns the operation's JSON plus the text rendering of §10.5" by:

> returns the operation's JSON and, when the result carries memory text, the text rendering of §10.5. An acknowledgement without memory text returns its JSON envelope.

C-19-1 takes the same words. The test uses one real acknowledgement and one deletion preview.

**5. Retry of a coordination write (RETRY-1).** `record_coordination` is not an operation of the recovery log (§14.1). D4 §6.2, at the end of "Result records", add:

> A write that is not in the recovery log and was committed after a restore's cut is gone with its binding and result. A retry is then a new request under current authorization and preconditions, and the restore's gap is reported where it applies, even if the log's head was proven.

RETRY-1 (c): "For a committed coordination write whose binding and result the cut kept, the retry returns the original outcome and identities, with no second effect. If the cut predates the write, the retry is a new request and the gap is reported. For a decided `delete_confirm`, both variants stay: the surviving result, and the missing one recreated from the log." RETRY-1 (e): "For the acknowledgement of a committed coordination write, make `account.before_commit` fail: the caller gets `release_unavailable`, no accounting entry for that answer is committed, the stored outcome and identities are unchanged, and a normal retry succeeds with no content charged. `release.before_commit` and the spent allowance are exercised on the confirmation retry, which carries content."

**6. The volume of the simulated year (T97).** No accepted text gives an arrival rate. The core's envelope is 100,000 live event revisions. T97 becomes:

> From an empty store, simulate twelve months with 100,000 new event revisions: 8,334 in each of months 1 to 4 and 8,333 in each of months 5 to 12, spread evenly. Each month apply the deletions and the corrections and redactions of profile §3.7 to that month's arrivals, rounded down, the latter two in turn. In month 7 add one burst of 1,000 deletions in a simulated hour, on other eligible revisions. Apply the profile's yearly rebuilds and its maintenance limits. At the end of each month no release record, processing record, ancestry edge or tombstone is gone without a request, and storage growth and the live inventory are reported. A release older than 90 simulated days is still there after a later commit.

This is a test load, not a forecast, and it does not qualify the envelope.

**7. A span that has no vector yet (X27).** Replace "the unpublished span is found through the A delta" by:

> Before the new vector is published, the answer counts the span as waiting for embedding (§10.5) and names it when it falls among the names shown. A matching E1 query finds it through the E1 delta. A structural query reports the unextracted work as unevaluated. While a rebuild runs, the old set serves until the switch. If a query cannot be embedded because the lane is busy, similarity is reported as unevaluated with `worker_saturated`, the exact results stand and no absence is stated; when the lane is free, the old set answers.

X27's other parts stay. D4 §10.3 step 4 also requires every eligible vector in the A delta to be scored. A vector exists only in a worker until it is published, so today no such vector can be seen by a query. This amendment does not remove that duty; C-10.3-6 keeps it, with the note that no population of that kind exists in this slice.

**8. Language tags and copies.**
- V-10: "For F-MIX, assert the byte ranges and scripts [0,10) Hans, [10,21) Latn, [21,33) Hans, and that each span's tag and confidence are those of the pinned identifier on that run, `und` below 0.8. In a second case put the confidence on both sides of 0.8. A third case has two languages in one script." The mutant stays.
- TE-02: "Exercise every copy, projection, summary, rendering and export of the slice: search, overview, a checkpoint and its retrieval, later pages, retried results that carry content, and an archive round trip. Each keeps kind, status, interpretation state and attribution where they apply. A shorter form keeps the same marks. If no permitted form fits, the operation's own rule for paging, checkpoint priority or an envelope-only answer applies, and only omissions the reader may know of are counted." The fixture asserts `recorded` on a record that has it.

**9. Looking up a coordination key (ENC-1 (h), X31 (i)).** The accepted texts disagree. Annex 6.32 and D4 §9.2 list coordination keys among what exact lookup covers, and both cases ask for it. D4 §10.3 step 10 (R-44, D-205 B20) says that structural atoms do not reach coordination records. D4 §10.3 step 10, replace "Structural atoms do not reach them, so a plan with a structural atom never states absence over them." by:

> The atom `key:` finds a coordination record whose normalized key equals the given one, by exact lookup in the canonical tables, when the reader may read the record and its key. No other structural atom reaches these records, so a plan with one of the others never states absence over them.

R-44 and C-10.1-7 follow. ENC-1 (h) and X31 (i) then ask for the record with its protected key text. Records whose key the reader may not read are still reported as unevaluated, as today.

## Changes from draft 1

| Finding | Answer |
| --- | --- |
| F-A4-01 | Taken: the stronger rule and a change of the product, not a narrower text. Added: `upmsd` may end the worker, and the failure at the deadline. |
| F-A4-02, -03, -04, -05, -06, -07, -08 and -09 | Taken, mostly in the reviewer's words. In -06 the month's arrivals are given as a total and a split. In -07 the open duty on the A delta stays, with a note. |
| F-A4-10 | Taken: draft 1 was wrong to call this only a gap in the code. Point 9 proposes the answer. The reviewer has not seen it. |

## Not settled here

- BK-3's nonlocal processor. The pilot binds local processors only; the core's T176 asks for the case.
- The migration contract, the readings under which 17 cases count, and the full-size runs.

## Effect

- **Product.** Point 1: a revocation from `upmsd` to its workers. Point 2: a question in `upms restore`. Point 9: one lookup. The other points should need tests only.
- **Safety.** Points 1 and 2 make the product stricter. Point 9 must not reveal that a hidden key exists.
- **Upstream.** None is narrowed. Point 1 follows core §14.2 as written, point 3 follows OV2 and D1 F-46.2, and point 9 follows annex 6.32.

## What would reopen it

A confirmation from workers that cannot be had within the barrier's target of 2 s; a line that shows a trace of a hidden source; an accepted arrival rate for the pilot.
