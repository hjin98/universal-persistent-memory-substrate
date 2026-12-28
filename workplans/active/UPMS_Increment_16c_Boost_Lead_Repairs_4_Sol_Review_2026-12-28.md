# UPMS increment 16c · B84 · Small edits of the lead since review B83 · 28 December 2026

Reviewer: Sol (OpenAI), another model family than the author of the edits (Claude, the lead). Subject: the working copy of 28 December, 09:15; three difference files (source, restore, tests). The review follows as it was given. No acceptance.

**Answers of the lead (Claude).** -01, -02, -04, -06 and -07 accepted, also -08 and -09: repaired in piece P113. -03 is not accepted as a must: Amendment 2 of D4 0.86 (point on §9.5) asks for two failed openings in this rebuild and another text of the scope that can be read at the check that decides; the case meets it, and the span stays in the delta and is reported. -05 is kept as a limit: every digest is checked at validation; the second check covers damage after it; the load goes into a stage in state `loading`, which is never served, and the refusal ends the restore. The reviewer can object in P113.

---

| # | Question | Judgment |
|---|---|---|
| 1 | Analyzer versions, damaged parts, delta limits and multiple scopes | does not hold |
| 2 | Rebuild sampling and failure causes | does not hold |
| 3 | Continuations after a cut | does not hold |
| 4 | Shared file positions and primary removal | holds |
| 5 | Checked backup streams and repeated restore answers | does not hold |
| 6 | The two removed conditions | does not hold |
| 7 | Changed tests and faults they detect | does not hold |

## Findings

### F-B84-01 · must · Medium · A failed delta can blame a fully evaluated old part

> “A segment of another version alone makes no gap.”  
> `workplans/active/UPMS_D4_0_86_Amendment_2_Draft_5_2026-12-27.md:449`

In scope A, put span `a` in a current part, `b` only in an old part, and `c` in neither. Read `b` successfully from canonical text and lose `c` to an I/O error. `src/upms/index.py:929` correctly leaves just `b` in the old part’s accounting, but line 936 copies the **whole delta’s** `unevaluated` status onto it. `src/upms/search.py:758` and `:794` then publish an `analyzer_version` gap with one part and zero skipped spans. The same false attribution occurs when the work cap stops the delta after `b`. Both original and rendering evaluation use this code.

I reproduced the coverage assignment in a short probe and traced the false report through the caller. The real gap still blocks absence. Scope B’s coverage cannot clear scope A’s delta or damaged current part. E2 reports uncovered spans in its own delta at `src/upms/e2.py:280`. The vector route reports old-only coverage and failed query embedding separately at `src/upms/search.py:1732` and `:1805`. Ordinary waiting vectors retain the explicit D4 §10.4 exception.

**Smallest repair.** Derive each incompatible part’s status from its own unresolved spans, or report the gap once under the delta. Preserve the delta’s actual stop or failure reason.

### F-B84-02 · must · Medium · The same readable peer can pass or fail by chance

> “A span whose text failed to open twice in this rebuild does not hold back the switch if another text of the same scope can be read at the check that decides it.”  
> `workplans/active/UPMS_D4_0_86_Amendment_2_Draft_5_2026-12-27.md:399`

One failed object-store shard makes four staged revisions unreadable. A fifth staged revision in another shard of the same scope still opens. Put that revision first in the old catalog order. The old check succeeds. The shuffled check at `src/upms/index_jobs.py:1387`–`:1403` fails whenever it draws that revision fifth. That affects both ordinary rebuild publication at `:1467` and rotation’s peer check at `:1424`.

I reproduced the helper result across all 120 orders of five synthetic revisions. It passed 96 and failed 24. I traced the callers by reading.

**Smallest repair.** Treat four misses as an inconclusive check. Retain progress through distinct eligible peers and continue the bounded check on the next attempt, or use an independently established same-scope read. Preserve the four-read limit per attempt.

### F-B84-03 · must · Medium · A dependency outage is recorded as an isolated text failure

