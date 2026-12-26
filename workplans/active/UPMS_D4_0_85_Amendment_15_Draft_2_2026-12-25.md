# D4 0.85 · Amendment 15, draft 2: the 60 seconds are a check before each use

25 December 2026 · Written by Claude (AI, Opus 5.6), the rule mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text. Codex's first review did not pass draft 1; it checks this draft, then you decide.

# For you

One vote. You have already decided the rule: a key, or a text opened with it, may be used for at most 60 seconds, checked before each use. This text says how. Yes adopts it for a later build and changes no running program today.

**Adopt the detailed text?** *Recommended: yes.*

**What it adds.** The program checks again before using stored notes or things made from them. Once a removal takes effect, new work cannot use the removed words.

**The price.**
- **Work that runs out of time** may be thrown away and retried. Saves, corrections, searches, indexing and recovery may take longer, stay unfinished or return less. While a correction or removal still waits to take effect, the old words can stay readable.
- **Very long notes** may never get into the search index. Search can then miss them and says that it is incomplete. In tests, two made-up 10 MiB files took 71 and 232 seconds.
- **Removals.** A step in progress may finish inside the program; its withdrawn result is thrown away. The program waits up to two seconds for its helpers to let go and for sends to end. If that fails, the removal stays in force and is reported as unconfirmed.
- **A computer pause** can let one checked step start or finish late. A saved change still counts. After a cut reply, retry the same request to be sure.
- **An answer finished in time** can still leave later if you may receive it and all removal checks permit it.
- **A stuck program** can retain old text, and the computer can copy it to disk.
- **Archives.** An archive's own two keys can last for that archive operation; notes opened in it cannot. A restore or upgrade may keep the service closed longer.

**Not known:** how often ordinary work needs a retry. An earlier test, without these checks, took about 22 seconds to remove words from a 10 MiB note.

**No or blank** keeps the current written safeguards and leaves the new rule unused. The running program has known gaps in meeting those safeguards.

# The texts, for the reviewer

SSDP 7.2.1 · one line of D3, D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). This text brings question 4 of the core's amendment (D-223) into use, and none of its other questions. No file is edited.

