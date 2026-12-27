# D4 0.85 · Amendment 18, draft 2

26 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6) · **Candidate, not in force.** An author cannot accept its own text. These are the texts that question 1 of D-223 waits for.

## 1. The removal and the opening (D4 §12.5)

**Old:** "then, in one canonical transaction, publishes the replacement and commits the original revision's deletion barrier; acknowledges only after both are durable and the fence is complete."

**New:** then, in one canonical transaction (the **first commit**), saves the complete replacement and commits the original revision's deletion barrier; acknowledges only after both are durable and the fence is complete.

**Old, the end of the same paragraph:** "No model is involved."

**New:** No model is involved.

> **Size.** A replacement of at most 4,000 spans (**initial default**) gets its span rows in the first commit and is open at once. A longer one gets none there and **waits to open**. The rest is about the longer one.
>
> **First commit.** It binds the replacement's identity, its saved and verified bytes, its recoverable key, owner, home scope, restriction tags, offset map and ancestry edge, and its `opening` row (§5.2) with the **span plan**: for every span its number and all other fields of its `span` row. The plan holds no text. It is made before the operation entry is appended. If the original's spans changed since, the first commit makes it again. The log entry stays that of §14.1. The opening writes none.
>
> **No return.** From the first commit on, no new read, release or derived work uses the original, even if the acknowledgement fails or never arrives. Once the fence is complete, none that began earlier delivers it either. The original's purge does not wait for the opening, and the opening uses neither the original's text, key nor rows. Before the first commit the original is served as before. After a crash §14.2 decides the entry before anything is served. After a restore this holds as far as the applied log reaches (§14.4, core §12.7).
>
> **Answer.** The acknowledgement and every authorized retry carry the recorded result. Beside it, and not stored with it, they carry `opening`, read at delivery: the replacement's state (`waiting`, `open` or `removed`) and, while it waits, its age since the first commit and the reason. Leave the field out if the caller may not know of the replacement. For a replacement that a restore did not recover, §14.4 step 3 governs.
>
> **While it waits.** A reader who may know of the replacement sees "saved, waiting to open" with the age and the reason wherever its text or spans would stand, in history, overviews and context too. A read of its text or spans returns `payload_unavailable{reason: opening}` with both. No read, export, index, embedding, hub line or language detection uses its payload or its span rows. `search` follows §§10.4 and 10.5. `discover` counts the record, and its count of spans reads "at least". For any other reader every answer is the same as without the replacement.
>
> **Reasons.** `queued`, `disk_reserve`, `kms`, `payload`, `check_failed`, `restore_unresolved` or `unknown`. `queued` does not say what goes first.
>
> **Opening.** `upmsd` writes the span rows from the plan in commits of at most 4,000 spans. Before each commit, the last included, waiting barriers go first. In the commit it checks again that the replacement has no effective deletion barrier. After a restart it goes on after the last row written. Before the last commit it opens the saved payload once and checks the digest, and that the rows equal the plan, are in order, cover the payload without overlap and end on character boundaries. The last commit records `opened_position`, removes the plan, advances the evidence epoch and queues the derived work. For snapshots, segments, the delta and changes (§§9.3, 10, 11.3), these spans count as committed at `opened_position`. An earlier snapshot that holds the first commit still finds the replacement waiting.
>
> **If it cannot go on.** It tries again at least every 60 s (**initial default**). In a scope closed by `restore_unresolved` (§14.6) it waits. The opening is a kind of work of its own in `upms status` (§20), with the number waiting and the reason, from the first commit on. No time limit ends the wait, and text that was not checked is never served. The owner can repair a lost payload (§8.2) or delete the replacement.
>
> **Changes meanwhile.** Rights, restriction tags, suppression, a retraction and a correction with a new text act as on any record; the opening goes on. A deletion that takes effect ends it for good, and purge removes its row, plan and written spans. A further `redact` on the replacement is accepted. It takes the bytes from the saved payload and the new plan from the old one, and its first commit ends the first opening. A language tag or a rendering on one of its spans is refused with `payload_unavailable{reason: opening}`, and nothing is pending.

## 2. The other places of D4

**§5.2, new row below `span`:**

> | `opening` | `revision_id` | `span_plan?`, `opened_position?` | Only for a replacement above §12.5's size. It waits while `opened_position` is null. Until then its `span` rows need not cover the payload |