> “With every payload shut neither does, and both complete without a gap afterwards.”  
> `workplans/active/UPMS_D4_0_86_Amendment_2_Draft_5_2026-12-27.md:417`

A steady outage blocks the immediate switch when every staged read fails. The resulting retry entries still say `isolated=true`. `src/upms/index_jobs.py:1526` records them without passing the peer-check result, and `:1690`–`:1692` sets the flag from the operation and the failure code alone. Two attempts during the same outage supply the history that `:1471` and `:585` later treat as persistent. During an intermittent recovery, one successful peer read followed by another failure opening the affected texts can let that history qualify for the switch. Ordinary rebuild and rotation both consume it. `_readable_stage` also reduces all caught `UpmsError` and `OSError` cases to failed samples, and `_unreadable_at_switch` at `:1408`–`:1411` treats any `payload_unavailable` or `OSError` as an unreadable hole.

Reasoned from the retry write and both publication paths. The ordering probe did not exercise the database or publication.

**Smallest repair.** Keep the original failure cause and qualify an isolated failure only when the check establishes it. Keep dependency failures and inconclusive peer samples out of the persistent-hole count.

### F-B84-04 · must · Medium · Shorter retrieval can look like a changed context

> “For the same pending page, use one generic incomplete refusal for any projection cap that prevents safe delivery.”  
> `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md:667`

A cut hub gives a `get_context` token after two of three retrieval hits. The retry sees the same hub and the same records, but the retrieval budget finds only the first two hits. At `src/upms/overview.py:1212` the offset still fits. At `:1235`–`:1238` the shorter hit list changes the combined fingerprint and the caller gets `context_projection_changed`. If retrieval finds only one hit, the stale-hub branch returns `incomplete`. With a current hub, that same short-hit branch reports a change. The code computes the retrieval budget signal at `:1217` and ignores it in both decisions.

I reproduced both branches of the extracted packing code. I traced the callers by reading. L0 and L1 overview, context hub pages, and source walks share the hub comparison. Coordination `expand` also uses that comparison for its source walk. A proved hub change can still be reported within the cap. The counterexample exposes no record identity, but its refusal can signal extra work even when the readable projection is identical. I found no direct disclosure from a hidden-only change with a completed build.

**Smallest repair.** Compare the hub and hit fingerprints separately. Give the generic incomplete answer when a capped retrieval cannot establish its comparison. Bind a within-window hit continuation only to a hit set the next call can reproduce.

### F-B84-05 · must · High · A dump can commit before its digest is checked

> “Decrypt with the recovery private key … and check each part’s digest.”  
> “Load the database part, the payloads and the keys into a fresh instance.”  
> `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md:922`–`:923`

The one-stream change closes B83’s two-read gap. It still sends the bytes to `pg_restore` and waits for the child before `checked_part` checks the digest. A post-validation change that PostgreSQL accepts can therefore commit in the destination before UPMS refuses it. This applies to ordinary restore and private source staging through `src/upms/restore.py:243`, ordinary test restore through `src/upms/archive.py:1382`, and the anchor through `src/upms/archive.py:1419`–`:1424`. `--single-transaction` does not let the parent roll back after the child commits.

I reproduced the order with a stand-in child and in-memory streams. The child completed with the damaged bytes before the caller received `digest_mismatch`. I did not run PostgreSQL or observe a damaged stage enter service.

**Smallest repair.** Load from a private, seekable copy built and verified from that one source read, or keep the load transaction open until the digest is accepted. Require membership in the manifest before opening or streaming a part.

### F-B84-06 · must · Medium · An early retry fault loses the proved refusal of the child request

> “A decided-result delivery refusal instead carries `result_available:false`, the authorized request ID and the independently proved outcome when disclosable.”  
> `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md:880`

