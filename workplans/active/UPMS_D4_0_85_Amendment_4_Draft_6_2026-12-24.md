# D4 0.85 · Amendment 4, draft 6: places where a test case and the contract do not meet

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6), with most of the wording taken from Codex's five reviews · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces drafts 1 to 5 (`UPMS_D4_0_85_Amendment_4_Draft_1_2026-12-24.md`, `…_Draft_2_…`, `…_Draft_3_…`, `…_Draft_4_…`, `…_Draft_5_…`). Their reviews are `UPMS_D4_0_85_Amendment_4_Sol_Review_2026-12-24.md`, `…_Sol_Review_2_…`, `…_Sol_Review_3_…`, `…_Sol_Review_4_…` and `…_Sol_Review_5_…`.

**Changes:**
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`), §§3.2, 6.2, 9.2, 11.2, 13.2, 14.4, 15 and 19;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), the rows named under each point.

Both are in force by D-209, with Amendments 1 to 3 (D-210 to D-212).

## Why

Increment 16c closes only when every case of evidence sections 3 and 4 passes. For ten cases the evidence and D4 do not say the same thing, or the case does not say enough to be tested. Points 1 and 2 need new product code. The other points repair the texts.

## Text

**1. Keys that a worker holds when a barrier commits (SC-16C7-01).** D4 §13.2, after the paragraph on the barrier commit, add:

> **Worker leases.** Workers may receive data and derived keys only for their attempt's named inputs. `upmsd` authorizes and registers each lease as one operation ordered against the barrier commit. It records the attempt, process identity and epoch before any reply can be delivered. At a barrier commit it fences publication and lease authorization of affected attempts of an older epoch and revokes their leases. From the commit, affected new releases are blocked until both fences clear.
>
> `upmsd` accepts a drop acknowledgement only from the bound worker process and only for the identified barrier epoch and its affected leases. The worker acknowledges after discarding those leases and their dependent plaintext and preventing installation or use of all late replies for those leases. Confirmed exit of the bound process also clears its leases; `upmsd` may end the process. A closed connection or a signal sent is not enough.
>
> One deadline of 2 s, on a monotonic clock from the barrier commit, covers both waits: for the send owners and for the workers. The revocation starts at once and does not wait for the senders. If either fence is unfinished at the deadline, the barrier fails with `barrier_deadline_failed`: the request stays pending, the restriction stays in force, and affected releases stay blocked until both fences are shown to be clear, on a retry and after a restart too. An unfinished fence is never acknowledged.

§§3.2 and 15 refer to this rule. §3.2's row on the KMS becomes: "Only `upmsd` holds KMS credentials; workers receive from `upmsd` only the data, index, segment and hub keys that their current attempt needs, held for at most the key-cache bound of 60 s and revoked at a barrier (§13.2)". A lease ends with its use, and at the latest 60 s after the unwrap that authorized it; a worker that still holds the key or its plaintext then exits.

In S-7, "workers receive only the data keys of the units their job names" becomes "workers receive data and derived keys only for their attempt's named inputs". The other words of S-7 and ENC-1 (i) stay, and both add: "Give the cooperating worker an affected lease and dependent fixture plaintext. Require both to be gone before its acknowledgement clears the worker fence. Separately hold an authorized reply across the barrier and require that the worker neither installs nor uses it after clearance. Exercise also a worker that is ended with its exit confirmed, and a worker not confirmed at the shared deadline. In the last case verify `barrier_deadline_failed`, the pending state and blocked affected releases, on a retry and after a restart of the daemon, until clearance is proven."

S-7 also adds: "Request an unnamed data input and an unnamed input for each derived key kind. Require each request to be refused." ENC-1 (i) also adds: "Race lease authorization and registration against the barrier commit. Require either a pre-commit registered lease included in revocation or a refused older-epoch authorization. With the affected leases held fixed, present two invalid acknowledgements in separate cases. Use another registered worker process with the current barrier epoch, then use the bound process with an earlier epoch. Require the current worker fence to stay in force in both cases." The cases of a late reply and of the senders stay independent.

T02 keeps its own sender cases. I-5 measures the whole path, the durable decision and the acknowledgement included. C-13.2-14 takes the worker's branch; C-3.2-9, C-3.2-10, C-15-4 and C-15-11 take the lease checks.

The work of such a worker is refused after the barrier anyway, so ending it loses nothing that would have been kept.

**2. The surviving log at a restore over an existing instance (BK-3 (viii)).** D4 §14.4 step 2, at the end of the item "A surviving local log", add:

> Before it takes a surviving local log as proof, `upms restore` shows the log's head to the re-authenticated owner and asks whether this is the uninterrupted log of the live writer, never put back from a copied log or volume. Only an explicit yes makes it a witness. No, unknown, invalid input or no answer withholds the proof. The answer is recorded with the restore, the log's identity and its head, and the log is checked again before use. A log that is no witness may still supply entries for the replay. The rules on heads, markers and the replica apply unchanged. If nothing proves the latest position, the instance stays closed as unproven.

BK-3 (i), (iv), (v) and (viii) then run through the command. (viii) runs once with "no" and once with "unknown", with a head at or above every other, and checks that the instance is closed before the acknowledgement and contained after it. C-14.4-16, -25 and -29 name the answer.

**3. A hub line whose sources carry different tags (V-13).** D4 §11.2, replace "A line's tags are the union of its sources' tags; it is served only to readers who satisfy them (OV2, T111)." by:

> Each served line carries the union of the tags of every source used to compute it, and its reader satisfies that union (OV2, T111). A line assembled for a reader is computed only from sources that reader may read: its fields, order, counts and pages too. For that reader the result equals the same assembly without the other sources, opaque tokens aside. A line that cannot be divided and has a source the reader may not read is withheld.

V-13 expects: "the entitled reader gets both sources and the union of tags; the other reader gets exactly the result of a world without the older source; a fixed line with that source is withheld." The tag and both readers' rights are bound in the fixture only. The two worlds are compared at the same public state and with the same resource outcome. T111, C-11.2-2 and the overview rows refer to the same rule. The mutant stays.

**4. The answer to a write (V-64).** D4 §19, replace "returns the operation's JSON plus the text rendering of §10.5" by:

> returns the operation's JSON and, when the result carries memory text, the text rendering of §10.5. An acknowledgement without memory text returns its JSON envelope.

C-19-1 takes the same words. The test uses one real acknowledgement and one deletion preview.

**5. Retry of a coordination write (RETRY-1).** `record_coordination` is not an operation of the recovery log (§14.1). D4 §6.2, at the end of "Result records", add:

> A write that is not in the recovery log and was committed after a restore's cut is gone with its binding and result. A retry is then a new request under current authorization and preconditions, and the restore's gap is reported where it applies, even if the log's head was proven.

RETRY-1 (c): "For a committed coordination write whose binding and result the cut kept, the retry returns the original outcome and identities, with no second effect. If the cut predates the write, the retry is a new request and the gap is reported. For a decided `delete_confirm`, return the original result record if it survives the cut. If it is missing, return the recorded terminal receipt with the original result identity marked 'missing since restore', without recomputing the result or repeating the write." RETRY-1 (e): "For the acknowledgement of a committed coordination write, make `account.before_commit` fail: the caller gets `release_unavailable`, no accounting entry for that answer is committed, the stored outcome and identities are unchanged, and a normal retry succeeds with no content charged. The test sees the failpoint fire, reads the bytes sent, and finds one durable write. `release.before_commit` and the spent allowance are exercised on the confirmation retry, which carries content." C-14.4-11 has the same oracle for entries decided in the recovery log, and RL-1 (l) stays; RETRY-1 (c) covers the coordination write, under the same principal and binding, with the gap read in a search or a history.

**6. The volume of the simulated year (T97).** No accepted text gives an arrival rate. The core's envelope is 100,000 live event revisions. T97 becomes:

> From an empty store, simulate twelve months with 100,000 new event revisions: 8,334 in each of months 1 to 4 and 8,333 in each of months 5 to 12, spread evenly. Each month apply the deletions and the corrections and redactions of profile §3.7 to that month's arrivals, rounded down, the latter two in turn. In month 7 add one burst of 1,000 deletions in a simulated hour, on other eligible revisions. Apply the profile's yearly rebuilds and its maintenance limits. At the end of each month no release record, processing record, ancestry edge or tombstone is gone without a request, and storage growth and the live inventory are reported. One known release record has no delivery right left; an ordinary processing commit follows more than 90 simulated days later, and the record is still there.

This is a test load, not a forecast, and it does not qualify the envelope.

**7. A span that has no vector yet (X27).** Replace "the unpublished span is found through the A delta" by:

> Before the new vector is published, the answer counts the span as waiting for embedding (§10.5) and names it when it falls among the names shown. A matching E1 query finds it through the E1 delta. A structural query reports the unextracted work as unevaluated. While a rebuild runs, the old set serves until the switch. If a query cannot be embedded because the lane is busy, similarity is reported as unevaluated with `worker_saturated`, the exact results stand and no absence is stated; when the lane is free, the old set answers.

> Parts that a rebuild has staged are not in any result.

X27's other parts stay. C-10.3-6 is credited with scoring published vectors only, with this note: "No unpublished A vector is visible to a query in this slice, so the branch of a vector in the A delta is not exercised." The duty of §10.3 step 4 to score such a vector stays.

**8. Language tags and copies.**
- V-10: "For F-MIX, assert the byte ranges and scripts [0,10) Hans, [10,21) Latn, [21,33) Hans, and that each span's tag and confidence are those of the pinned identifier on that run, `und` below 0.8. In a second case put the confidence on both sides of 0.8. A third case has two languages in one script." The mutant stays.
- TE-02: "Exercise every copy, projection, summary, rendering and export of the slice: search, overview, a checkpoint and its retrieval, later pages, retried results that carry content, and an archive round trip. Each keeps kind, status, interpretation state and attribution where they apply. A shorter form keeps the same marks. If no permitted form fits, the operation's own rule for paging, checkpoint priority or an envelope-only answer applies, and only omissions the reader may know of are counted." The surfaces named are examples; the archive's restore counts as one. The test uses a bound that fits and one that is just too small. At the first it asserts `recorded` and, separately, the interpretation label, each on a record that has it. At the second it asserts the operation's own rule.

**9. Looking up a coordination key (ENC-1 (h), X31 (i)).** Annex 6.32 and D4 §9.2 list coordination keys among what exact lookup covers. D4 §10.3 step 10 (R-44, D-205 B20) says that structural atoms do not reach coordination records. Both hold, because §10.2 item 2 has its own path for exact identifiers. D4 §9.2, after the table, add:

> Coordination keys are looked up through the exact identifiers of §10.2, not through a structural atom. A request that names a recorded key's identifier finds the coordination records under it. §7.1 is applied to the record and to the key before anything is resolved or shown. A record or key the reader may not read adds nothing to the result, the coverage or the reason for a missing absence statement. A readable record whose key is absent or unreadable is only counted among the unevaluated records, with no sign of the key or of a match, and no absence is stated over that part.

§10.3 step 10 and R-44 stay. ENC-1 (h) and X31 (i): "Submit the literal key ID through §10.2. Require an exact identifier hit on the expected eligible coordination revision, verify that its canonical `key_ref` equals the submitted ID, and compare the released protected field with the canonical field. Exclude a record with the same label under a different key." Every other fixture of ENC-1 (h) stays. In X31 (i) this witness is added to the existing assertions that the plan records `compiler_version` and resolves the path and the issue as exact identifiers. X16 and C-10.1-7: "A query with only a `key:` atom leaves readable coordination records unevaluated and states no absence over them." Under T148/T167: "Submit the same identifier in a world where the key is absent and in one where it is hidden, with the same eligible population and resource outcome. Require equal results, coverage, explanations, continuation offers and absence. Separately, keep a coordination record readable while its key is withheld: one aggregate count of unevaluated records, no sign of the key or of a match, and no absence over that part. Exercise an absent dependency at the boundary of the resolver, with the same readable input." The cases of an unavailable directory and a corrupt permission stay in DENY-1.

## Changes from draft 5

| Finding | Answer |
| --- | --- |
| F-A4-26 and -27 (point 1, the test instructions) | Taken, word for word. |
| Optional wording for §3.2 | Taken: the row is quoted whole. |

The five reviews passed points 2 to 9 and the contract text of point 1. The reviewer has not read draft 6: it differs from draft 5 only in the two test instructions, which are the reviewer's own sentences, and in the quoted row.

## Not settled here

- BK-3's nonlocal processor. The pilot binds local processors only; the core's T176 asks for the case.
- The migration contract, the readings under which 17 cases count, and the full-size runs.

## Effect

- **Product.** Point 1: a revocation from `upmsd` to its workers. Point 2: a question in `upms restore`. The other points should need tests only.
- **Safety.** Points 1 and 2 make the product stricter. A worker that hangs can now make a deletion or a correction answer "pending" after 2 s, with the restriction already in force.
- **Upstream.** None is narrowed. Point 1 follows core §14.2 as written, point 3 follows OV2 and D1 F-46.2, and point 9 follows annex 6.32 and D-205 B20.

## What would reopen it

A confirmation from workers that cannot be had within the barrier's target of 2 s; a line that shows a trace of a hidden source; an accepted arrival rate for the pilot.