**§10.4, old (Amendment 13):** "Apply §12.3's corrected-span rule to atom evaluation and coverage."

**New:** Apply §12.3's corrected-span rule to atom evaluation and coverage. An eligible replacement that waits to open (§12.5) counts as not evaluated unless the plan's filters exclude the record or, by class or language, every one of its spans.

**§10.5, waiting spans, old:** "A span can count under both."

**New:** A span can count under both. A third count, **opening**, gives the replacements that §10.4 counts as not evaluated, in records. The rules below hold for it, with the age since the first commit and the names by record. While it is not zero or is unknown, `execution.total.status` is not `exact`, and it is `unknown` unless a cap makes it `lower_bound`.

**§13.2, old (Amendment 10):** "counted from the request (**proposed reading**; the core does not say from when)."

**New:** counted from the receipt of the confirmed request, or from when a scheduled removal is due, to the acknowledgement, the wait for its turn included. The wait to open (§12.5) is not part of it and is reported apart.

**§14.4 step 3, old (Amendment 11):** "Keep the request's result and receipt (§6.2, Amendment 13 Text S) and the unproven-interval warning under their own rules."

**New:** Keep the request's result and receipt (§6.2, Amendment 13 Text S) and the unproven-interval warning under their own rules. A replacement that waits to open in the restored state is present, not absent. It goes on waiting there under the replayed controls. Replay applies a language tag on one of its spans to the plan, and also to the span's row if it is written.

**§16, disk row, old:** "nonessential ingestion (captures, indexing, embedding) stops"

**New:** nonessential ingestion (captures, indexing, embedding) and the opening of replacements (§12.5) stop

**§16, queue row, old:** "Priority order: barriers and purge; capture; indexing; embedding."

**New:** Priority order: barriers and purge; capture and the opening of replacements (§12.5), taking turns; indexing; embedding.

**§18, `payload_unavailable`, old (Amendment 26):** "§5.4 registry refusals, M5 and step 3 `restore_incomplete` keep their answers."

**New:** §5.4 registry refusals, M5 and step 3 `restore_incomplete` keep their answers. `opening`: the text is saved and waits to open (§12.5).