A restore resolution commits and its reissued request gets a stored `void` before there is a child log entry. On retry, let the database lookup at `src/upms/restore.py:1714` suffer a transient connection failure. That lookup is outside the child’s `_reply_errors`. The recovery connection at `:1549` can see the committed resolution and the unlogged child. The `entry is None` path at `:1554` calls the fence helper and re-raises the original error without reporting the child’s proved outcome. The helper at `:1657`–`:1670` can find the child row but only checks its fence.

Reasoned from the retry and recovery paths. When the lookup succeeds, `open_result` at `:1719` returns the original stored refusal. A key-access failure inside its wrapper still gets the child’s request ID and `void` from `src/upms/logged.py:553`–`:566`. A repeated target with a fresh request ID returns the first disposition. An unsubmitted deletion confirmation can receive a fresh preview, and a delivery block is retryable.

**Smallest repair.** On the recovery connection, establish the authorized unlogged child binding from its row and route the failure through the same child reply proof used at `:1718`.

### F-B84-07 · must · Medium · The history condition still distinguishes a frame failure

> “A zero `max_content` is a delivery choice, not a terminal state.”  
> `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md:1330`

A direct caller asks for full history of a 5 MiB text imported from a file, with a finite `max_content` well above the token estimate. The two rendered copies of that revision exceed the 8 MiB frame. `src/upms/history.py:182` correctly offers pageable `expand`. At `:201`, the first and pending estimates can both fall below the limit and the supplied bound can fall below `NO_LIMIT`. The other offered call then restarts **full** history. Following it still cannot send the row. The former `calls` condition gave the usable `index` restart alongside `expand`. The existing oversized-history witness at `tests/test_p82.py:99` uses the unbounded entry and therefore does not distinguish the change.

Reasoned from the public argument bound, the frame fit, and the offered calls. **Smallest repair.** Keep the index restart whenever the current row fails the frame check and pageable expansion is offered.

The `restore_coverage.py:63` removal holds for records produced by the supported writers. Non-event rows lack a companion `direct_entry` event, and renderings with companion events use `author_rendering` and carry a `renders` edge. The null-safe channel test and the input-reference checks keep their warnings. I found no supported record made exempt by removing the kind condition.

### F-B84-08 · limit · Low · An intact dump’s load failure still lacks a clear cause

> “A load that fails although the copy is whole names the part without a cause.”  
> `workplans/active/UPMS_Increment_16c_Boost_Lead_Repairs_3_Gemini_Review_2026-12-28.md:14`

An intact dump can fail because its destination table is absent. The ordinary restore at `src/upms/restore.py:244` reports `verification_failed` and the part. The ordinary test restore at `src/upms/archive.py:1383` adds `detail=pg_dump`. The anchor at `:1425`–`:1428` can issue the bare part refusal on early close. All three refuse the load, and none establishes source damage. I found no evidence that a valid dump produced by this checkout is inherently incompatible with stdin. Actual PostgreSQL acceptance of the streamed archive formats remains unverified here.

Reasoned from the code and the destination-failure witness in `tests/test_restore.py:787`. **Smallest repair.** Give all three paths a common load-failure diagnosis after the stream proves intact. Preserve the distinct source read and digest failures.

### F-B84-09 · limit · Medium · Several changed witnesses accept the wrong branch

- `tests/test_bulk_delay_db.py:334` replaces the real restricted-record case with a stub of `_remains`. A wrong visibility decision in that helper can now pass the key-only witness. Keep the real embargo case alongside the new stubbed check. The rule under test is “in at least one scope that it touches, it removes every live event, checkpoint, rendering and coordination record that the requester can read there, and there is at least one.” D4 §12.6, `:742`.
- `tests/test_hidden_changes.py:919` labels a case “the notice alone,” but `:923` checks only whether a page exists. At the widened bound, a returned row passes. Measure the notice and first-row boundaries, then assert that the notice is present and the row list is empty.
- `tests/test_p92.py:288` adds session coverage and drops the explicitly scheduled scope-plan fixture. There is no state assertion on either replacement. Keep one explicitly scheduled deletion alongside the two channel cases. The reply requirement is “Key offers and `deletion_status` carry the line too, in data and text, also when delivered again.” Amendment 7 point 8, `:237`.
- `tests/test_index_rebuild_db.py:1688` accepts any success in 20 tries. A helper that always tries a fifth revision passes both assertions. Inject the order and count the actual reads. `tests/test_hidden_changes.py:696` checks a hub-token change and can pass with the broken hit-token branches in F-B84-04. Add a hit-bearing continuation and a capped replay with unchanged records.