**"Old" and "New", or a row of a table:** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` | R11 item 1 (D3, decided in this vote) |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.6, 13.2, 15 and 24 (R-14) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | §§2.3, 8, 8.1, S-7, KMS-1, ENC-1, C-3.2-10, C-9.6-1a, C-9.6-5a, C-15-4, C-15-11; the new row T180 in §4.5 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | point 1, two places |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | “Key cache” |

**Scientific record: none material,** because these are rules for the use of keys and opened content; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE to D3 (core §14.2, question 4), for the largest texts.** §8.2 accepts a file of 10 MiB, and one long span is an index part of its own. Under the core's rule the part must be published within 60 s of the first key that made it. Report P2 has such parts that took longer (see "Limits"). The question for D3: **may work that ran out of time leave a durable, separately authorized part from which a new attempt goes on, and what authorizes it?** This amendment does not answer it and makes no exception.

## Text 1: the rule

Old (D4 §15, the last point):
> - KMS unavailable: new unwraps are denied, so new reads of affected payloads

New:
> - **Use of keys and opened content.** It limits use, not how long something stays in memory.
>   - **Attempt and deadline.** Before the first covered key request or creation, including through a wrapping key, set the attempt deadline at most 60 s ahead on a clock that also runs during suspension. The attempt has expired when the deadline is reached. Every opened copy and every uncommitted derivative, including a sealed intermediate, keeps the earliest deadline of the inputs that made it. Sealed bytes may wait within that deadline. On expiry abandon the work, drop its usable references before reacquiring, and discard its temporary output under the operation's cleanup rules. Begin again by independently reopening authorized stored inputs and rebuilding the output. Reverification or resealing of the expired output does not renew it. Independently reopening a previously published record follows that record's own authorization and lifetime rules.
>   - **What is covered.** Cover every key that protects stored memory or a stored derivative, including protected fields, registry values, stored plans and results, and every opened copy or derivative. Scope wrapping, log authentication, server credentials and control tokens, and archive signing alone do not time-limit those keys as stored-content keys. They confer no exemption on any covered key, input or output. Fresh caller input acquires the earliest covered deadline when combined with covered material. A copy delivered outside UPMS is beyond this clock. Only the archive content key and recovery private key may continue past expiry for their one archive operation.
>   - **Check.** One deadline and withdrawal rule serves all covered operations. Check before acquisition, each distinct local act, and each handoff or externally effective step. Check after every wait before accepting or using its result. Refuse if the attempt has expired or the clock cannot be read. A stop or suspension may delay the start or finish of one checked act. Check again before the next act. Workers, their children, maintenance, restore, upgrade and UPMS front ends check at their own boundaries. Drop expired cache entries at the first safe opportunity.
>   - **Withdrawal.** Bind every key and covered derivative to the authority snapshot, source identities and affected epochs of all its inputs, and make that binding part of each check, also at cache insertion and reuse, lease delivery and installation, answer completion and publication. Order each admission with the applicable barrier or purge cut. No stale input or dependent output may be newly used, cached, handed off, finished or published after that cut. Reopening surviving material takes current authority and a new snapshot. The withdrawal sets of this section and §13.2 stay, with stored results when their keys are withdrawn.
>   - **A restriction never waits.** A barrier or purge can close admission and commit without waiting for an opener, key-store call or reader. Work already handed to the host may finish its one admitted act; its withdrawn result is discarded. While that commit is unresolved, refuse affected acquisitions and refills. Release the old snapshot, open material and any lock needed by the committer before retry or wait. Lift this refusal on proved rollback; otherwise keep it until authoritative reconciliation identifies the exact commit. Retain a committed cut while any snapshot or outstanding reply can predate it. A barrier may make a new key in the same transaction for a result built independently from current authorized facts, with a deadline of its own. Any covered input to the result keeps its existing deadline. Expiry cannot turn an attempt into a void or undo a restriction that committed. The key-store-outage, result and fence rules stay.
>   - **Finished answer, retry and delivery.** A finished answer fixes all protected bytes, sizes, marks and dependencies for one release and passes the last covered check then. Later validation can refuse it or require a newly checked build. It cannot edit or reuse the old protected bytes. Check current rights, session and both fences through release; the clock no longer applies. A proved refusal before entry is `payload_unavailable{reason:key_deadline}`, retryable, with no terminal binding. Everything after that follows §§6.2, 14.2 and 14.4. Before running an authorized undecided step again, revalidate authority and preconditions, and keep the original confirmed target set or require confirmation again. Existing read, work and release limits still apply across retries. An unavailable input is reported under the operation's existing coverage rules.
> - KMS unavailable: new unwraps are denied, so new reads of affected payloads

The whole row R-14 of D4 §24 becomes:

> | R-14 | Core §14.2's 60 s are measured from attempt start, before the first covered key request or creation (§15). A background refresh is a new attempt that unwraps the key and decrypts anew. A KMS denial of fresh unwrap is separate from a committed barrier and from the allowed late start or finish of one checked act. Only a finished answer qualifies for later release under §15 and current release controls | The row limits use; absence from memory cannot be promised (core 6.34, Amendment 1) | None beyond §15 |

## Text 2: every other place points to §15

| Place | Old | New |
| --- | --- | --- |
| Annex 6.32, R11 item 1 (D3) | caches (§14.2: at most 60 s) | caches (used and dropped under the rule of §14.2) |
| D4 §9.6, index keys | cached unwrapped for at most 60 s, like a data key (§15) | cached unwrapped and used like a data key (§15) |
| D4 §9.6, A | **Every decrypted copy expires at most 60 s after the KMS unwrap of the key that decrypted it**, and so at most 60 s after its own decryption (core §14.2: "Plaintext and key caches ≤ 60 s TTL plus barrier invalidation before any new release"), however often it is used: access never extends its life, and a decryption that completes after its unwrap's deadline is discarded unused. A segment is used again after expiry only by unwrapping its key anew and decrypting it again, so after the KMS revokes a key no copy decrypted under it is used more than 60 s later. A response already assembled from a copy before its deadline is released under §13.2's ordinary rules; UPMS makes **no claim** that no such result is sent after a revocation (§24 reading R-14);  | **Every decrypted copy follows “Use of keys and opened content” (§15)**, however often it is used. A segment is used again after expiry only by unwrapping its key anew and decrypting it again.  |
| D4 §9.6, process memory | Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). | §15 limits the use of unwrapped keys and decrypted copies, not their presence in memory. |
| D4 §13.2 | invalidates cached eligibility, | invalidates cached eligibility, withdraws keys and what depends on them (§15), |
| D4 §15 | are cached unwrapped for at most 60 s from their unwrap like data keys, | are cached unwrapped and used like data keys, |
| D4 §15 | `upmsd` caches unwrapped keys for at most 60 s and drops them at any barrier on their unit (core §14.2). | `upmsd` caches unwrapped keys and drops them at any barrier on their unit (core §14.2). “Use of keys and opened content” below limits their use. |
| D4 §15, introspection | (kind, key identity, version, unwrap time; no key material) | (kind, key identity, version, unwrap time, deadline, boundary decisions and opaque identities; no key or protected bytes) |
| Amendment 4, point 1, row for §3.2 | held for at most the key-cache bound of 60 s and revoked at a barrier (§13.2) | used under §15 and revoked at a barrier (§13.2) |
| Amendment 4, point 1 | A lease ends with its use, and at the latest 60 s after the unwrap that authorized it; a worker that still holds the key or its plaintext then exits. | A worker lease ends at the earlier of its own limit and the attempt deadline (§15). At the first safe opportunity the worker drops the material or exits. Only the bound discard acknowledgement or confirmed exit clears the worker fence. |
| Profile 0.60, “Key cache” | At most 60 s, with barrier invalidation before any new release (core §14.2) | Used under D4 §15, with barrier invalidation before any new release (core §14.2) |

**Nothing changes in** D4 §3.2 (its row on the KMS is replaced by Amendment 4, above), §5.4 with Amendment 8, §§14 and 16 and the profile's row on swap: none sets a time for a key or an opened text. Amendment 3 ("Lost parts") and Amendment 9 (A15, W-41) fit as they are.

## Text 3: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 | `barrier.before_ack`, `segment.mid_publish` | `barrier.before_ack`, the use hooks `use.before_acquire` (before the first unwrap or creation), `use.after_check` (after the check before an act), `use.mid_act`, `use.after_open`, `use.before_handoff` and `use.before_next` (after a handoff, before the next use), the commit hooks `commit.before_send`, `commit.before_reply` and `commit.before_reconcile`, `segment.mid_publish` |
| S-7 | unwrapped keys live at most 60 s and are dropped at any barrier on their unit | unwrapped keys are used under D4 §15 and are dropped at any barrier on their unit |
| S-7 | hold a key past 60 s and across a barrier; | hold a key past its deadline and across a barrier; |
| KMS-1, mutant | Serving cached plaintext past 60 s; | Newly using cached plaintext after its deadline; |
| ENC-1 (e) | a refresh whose decryption is stalled 50 s after its unwrap and the KMS revoked 1 s after the unwrap; | with the application clock of T180, the request time taken before the unwrap and every fresh unwrap then denied, a refresh whose decryption completes just before the deadline and one just after it; |
| ENC-1 (e), oracle | every decrypted copy gone within 60 s of the unwrap that authorized it however often used, each later use | no new use of a decrypted copy from its deadline on, however often used, and the copy dropped at the first safe opportunity, each later use |
| ENC-1 (e), oracle | with the KMS revoked, no copy decrypted under the key is used more than 60 s after revocation, the stalled refresh's decryption completing after its unwrap's deadline is discarded, and one completing before it is used only until that deadline; | the refresh that completes after the deadline is discarded, and the one that completes before it is used only until the deadline; |
| ENC-1 (i), oracle | no cached copy of any derived key is ever older than 60 s from its unwrap (introspection) | no cached derived key is given out from its deadline on, and it is dropped at the first safe opportunity (introspection) |
| ENC-1 (l), oracle | (kind, key identity, version, unwrap time) and contains | (kind, key identity, version, unwrap time, deadline, boundary decisions, opaque identities) and contains |
| ENC-1, mutant | a copy used after its unwrap's deadline; | a copy used after its deadline; |
| §8 | \| RT14 \| T164, T165 \| | \| RT14 \| T164, T165 \|, and after it the new row \| T180 (core §15.1) \| T180 USE-60 \| |
| §8.1 | \| S-7, KMS-1, T13 (c), BK-1, BK-8, BK-11 \| | \| S-7, KMS-1, T13 (c), T180, BK-1, BK-8, BK-11 \| |
| C-3.2-10 | Worker-held data keys live at most 60 s | Worker-held keys are used under §15 |
| C-9.6-1a | Index key cached unwrapped ≤ 60 s from its unwrap | Index key used under §15 |
| C-9.6-5a | Each decrypted copy expires ≤ 60 s after the unwrap that authorized it; access never extends it; late decryptions discarded; no copy used more than 60 s after revocation; reuse needs a fresh unwrap | Each decrypted copy is used under §15; use never extends its deadline; late decryptions discarded; reuse needs a fresh unwrap |
| C-15-4 | Unwrapped-key cache ≤ 60 s, dropped at any barrier on the unit | Unwrapped keys used under §15, dropped at any barrier on the unit |
| C-15-11 | cached ≤ 60 s from unwrap, dropped from caches | used under §15, dropped from caches |

Evidence §4.5 adds:

> | T180 USE-60 | Core §§14.2, 15.1; D4 §§13.2, 14.2, 15 | Parts K1 to K11 below. The participating test processes, real workers among them, share an injected suspend-aware application clock that is independent of SQL time. Every hook is proved to have fired. Retained but unused material is observed separately from use, wire bytes, caches and durable effects | As stated with each part. A stopped process or an absent reply is no success | As stated with each part |

> | Part | What is done | Expected | Fault that it catches |
> | --- | --- | --- | --- |
> | K1 Waits | In a read, a save, a redaction and a worker step, hold in turn the database, the payload store and the key store, and let go before, at and after the deadline. Repeat with the clock unreadable | Before: the work goes on. At, after and unreadable: nothing is accepted, sent, cached or saved from that attempt | No check after a wait; expiry only after the deadline; an unreadable clock taken as in time; the deadline set after the unwrap |
> | K2 One late act | Stop the process past the deadline at `use.after_check`, and separately at `use.mid_act` | Late start and late finish are observed apart, one act each. The next check refuses | The next act runs without a check |
> | K3 Rebuild | Let an index part expire with sources unchanged and its sealed form verified. Rebuild it from reopened sources; repeat with one source removed before the retry. In a real offer, registry lookup and direct read, inspect the usable references at reacquisition | The expired part is never published. A part rebuilt in time is; no derivative of the removed source is. The old references are gone | Verification or resealing renews the part; a retry holds the first copy |
> | K4 Withdrawal | Use two inputs and a distinct output key. Withdraw one input at `use.after_open`, `use.before_handoff` and `use.before_next`. Acquire fresh and from the cache with a snapshot before the cut, both while the commit is unresolved and after the purge. Ask for a stored result after its source's barrier while its key still exists, and again after that key's purge. Reopen a surviving source | No new use, handoff, cache entry or publication after the cut. Neither request for the result shows the removed content. The surviving source opens with a new snapshot | Only one input bound; a refill from an old snapshot; only the result's own key looked at; a surviving source refused for ever |
> | K5 No waiting | Hold an opener at `use.after_check` and at `use.mid_act` while a deletion commits, with unrelated work beside it. Then, on separate copies: a proved rollback; a lost reply with an actual commit; a rollback whose position is used again | The commit and the unrelated work do not wait for the opener, and its result is discarded. Both fences are shown apart. After the rollback a retry with a new snapshot succeeds; after the lost reply the refusal stays until the exact commit is found | A restriction waits for an opener; the refusal outlives a rollback, or ends without proof; a position alone taken as proof |
> | K6 Result of a barrier | A long deletion with an independent result sealed in time; a changed preview that depends on an expired copy; a stall while the independent result is sealed | Restriction, durable outcome, fences and reply are each asserted. The expired copy enters no result. Expiry writes no `void` | A new key renews an expired input; expiry becomes a `void`; the reply stands for the restriction |
> | K7 Finished answer | Let the deadline pass after the answer is finished, with current authority. On separate copies withdraw the right, end the session, and leave each fence uncleared. Separately let it pass before the answer is finished | The first sends the same bytes. The others send nothing | The clock stops a finished answer; an unfinished one passes; it is changed after its last check; a fence is skipped |
> | K8 Commit | Let a save, a logged correction and a worker's publication expire at `commit.before_send`; separately pass the deadline at `commit.before_reply` and at `commit.before_reconcile`. Retry with authority, live and after a restore | No commit is sent after a refused check. A sent commit stands. At each cut the effects, bindings and decisions are counted, and the retry gives what §§6.2 and 14.4 say | No check before the commit; a second effect; a late commit reported as failed |
> | K9 Archive | After expiry use an archive's own key, and separately ordinary content opened in that archive. Repeat with an unreadable clock | The archive's key works in the first case. Covered content is refused in both | The exception spreads to ordinary content |
> | K10 Boundaries | Compare the boundaries that were exercised with an independent inventory of paths, with worker installation and publication, restore, upgrade and the front ends in it, and a positive control for each | None is missing | A path without a check |
> | K11 Attended | Really suspend the computer past the deadline while a read holds an opened text; separately stop only the process | The next check refuses in both cases | A clock that stands still during suspension |

The coverage named here is specified, not exercised. *Kept and shown:* nothing new.

## What the code does today

Found by search, not by a full reading.

- **Clock.** Keys, leases and copies use a clock that stands still during suspension, and the 60 s begin after the unwrap (`crypto.py`).
- **Withdrawal.** Cached keys are dropped inside the barrier's transaction, before its commit can be seen. Only the overview compares anything with that, and it compares the start of the read, not its snapshot. So an old snapshot can fill the cache again. The cache of decrypted segments already compares barrier epochs.
- **Use.** `lexical.py::open_copy` holds the first copy while it fetches a new key. Direct reads, search, coordination and the archive check use opened content after its last check. I found no check directly before a commit of the committer.
- **Long index parts.** `worker.py` fetches a new index key when the old one runs out, and goes on with the sealed output that it has. The rule ends this. A part for search by meaning is closed at 256 passages or a size limit, not by time.

## The read-through

- **With Amendment 13, Text S:** Text 1 sends every state after entry there and says nothing of its own about results. W-58's replay of a decided correction uses the recorded script and opens no text.
- **With Amendment 4:** both fences and their shared 2 s after the commit stay.
- **With drafts not yet decided.** What Amendment 11 (draft 6 replaces the recovery of draft 4) still opens or hands on has to be reconciled with §15 when it is decided. Amendment 14, drafts 2 and 3, shares the outage context of §15 and the pending and result rules of §14.2; its receipt exceptions need their own decision. No old text is shared. Amendment 16, drafts 1 and 2, counts opening and I/O in its 200 ms; that earlier budget still ends the build, and no key retry resets it.

## Limits: what is not proved

- No product test was run; Gate B's code was not read.
- **Long index parts, exact search** (report P2, made-up files of 10 MiB, a busy computer): a file of words with a small note, two passes in 33 s together; a file of `#1 ` only, 71 s; the largest body, one pass of 232 s. These are whole passes. The time from the first key to the publication was not measured apart; I expect it to be over 60 s in the last case. Such a text stays in the part that every search reads directly (§9.3) or reports as not evaluated.
- **Long index parts, search by meaning:** the time to embed one part is **not measured**. In P2 the first passage of a 10 MiB file came after 9 to 39 s, and no whole file was embedded. Parts can be closed earlier without a new rule; that is a choice of the implementation. It does not help where one step or one span alone needs too long.
- **Long single transactions.** A new key for a scope or an index wraps or hashes everything again in one transaction. Whether this fits into 60 s for a large scope is not measured.
- If admission cannot in fact be ordered without holding up a restriction, D3 must decide whether a stopped, admitted opening may start after the cut.
- **State of the earlier findings.** Ruled in §15: F-A12-01 (Check; K2), F-A12-02 (Attempt), F-B23-01 (Check; K1), F-B23-05 (the clock; K11), F-B35-01 (Withdrawal; K4), F-B35-02 (Attempt; K3). F-D3-51 is met by the annex line and Amendment 4. F-A12-04 has its separate proofs in T180, specified only. F-A12-03 needs nothing: this rule needs no restart. All stay open in the code.
- What would reopen it: a covered boundary that cannot check; a save of ordinary size that comes near 60 s; a key store on another machine.

