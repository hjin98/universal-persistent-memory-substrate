# D4 0.85 · Amendment 15, draft 1: the 60 seconds are a check before each use

25 December 2026 · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified, not built.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

One vote. You have already decided the rule: a key, or a text opened with it, may be used for at most 60 seconds, checked before each use. The detailed text brings it into use. Yes accepts the text, not code.

Your notes are stored locked. To use one, the program fetches its key and opens the text in memory.

**Adopt the detailed text?** *Recommended: yes.*

**What it adds.** All opening goes through one place in the program. It checks the clock and your removals before it opens a text, and again before it passes the result on. If it is too late, or the text is removed, the result is thrown away and the work begins again.

**The price.**
- **Slow work is lost.** Saving a note, correcting it or removing words from it can fail every time if it needs more than 60 seconds. Until it succeeds, a new note is not saved, and the old words stay readable. A correction or removal can stay "pending" without an end. The slowest measured case took 22 seconds. Deleting a whole note is never refused because of the clock.
- **After a deletion** is confirmed, a step already running inside the program may still finish with the old text. Its result is not shown or saved. Other reads may begin again, or fail.
- **One step can come late** if the computer stops at the wrong moment. What it saved stays saved.
- **A finished answer** can still be sent after 60 seconds if your current permissions and removals allow it.
- **Memory is not wiped.** A hanging program can keep an old text without limit, and the computer can write it to its disk.
- **The keys of an archive** may be used until that archive operation ends.

**Not measured:** how much slower reads become, and how often work is thrown away.

**No or blank.** Your rule stays unused. Today an old text can be used after a long wait in some places, the clock stands still during sleep, and a slow read can fetch the key of a deleted note again.

# The texts, for the reviewer

SSDP 7.2.1 · one line of D3, D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). This text brings question 4 of the core's amendment (D-223) into use, and none of its other questions. With a yes, the core's serious challenge to D4 §9.6, R-14 and Amendment 4 is answered in the texts; the code does not meet them yet. No file is edited.