**No change needed:** §5.1 (every row carries its own commit's position); §5.4 (the new step enters its table when it is built); §12.6 (deletion acts on the replacement as on any revision); §14.1; §14.5 (an archive holds every canonical table, payload and key at its cut); §20 (its rules hold for each kind of work).

## 3. Evidence 1.89

**T04, old:** "crash at the failpoint between staging and commit; purge the original; restore an old backup"

**New:** crash at the failpoint between staging and commit, and for a text above §12.5's size also between the first commit and its opening; purge the original; restore an old backup and one made before the opening

**T112, old:** "tombstone and recovery-log entry (S-6)"

**New:** tombstone, recovery-log entry and opening row (S-6)

**V-12, old:** "never one half. Mutant: two transactions"

**New:** never one half. Run it below and above §12.5's size; above it, the replacement, its opening row and the barrier are present together or not at all. Mutants: two transactions; the opening row in a second one

**I-5, old (Amendment 10):** "which are reported and not judged by the 2 s, each with a small non-bulk deletion waiting behind it, which is judged as every other barrier is"

**New:** the longest of 10 MiB, judged by the 2 s as every other barrier is, each with a small non-bulk deletion waiting behind it and one sent during its opening, judged alike. Report the time from the first commit to the opening apart

**U4, old (Amendment 11):** "and continued refusal in the unresolved scope."

**New:** and continued refusal in the unresolved scope. Repeat with a cut in which the replacement waits to open: it is present and waiting, not a gap, and it does not open while its scope is unresolved.

**C-12.5-4, old:** "One transaction publishes replacement and commits deletion barrier; crash leaves neither"

**New:** One transaction saves the replacement, with its opening row if it is long, and commits the deletion barrier; crash leaves neither

**New rows:**

> | C-12.5-8 | A long replacement waits: first commit, point of no return, answer and retry | W-93 (a), (b) | open | added for Amendment 18 |
> | C-12.5-9 | A waiting replacement is reported, never read, and never counted as absent; hidden stays hidden | W-93 (c) | open | added for Amendment 18 |
> | C-12.5-10 | Opening, restart, changes meanwhile and restore | W-93 (d) to (f) | open | added for Amendment 18 |

> | W-93 | D4 §§12.5, 9.3, 10.4, 10.5, 14.4; core §12.5 | A long redaction | Texts whose replacements have 4,000, 4,001 and 12,000 spans, with a marker word in the removed range and another in the kept text. **(a) Size.** 4,000: open at the first commit, no `opening` row. 4,001: waiting, no span row in the first commit. **(b) No return.** Hold an earlier read of the original at the fence. Require no acknowledgement and no new read of the original. Let the fence deadline pass, then retry: one operation, the recorded result, the present state. Withdraw the caller's `read` and retry: no `opening` field. Change a span's language between staging and commit: the opened spans carry the new one. **(c) Reads.** Hold the opening. Ask for the kept marker, the removed marker, a word that stands nowhere and its negation, with a language filter too. Require the count, age and name, no absence and no `exact`. Read text, history, overview, context, `discover` and an export: the state and no byte of the text. For a reader without `read`, compare data, text, counts and sizes with a world without the replacement. **(d) Opening.** Purge the original completely first. Crash after the first commit, between batches and before the last commit. Build index segments over the batches' positions before the last commit. Continue a search from a snapshot before it. Require no span served early, all spans once after it, the kept marker found, and the earlier snapshot unchanged. Queue a deletion of another note during a batch: it commits before the next batch. **(e) Meanwhile.** Delete, correct, suppress and redact again between two batches and just before the last commit, each on its own copy, and send a language tag and a rendering. Require §12.5's outcomes, and that no batch follows an effective deletion. **(f) Failure and restore.** Remove the payload, then damage it, then change one written row: never served, with the reason, in status from the start; after repair of the payload it opens. Restore archives cut before the first commit, while waiting and after the opening, with later log entries for a language tag, on a written and on an unwritten span, and for a deletion. Require Amendment 11's gap in the first case, the tag on the opened span in the second, and no opening after the deletion. *Mutants:* acknowledge before the fence; count the waiting note as absent; a total `exact`; a hidden note changes a count; serve written spans early; take the batches' positions as covered; copy spans from the original's rows; open without the check; a batch before a waiting barrier; no check for a deletion in the last commit; a replayed language tag that changes nothing |

## 4. Limits

- Not measured: whether the whole first commit of a 10 MiB note meets 2 s, and how long such a note then waits. Measured on a test store: saving the plan of 182,909 spans alone took 0.46 to 0.78 s as JSON and 0.04 to 0.16 s packed (four commits each, 3 MB). Measured before: 4,000 spans committed 0.78 s after arrival under load; all rows of a 10 MiB note took 21.9 s. D-223 reopens its question 1 if the first step alone misses 2 s.
- While a required log copy is down the request stays pending (§14.2), and the old words can be read until the first commit.
- Steady removals, or a fault that stays, can keep a note waiting without end.
- What was delivered before the fence stays outside UPMS's reach.

**Code (none changed).** `lifecycle.py` writes all span rows in the barrier's transaction (`_publish`, `_copy_spans`). `purge.py` (`_clean_fields`) deletes the original's span rows, so the opening needs the plan. `index.py` judges coverage by the record's position.

## Quoted inputs (SHA-256)

- `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681`
- `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5`
- `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad`
- `UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md` `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311`

## For the owner

You remove words from a very long note. UPMS confirms once the old words are blocked for everyone and the cleaned note is saved. You can read the cleaned note a little later. Until then you see "saved, waiting to open", for how long and why. Short notes, up to 4,000 passages, open at once as today.

**The price.** For a while you can read neither text. Searches where the note could matter cannot say "nothing found". If a fault stays, the note stays closed until it is repaired or you delete it. New code is needed, and the whole first step is not yet measured for the longest notes. Its new part, the plan, took less than a second.

- **Adopt it: yes.** Otherwise D-223's rule stays unused, and long removals hold up everything else until all is written.
- **Another removal while the note waits: at once (recommended).** If you notice a second secret, it is gone at once too. The alternative is simpler: refuse it until the note is open.
- **When the disk is nearly full: the note waits (recommended).** The old words are blocked all the same. The alternative lets it open and use part of the reserve that removals need.