## Where I differ from the reviewer's words

| Place | What differs | Why |
| --- | --- | --- |
| §15, first line | Mine: use, not presence in memory | The core says so |
| Attempt, Covered, Check | Each sentence on the deadline stands once, under "Attempt". Added from the core: the clock, "at most 60 s ahead", refusal when the clock cannot be read. Mine: expired "when the deadline is reached" | No repetition; a test at the deadline needs a side |
| Withdrawal | A shorter list of check points; the keys by pointer to §§15 and 13.2 | Both stand there |
| A restriction never waits | F-A15-05 and -03 together. "Refuse affected acquisitions" for "tentative mark". Left out: the bound on a wait and "unrelated work continues" | No mechanism named; existing limits apply, and K5 tests the second |
| Finished answer, retry | F-A15-07 by pointer to §§6.2, 14.2 and 14.4 except what they do not say. Added: `payload_unavailable{reason:key_deadline}` | Text S stands there; the present code uses this reason |
| R-14 | The background refresh is kept | The old row allowed it |
| T180 | The reviewer's cases as eleven parts, each with its fault; the names of the hooks | One failure points to one fault |
| For you | Shortened, with headings; the point on very long notes is mine | 350 words; a price that the review's page did not have |

## Change map: draft 1 to draft 2

The review's SERIOUS CHALLENGE (renewal by sealing, and the mark that waits, against D-223) is answered by taking both out.