**"Old" and "New", or a row of a table:** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` | R11 item 1 (D3, decided in this vote) |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.6, 13.2, 15 and 24 (R-14) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | §2.3, S-7, ENC-1, §8.1, C-3.2-10, C-9.6-1a, C-9.6-5a, C-15-4, C-15-11; the new row T180 in §4.5 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | point 1, two places |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | “Key cache” |

**Scientific record: none material,** because these are rules for the use of keys and opened content; no meaning of D1 or method of D2 changes.

## Text 1: the rule

Old (D4 §15, the last point):
> - KMS unavailable: new unwraps are denied, so new reads of affected payloads

New:
> - **Use of keys and opened content.** This carries out the 60 s rule of core §14.2. It limits use. It does not say how long something stays in memory.
>   - *Covered:* the data keys of units and the index, segment and hub keys; every text, field or vector opened with them; and all that is made from these, until it is part of a finished answer. This holds in `upmsd`, the workers and their child processes, and also in maintenance, restore and upgrade.
>   - *Not covered:* an archive's content key and the recovery private key, for that one archive operation; what a hung process still holds and does not use; the copy that an outside recipient has; text that a caller has just sent; and the scope keys, the log key, the server key and the archive signing key, for which no text sets a time.
>   - *Attempt.* Work first sets its deadline, at most 60 s ahead, on a clock that also runs while the computer sleeps. Only then does it ask for its first key or make one. A cached key or copy keeps the deadline of the attempt that fetched it. The deadline of an attempt is the earliest among all that it uses, and all that it makes keeps it. More time comes only from a new attempt. It first lets go of all that the old one opened, and then opens the stored form again under current rights. It may fetch a key anew when a cached one has little time left.
>   - *Check.* It refuses when the deadline is reached, when the clock cannot be read, when a key in use is withdrawn for this read (below) or, in a worker, when the lease is revoked. It stands directly before each use, and after every wait. A **use** is one step without a wait that opens content, works on it, or passes it on: to a finished answer, to another process, or into a commit. A wait is any call to the database, a file, the key store or another process.
>   - *One operation.* Code opens, seals and hashes with a key only through one operation. It receives the sealed bytes and wrapped keys, which are read before, and a function that makes the wanted fields from the opened content without a wait. It gets the keys, checks, opens, lets the keys go, makes the fields, lets the opened content go, checks again, and hands out the fields with their deadline. If a check refuses, it hands out and keeps nothing.
>   - *Sealed again.* What an attempt has sealed may wait in its sealed form. After the deadline a new attempt may go on with it or commit it only when it has fetched the key again, verified the sealed form with it, and found that no source was withdrawn since.
>   - *Withdrawal.* A barrier withdraws the keys that this section names for it. A purge step withdraws each key whose wrapped form it removes. As its last step before its commit, it marks these keys and drops them and the copies opened with them from every cache in `upmsd`. From then on such a key or copy is refused to every read whose snapshot does not contain that commit, for use and for entry into a cache. The mark cannot fall between the check and the opening that follows it: it comes before the check, which then refuses, or after the opening, and then the second check refuses what was opened. A refused read waits, with nothing open, until that commit has ended, and then takes a new snapshot. If the commit fails, the mark is taken back; if its outcome is unknown, the mark stays until the outcome is read. Leases of workers follow §13.2.
>   - *Finished answer.* An answer is finished when its content, sizes and marks are fixed and the check has then passed. After that, neither the clock nor a later withdrawal of a key stops it. Current rights, the session and its release right (§13.2) still do. It serves this one release. It is not changed, not cached, and no source for anything else.
>   - *Commit.* The check stands directly before the commit is sent; for the committer, inside its commit lock. If it refuses, the transaction is rolled back. A commit that was sent may finish late, and then it stands. In §14.2 an expired attempt is no failed precondition: no `void` is written, and step 3 runs again as a new attempt for the same entry. A barrier makes the key of its own result last. If the check refuses that key, it makes a new one and seals the result again. So the clock never refuses a removal that publishes no new text.
>   - *After a refusal,* work begins again as often as its operation already allows, within the time that the operation already has. If it does not succeed, the caller gets `payload_unavailable{reason:key_deadline}`, or after a withdrawal the refusal that this release or change already has. Neither is a terminal result (§6.2).
> - KMS unavailable: new unwraps are denied, so new reads of affected payloads

Old (D4 §24):
> | R-14 | Core §14.2's "≤ 60 s TTL" applies to each decrypted copy from the KMS unwrap of the key that decrypted it, and so also from its decryption; a background refresh that unwraps the key from the KMS again and decrypts anew starts a new copy, so a frequently used segment stays available while the KMS still authorizes it; the 60 s bound applies to the use of copies, not to the release of responses already assembled from them | The row's purpose is that revocation (barriers, the KMS) takes effect within 60 s; a refresh needs a fresh unwrap | If the reviewer reads the row as forbidding any continuous plaintext presence, background refresh is removed and expired segments are decrypted on demand only (§9.6), with the latency cost reported |

New:
> | R-14 | Core §14.2's 60 s are a check before each use (core 6.34, Amendment 1). They count from the deadline that an attempt sets before it asks for its first key, and they bind every key, opened copy and thing made from it alike (§15). A background refresh is a new attempt that asks for the key again and decrypts anew, so a frequently used segment stays available while the KMS still authorizes it. An answer finished in time may still be released | The purpose is that a withdrawn key stops being used within 60 s, except for the one act that a stop of the computer can delay. Absence from memory cannot be promised | If a covered use is found outside the one operation of §15, it is refused until it goes through it |

## Text 2: the places that said "at most 60 s"

| Place | Old | New |
| --- | --- | --- |
| Annex 6.32, R11 item 1 | caches (§14.2: at most 60 s) | caches (used and dropped under the rule of §14.2) |
| D4 §9.6, index keys | cached unwrapped for at most 60 s, like a data key (§15) | cached unwrapped and used like a data key (§15) |
| D4 §9.6, A | **Every decrypted copy expires at most 60 s after the KMS unwrap of the key that decrypted it**, and so at most 60 s after its own decryption (core §14.2: "Plaintext and key caches ≤ 60 s TTL plus barrier invalidation before any new release"), however often it is used: access never extends its life, and a decryption that completes after its unwrap's deadline is discarded unused. | **Every decrypted copy is used only until the deadline of the key that opened it (§15)**, however often it is used: use never extends it, and a decryption that completes after the deadline is discarded unused. |
| D4 §9.6, A | so after the KMS revokes a key no copy decrypted under it is used more than 60 s later. | so after the KMS revokes a key no use of a copy decrypted under it is let through more than 60 s later (§15). |
| D4 §9.6, process memory | Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). | Unwrapped keys and decrypted copies are used only under the check of §15, and expired ones are dropped at the first safe opportunity. How long memory still holds them is not limited. |
| D4 §13.2 | invalidates cached eligibility, | invalidates cached eligibility, marks the keys that it withdraws (§15), |
| D4 §15 | are cached unwrapped for at most 60 s from their unwrap like data keys, | are cached unwrapped and used like data keys, |
| D4 §15 | `upmsd` caches unwrapped keys for at most 60 s and drops them at any barrier on their unit (core §14.2). | `upmsd` caches unwrapped keys and drops them at any barrier on their unit (core §14.2). “Use of keys and opened content” below limits their use. |
| Amendment 4, point 1, the row for §3.2 | held for at most the key-cache bound of 60 s and revoked at a barrier (§13.2) | used only under the check of §15 and revoked at a barrier (§13.2) |
| Amendment 4, point 1 | A lease ends with its use, and at the latest 60 s after the unwrap that authorized it; a worker that still holds the key or its plaintext then exits. | A lease ends with its use, and at the latest at the deadline of the attempt that fetched its key (§15). At the first safe opportunity after that the worker drops the key and what was opened with it, or exits. A request to stop a worker clears no fence. |
| Profile 0.60, “Key cache” | At most 60 s, with barrier invalidation before any new release (core §14.2) | Used for at most 60 s, checked before each use (D4 §15), with barrier invalidation before any new release (core §14.2) |

**Places that the core names and that already fit:**

| Place | Why nothing changes |
| --- | --- |
| D4 §3.2 | Its row on the KMS is replaced by Amendment 4, point 1, which is changed above |
| D4 §5.4, with Amendment 8 | It keeps a worker's keys fenced until the discard is acknowledged or the exit is confirmed. Text 1 covers what an upgrade opens |
| D4 §14 | It sets no time for a key. The archive's own keys and the case of §14.2, step 3, stand in Text 1 |
| D4 §16 and §16.1 | The time limits there are those of an operation, and they go on during a new attempt. The check of the computer already reports swap and hibernation |
| Profile 0.60, swap | It already says that memory can be written to the disk |
| Amendment 3, "Lost parts"; Amendment 9, A15 and W-41 | A deadline that interrupts a rewrite keeps the part. A worker may still end itself, and its work goes on |

## Text 3: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 | `barrier.before_ack`, `segment.mid_publish` | `barrier.after_mark` (holds a withdrawal between its mark and its commit, D4 §15), `barrier.before_ack`, `use.after_check`, `use.after_open` and `use.after_fields` (hold the one operation of D4 §15 between its first check and the opening, after the opening, and after it has handed out the fields), `segment.mid_publish` |
| S-7 | unwrapped keys live at most 60 s and are dropped at any barrier on their unit | unwrapped keys are used only under the check of D4 §15 and are dropped at any barrier on their unit; only the one operation of D4 §15, and the archive's own keys, open anything |
| S-7 | inspect the production build's interfaces and symbols for the introspection | inspect the production build's interfaces and symbols for the introspection; list every call that unwraps a key or decrypts, and the clock that the build reads |
| S-7, mutants | a key cache without the barrier drop; | a key cache without the barrier drop; a decryption outside the operation; a clock that stands still during sleep; |
| ENC-1 (e) | every decrypted copy gone within 60 s of the unwrap that authorized it however often used, each later use | no use of a decrypted copy let through later than 60 s after its key was asked for, however often used, and the expired copy gone from the cache at the first safe opportunity; each later use |
| ENC-1 (i) | no cached copy of any derived key is ever older than 60 s from its unwrap (introspection) | no cached derived key is given out later than 60 s after it was asked for, and with the process running it leaves the cache at the first safe opportunity (introspection) |
| §8.1, “§15 keys” | \| S-7, KMS-1, T13 (c), BK-1, BK-8, BK-11 \| | \| S-7, KMS-1, T13 (c), T180, BK-1, BK-8, BK-11 \| |
| C-3.2-10 | Worker-held data keys live at most 60 s | Worker-held keys are used only until their deadline (D4 §15; also T180) |
| C-9.6-1a | Index key cached unwrapped ≤ 60 s from its unwrap | Index key used only under the check of D4 §15 |
| C-9.6-5a | Each decrypted copy expires ≤ 60 s after the unwrap that authorized it; | Each decrypted copy is used only until the deadline of its key (D4 §15; also T180); |
| C-15-4 | Unwrapped-key cache ≤ 60 s, dropped at any barrier on the unit | Unwrapped keys used only under the check of D4 §15, dropped at any barrier on the unit (also T180) |
| C-15-11 | cached ≤ 60 s from unwrap, dropped from caches | used only under the check of D4 §15, dropped from caches |

Evidence §4.5 adds:

> | T180 USE-60 | Core §14.2; D4 §15, §13.2, §14.2, R-14 | **With a test clock that the operation reads.** (a) *Waits.* Hold in turn the database, the payload store and the key store past the deadline, in a read, a save, a redaction and a worker step that each hold a key or opened content; then let go. (b) *The single act.* Stop the process at `use.after_check` until the deadline has passed, then continue it; separately stop it just before a checked commit is sent, continue it, cut the reply and send the same request again. (c) *Withdrawal.* For a unit key, a hub key, an index key, a segment key, a registry key and a stored result: start a deletion (for the stored result, the purge step that removes its key) while the operation is held at `use.after_check`, at `use.after_open` and at `use.after_fields`. (d) *Late refill.* Hold a deletion at `barrier.after_mark`, start a read whose snapshot still sees the old rows, then let the commit go on. Separately take the snapshot first, commit the deletion, finish the purge, and only then let the read fetch its key. Separately make the marked commit fail. (e) *Finished answer.* Hold a finished answer at `release.after_assemble_before_commit` past the deadline with its key revoked at the KMS; release it on separate copies with nothing else changed, with the read right withdrawn, with the serving session lost, and after a barrier on an item. Separately let the deadline pass before the last check. (f) *Begin again.* Let the first opening of an offer, a registry lookup, a hub excerpt and a direct read expire; at the second request for the key, look for what the first one made, through weak references (the function of the test makes an object that can carry one), and for its key in the introspection. (g) *Every path.* Record the paths that call the operation. For each let the last check find the deadline passed, once. (h) *Logged change.* Let the attempt of a correction with new text expire in step 3 of §14.2; separately let the transaction of a deletion last longer than the deadline. (i) *Exceptions and clock.* Let an archive check last past the deadline while one text that it opened is held; make the clock unreadable. (j) *Sealed again.* Build an index part across two attempts; repeat with a source deleted between them. **Attended, once for each version put into use:** let the computer sleep past the deadline while a read holds an opened text | (a) The next check refuses. Nothing is sent, saved or cached from that attempt, and the new attempt asks for its key again. (b) That one act is done late, and the test reports it apart; the next check refuses. The late commit stands, and the same request gives its recorded outcome with one effect in all. (c) At the first hold the mark waits until the opening is over; no opening begins after the mark. In all three cases nothing made from the withdrawn content is handed out, finished, committed or cached. The deletion is confirmed, and both fences of §13.2 are shown clear. (d) The read is refused, waits with nothing open, and its new snapshot no longer has the record. After each order no cache holds the key. After the failed commit the same read succeeds. (e) The first copy sends the same bytes; the other three send nothing. An answer not finished in time is not sent. (f) Neither is there. Two equal values still give “no conflict” when the second opening is in time. (g) Each path refuses and leaves nothing; the list equals the list of S-7. (h) No `void` is written, the request is `pending`, step 3 runs again, and there is one effect; the deletion commits and is confirmed. (i) The archive check goes on with its own key and opens that text again; an unreadable clock refuses every use. (j) The part is published after its key was fetched again and its sealed form verified; with the deleted source it is not. Attended: the clock has moved on by the time asleep, and the read refuses. A stopped process may give no reply: that is reported apart, and no case passes on a missing reply. | The clock set after the unwrap; no second check; no check before the commit; the mark set before the last step and never taken back; the mark compared with the start of the read and not with its snapshot; a cache entry accepted from an old snapshot; the first copy kept while the key is fetched again; a finished answer refused by the clock; a finished answer sent through a fence; an expired attempt written as `void`; ordinary keys treated like the archive's |

*Kept and shown:* nothing new. The outcome of a late save is shown as Amendment 13 says.

## Answers to the findings

"Text" means that the rule is settled here. No finding is closed in the code.

| Finding | Answer | State |
| --- | --- | --- |
| F-A12-01: a check cannot stop what the next instruction does | D-223 settled it: one act may be late. T180 (b) observes it apart | Text |
| F-A12-02: arm before exposure | The deadline is set before the first key is asked for or made, and everything made keeps the earliest one. The supervisor that the finding asks for belongs to choices that the owner did not take | Text |
| F-A12-03: a restart through ordinary admission | This rule needs no restart. §5.4 and Amendment 9 A15 govern one that happens | Not needed |
| F-A12-04: separate oracles | T180 separates expiry, the late act, withdrawal, the finished answer and the retry, and counts no missing reply as a pass. Its cases for a supervisor fall away | Text |
| F-B23-01: opened content held across database work | Rows, files and wrapped keys are read before the operation; after any other wait the check comes again | Text; the listed places stay open in the code |
| F-B23-05: a clock that stops with the process | The clock runs on, during sleep too; after a stop the next check refuses | Text; it replaces the sentence proposed as I-188 |
| F-B35-01: a removal between the check and the use; late refill | "Withdrawal" in Text 1; T180 (c), (d) | Text |
| F-B35-02: expired copies during a retry and after the opening | "Attempt" and "One operation" in Text 1; T180 (f), (g) | Text |

## What the code does today, and what has to change

Read by search in the merged tree, not in full.

- **Clock.** Keys, leases and copies use `time.monotonic`, which stands still during sleep. The cache starts its 60 s after the unwrap has returned (`crypto.py::KeyCache.get_with_time`). *Change:* the clock that `hostcheck.py::boottime` already reads, and a deadline set before the request.
- **Withdrawal.** `drop_subject` runs inside the barrier's transaction, before other sessions can see its commit. A read compares a count of these drops, taken when it begins, and only the overview does so (`KeyCache.reading`). A read that begins after the drop and still sees the old rows passes, and can fill the cache again. *Change:* mark as the last step, and compare with the read's snapshot. The last commit position that a snapshot sees is enough for this, because the committer gives positions under one lock. `segment_cache.py` already refuses by the barrier epoch and corrects itself after a failed commit; the key cache needs the same.
- **Opening.** `lexical.py::open_copy` is the seed of the one operation. It keeps the first copy while it fetches the key again, and it does not look at withdrawals after the opening. Some 15 calls in ten other modules decrypt or unwrap directly, among them the stored result in `committer.py`, `lifecycle.py`, `keys.py`, the archive check in `archive.py`, `physical_restore.py`. Direct reads take the raw text out of it, and coordination opens labels between two queries.
- **Commit.** I found no check of the deadline directly before a commit of the committer.
- **Workers.** The watch that ends a worker at its deadline may stay.

*Size, my estimate:* one new object of about 150 lines, which replaces `Lease.use`, `open_copy` and `KeyCache.reading`; small changes at the direct calls and their callers; larger ones in `coordination.py`, `reads.py` and `search.py`, where opening and queries alternate. No new table or migration.

## The read-through

- **With Amendment 13, Text S:** a refusal here is an attempt refusal of §6.2. That a late commit stands and is found again by the same request follows from there and is not said twice.
- **With Amendment 4:** both fences, the 2 s after the commit and the drop acknowledgement stay. Text 1 clears no fence.
- **With KMS-1 and ENC-1 (d), (g), (j) to (l):** no change needed.
- **With drafts not yet decided.** Amendment 11, draft 4, names this rule as a condition; the keys of its Text 1 then fall under it. Amendment 14, draft 1, changes other words in the same last point of D4 §15 (`payload_unavailable{kms}`); the two changes do not overlap. If it settles what a caller hears while a logged change is undecided, "the request is `pending`" in T180 (h) follows it.

## Limits: what is not proved

- I ran no product test and measured nothing. I did not read the code of Gate B. The 22 s are one run of report P17, with made-up text on a busy computer.
- **Readings of mine that the reviewer should test:**
  1. *Sealed again.* The core says that everything made from an opened copy keeps the deadline, and that only content opened again in a new attempt gets a new one. I let sealed content wait and be verified under a key fetched again. Without this, an index part whose embedding takes longer than 60 s could never be published; the present worker already renews its key in this way.
  2. *Keys not covered.* The core exempts only the archive's two keys. I read "stored-content key" as unit, index, segment and hub keys, so that the log key and the other keys of §15 are outside the rule rather than exempt from it.
  3. *A barrier's own result.* It may take a new key inside the same transaction, so that a slow deletion is not refused. Everything that it withdraws is already out of use by then.
- **Long single transactions.** Changing the key of a scope wraps all its keys again in one transaction, and a new index key does the same for the key registry. Whether these fit into 60 s for a large scope is not known. If they do not, they need a text of their own that cuts them into steps.
- The mark waits for an opening in progress. For the largest text that is one decryption of 10 MiB; the time is not measured.
- What would reopen it: a covered place that cannot go through the operation; a save of ordinary size that comes near 60 s; a key store on another machine.

## Lineage

This is the first draft; no variant was made.

| Text | SHA-256 |
| --- | --- |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md` | `62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md` | `7727928c6a890931cb8b13a1dfa5d6361ae5593c8eaa7ad2aa69e2bb22016ef5` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md` | `92469895af78b1673d380d919fe3378ea40496dc27cb0b413a3d58da633f1785` |
| `UPMS_Increment_16c_Boost_P37_Sol_Review_2026-12-25.md` | `b27f2bd91d26c092929592b5d6d83683be1795edf58e05189371f8f969020eff` |
| `UPMS_Increment_16c_Boost_P32R3_Sol_Review_2026-12-25.md` | `f8d2e22ac59fa182eee3a6368fbe29a9658ac966548bd2a7b4dfda0051490b23` |
| `UPMS_Increment_16c_Boost_P17_Report_2026-12-25.md` | `d6835c76c7e21b36e9107199d5c3844c6a6734eb7b85e600652e44187baf84a2` |