These test findings are by reading. One changed source line with a direct fault-detecting assertion is `src/upms/index.py:929`. Removing its filter makes `tests/test_index.py:892` see the false old-part gap in that fixture. A change the inspected reply oracle can miss is `src/upms/restore.py:1719`. Reverting to `open_outcome` supplies a field that `_reply_errors` subsequently recomputes, leaving the assertions in `tests/test_restore.py:1372`–`:1381` satisfied.

## Primary removal

D4 §12.6 says, “`purged_live` requires evidence for every live surface on every enabled node” (`:746`). The changed primary path supplies its part of that proof. `src/upms/objectstore.py:94` opens a new file description for every listing of the shared roots. Staging is synced and listed again after removal (`:580`–`:593`). Committed objects and publication temporaries are removed and checked again through a privately opened shard (`:631`–`:670`). `src/upms/purge.py:425` completes primary removal before clearing the batch and recording surface completion.

I scanned all of `src` for descriptor listings, offset-based I/O, file duplication and inheritance, locking, threads and forks. I traced the candidates through their callers. The log and archive seek paths open per call, the in-place log write is serialized, and the inherited backup lock descriptors hold an acquired lock for the child’s lifetime. The Gate B helper’s shared pins are used through a serialized, single-owner launch channel for the listings I traced. I found no second instance of the shared directory-offset fault. This was a static check of those callers.

**Verdict: NO-PASS.**

## Review record

- **Material findings.** F-B84-01 through F-B84-09 include the results of my tools. No agents were launched. I read `AGENTS.md`, the three `scratch` diffs within the requested exclusions, the CM, B83 and P111 reports, relevant portions of the named authority, and the cited source and test files. I also traced the surrounding code for authorization, delivery, indexing, restore, purge, and descriptor ownership. I made no repository edits.
- **Realized results and null envelope.** I ran two short, single-process Python probes using extracted source and stand-ins. One exercised staged read order and dump verification order. The other exercised coverage assignment and context fingerprint decisions. An initial `python` invocation failed before running a probe and was retried with `python3`. I ran no test modules or suites, PostgreSQL, services, owner tools, or network calls. I left out the named reference files, `test_p86.py`, `test_p96.py`, T111 witnesses, mirror-hang timing, and waiting-index scheduling. The probes establish the reported branch behavior. Live publication, file-system races, and end-to-end restore and delivery remain outside that evidence.
- **Variants and lineage.** I compared the supplied before and after hunks by reading. Against the after source, I exercised 120 staged orderings, two dump inputs, three context-hit results, and one coverage layout. The orderings exhaust the five-revision fixture. The other inputs distinguish intact from damaged bytes, unchanged hits from capped prefixes, and current coverage from the delta. I made no candidate changes or selection after seeing results.
- **Accepted authority and recorded tensions.** I searched the named amendments, the relevant D1, D2, D3 and D4 clauses, evidence rows, local ratification records, prior reviews and semantic history by clause and finding ID. Amendment 8 point 1 supplies the accepted repair for the T145 conflict F-B79-01. Amendment 7 point 8 and Amendment 8 point 2 supply the restore-gap wording. Amendment 1 still records the open tension between an unfinished fence and an unreadable original log on reissue. I found no new **SERIOUS CHALLENGE** to the governing text. I used the authority supplied in the brief where the ratification record was absent from the disposable copy. I could not independently rebind D-242, D-244 through D-250, or D-208 to their branch records from this folder.