| Finding | Where |
| --- | --- |
| F-A15-01 | §15, Attempt; §9.6 A; K3; "Sealed again" is gone; the new challenge to D3 |
| -02 | §15, What is covered; K9 |
| -03 | §15, A restriction never waits; K6; the promise on deletions is gone |
| -04 | §15, Withdrawal; §13.2; K4 |
| -05 | §15, A restriction never waits; K5; the mark that waits is gone |
| -06 | §15, Check and Finished answer; the one operation, the count of places and the estimate are gone |
| -07 | §15, Finished answer; Amendment 4, point 1; K8 |
| -08 | §9.6 A; R-14; introspection; S-7, KMS-1, ENC-1, the C rows, §8 |
| -09 | §2.3; T180; ENC-1 (e) |
| -10 | For you |
| -11 | The read-through |

## Lineage

The owner records and the older reviews are listed with their hashes in draft 1.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_15_Draft_1_2026-12-25.md` | `dd28e3732fad85d170ddee4bd4465f7fad99486fbeb1a79c4b12ce019af7ca9d` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_1_2026-12-25.md` | `f0b6be0eff1299a3a9f043d583e56982505295d56c9fde910737bb469731cb06` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Increment_16c_Boost_P2_Report_2026-12-24.md` | `dc228ea9aa15fe52a6e36bbeda1513d82be3acb82fa2791139459671b4f5ace6` |
| `UPMS_Increment_16c_Boost_P17_Report_2026-12-25.md` | `d6835c76c7e21b36e9107199d5c3844c6a6734eb7b85e600652e44187baf84a2` |
