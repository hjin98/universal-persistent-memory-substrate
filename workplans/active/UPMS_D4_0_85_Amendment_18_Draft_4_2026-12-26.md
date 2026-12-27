# D4 0.85 · Amendment 18, draft 4

26 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6) · **Candidate, not in force.** An author cannot accept its own text. These are the texts that question 1 of D-223 waits for. "**+**" means: the old text stays and this follows it.

## 1. The removal and the opening (D4 §12.5)

**Old:** "in one canonical transaction, publishes the replacement"

**New:** in one canonical transaction (the **first commit**), saves the complete replacement

**Old, the end of the same paragraph:** "No model is involved."

**New:** **+**

> **Size.** A replacement of at most 4,000 spans (**initial default**) gets its span rows in the first commit and is open at once. A longer one gets none there and **waits to open**; the rest is about it.
>
> **First commit.** It binds the replacement's identity, saved and verified bytes, recoverable key, owner, home scope, restriction tags, offset map and ancestry edge, and an `opening` row (§5.2) with the **span plan**: for every span its number, byte range, class, language and script with their marks, notation, `origin_ref` and analysis generation. Position and time come from the commit that writes the row (§5.1). The plan holds no text. It is made, and checked against the original's spans and the offset map, before the operation entry is appended; if those spans changed since, the first commit makes it again. The opening writes no log entry.
>
> **No return.** From the first commit on, no new read, release or derived work uses the original, even if the acknowledgement fails. Once the fence is complete, no earlier one delivers it either. The original's purge does not wait for the opening, which uses neither the original's text, key nor rows. Before the first commit the original is served as before. After a restore this holds as far as the applied log reaches (core §12.7).
>
> **Answer.** The acknowledgement and every authorized retry carry the recorded result and, read at delivery and not stored with it, `opening`: the replacement's state (`waiting`, `open` or `removed`) and, while it waits, its age since the first commit and the reason. For a replacement that a restore did not recover, §14.4 step 3 governs. An answer with the state, age or reason, a refusal included, is recorded, checked and fenced as a release that names the replacement (§§13.1, 13.2). A caller who may not know of it gets none of them.
>
> **While it waits.** A reader who may know of the replacement sees "saved, waiting to open" with the age and the reason wherever its text or spans would stand. A direct read of them returns `payload_unavailable{reason: opening}` with both. No read, export or derived work uses its payload or its span rows. `discover` counts the record, and its count of spans reads "at least". For any other reader nothing differs from a world without the replacement.
>
> **Reasons.** `queued` (without saying what goes first), `disk_reserve`, `kms`, `payload`, `check_failed`, `restore_unresolved` or `unknown`.
>
> **Opening.** `upmsd` writes the span rows from the plan in commits of at most 4,000 spans (**initial default**), and after a restart goes on after the last row written. Then it checks the saved payload's digest, and that the rows equal the plan, are in order, cover the payload without overlap and end on character boundaries. The last commit records `opened_position`, removes the plan, advances the evidence epoch and queues one durable work item for the whole replacement. When any of these commits is admitted, waiting barriers go first. In it, `upmsd` checks again that no deletion barrier is effective, that the scope is not `restore_unresolved` (then the opening waits; in a contained scope, §14.6, it goes on), and that rows and plan are as it last saw them.
>
> For snapshots, segments, the delta and changes (§§9.3, 10, 11.3), the spans count as committed at `opened_position`. An earlier snapshot that holds the first commit still finds the replacement waiting. For earlier snapshots, opening coverage may use equivalent span metadata, subject to continuation revalidation. Apply the first commit's time to both waiting and opened candidates.
>
> **If it cannot go on.** It looks again at least every 60 s (**initial default**). From the first commit on, `upms status` (§20) shows it as its own kind of work, with the number waiting and the reason. No time limit ends the wait, and text that was not checked is never served. Repair a lost or damaged payload from a good copy (§8.2). Rebuild rows that differ from the plan in bounded opening batches and run the opening checks again. A plan that cannot be read or fails the checks leaves only deletion.
>
> **Changes meanwhile.** Rights, restriction tags, suppression, retraction and correction with a new text act as usual; the opening goes on. A deletion that takes effect ends it for good, and purge removes its row, plan and written spans. A further `redact` on the replacement is accepted. It takes the bytes from the saved payload and its plan from the old one or, if that is open by then, from the rows, which say the same. Its first commit ends the first opening. A language tag or a rendering on a waiting span is refused with `payload_unavailable{reason: opening}`, and nothing is pending.

## 2. The other places of D4

**§5.2, new row below `span`:**

> | `opening` | `revision_id` | `span_plan?` (packed, with its format version), `opened_position?` | Only for a replacement above §12.5's size. It waits while `opened_position` is null; until then the row above need not hold for its spans' coverage |

**§10.4, old (Amendment 12):** "A span for which §9.1 leaves an atom unknown counts as not evaluated here while the atom can still affect the answer, in a pruned segment too."

**New:** **+** An eligible replacement that waits to open at the plan's snapshot (§12.5) also counts as not evaluated, unless the filters exclude the record or, by class or language, every one of its spans. While one counts, or their number is unknown, no absence is stated, in data or text, though segments and delta are finished.

**§10.5, waiting spans, old:** "A span can count under both."

**New:** **+** A third count, **opening**, gives the replacements that §10.4 counts as not evaluated, in records and never in the two span counts. The rules below, release included, hold for it, with age from the first commit and names by record. While it is not zero or is unknown, `execution` reports an unevaluated part and `execution.total.status` is not `exact`; it is `unknown` unless a cap makes it `lower_bound`.

**§13.2, old (Amendment 10):** "counted from the request (**proposed reading**; the core does not say from when)."

**New:** counted from the receipt of the confirmed request, or from when a scheduled removal is due, to the acknowledgement, the wait for its turn included. The wait to open (§12.5) is reported apart.

**§14.4 step 3, old (Amendment 11):** "Keep the request's result and receipt (§6.2, Amendment 13 Text S) and the unproven-interval warning under their own rules."

**New:** **+** A replacement that waits to open in the restored state is present and goes on waiting under the replayed controls. Replay applies a language tag on one of its spans to the plan, and also to the span's row if it is written.

**§16, disk row, old:** "(captures, indexing, embedding) stops"

**New:** (captures, indexing, embedding) and the opening of replacements (§12.5) stop

**§16, queue row, old:** "barriers and purge; capture; indexing"

**New:** barriers and purge; capture and the opening of replacements (§12.5), taking turns; indexing

**§18, `payload_unavailable`, old (Amendment 26):** "§5.4 registry refusals, M5 and step 3 `restore_incomplete` keep their answers."

**New:** **+** `opening`: the text is saved and waits to open (§12.5).

**No change:** §§5.1, 12.6, 14.1, 20; §5.4 (Amendment 8 covers later steps); §14.5 (one cut holds every canonical table, payload and key).

## 3. Evidence 1.89

**T04, old:** "between staging and commit; purge the original; restore an old backup"

**New:** between staging and commit, and for a text above §12.5's size also between the first commit and its opening; purge the original; restore an old backup and one made before the opening

**T04, old (Amendment 11):** "A redaction outside the applied history creates no replacement gap."

**New:** **+** A replacement waiting at the cut is no gap: it waits on and opens byte-identical.

**T112, old:** "tombstone and recovery-log entry (S-6)"

**New:** tombstone, recovery-log entry and opening row (S-6)

**V-12, old:** "never one half. Mutant: two transactions"

**New:** never one half. Run it below and above §12.5's size; above it with the opening row, all or nothing. Mutants: two transactions; the opening row in a second one

**I-5, old (Amendment 10):** "which are reported and not judged by the 2 s, each with a small non-bulk deletion waiting behind it, which is judged as every other barrier is"

**New:** the longest of 10 MiB, judged by the 2 s as every other barrier is, each with a small non-bulk deletion waiting behind it and one sent during its last batch, judged alike. Time apart the plan (also made twice), the first commit, the longest batch, the last check, the last commit and the wait to open

**U4, old (Amendment 11):** "and continued refusal in the unresolved scope."

**New:** **+** Repeat with a cut in which the replacement waits: no gap, and no opening while its scope is unresolved.

**C-16-13, old:** "capture; indexing; embedding | T168, X25 | covered |"

**New:** capture and opening, taking turns; indexing; embedding | T168, X25, W-93 (d) | open |

**C-12.5-4, old:** "One transaction publishes replacement and commits deletion barrier; crash leaves neither"

**New:** One transaction saves the replacement, with its opening row if it is long, and commits the deletion barrier; a crash before commit leaves neither; a crash after it leaves both

**New rows:**

> | C-12.5-8 | A long replacement: first commit, no return, answer and retry | W-93 (a), (b) | open | |
> | C-12.5-9 | A waiting replacement is reported, never read or stated absent; hidden stays hidden | W-93 (c) | open | |
> | C-12.5-10 | Opening, restart, changes meanwhile and restore | W-93 (d) to (f) | open | |

> | W-93 | D4 §§12.5, 9.3, 10.4, 10.5, 14.4; core §12.5 | A long redaction | Replacements of 4,000, 4,001 and 12,000 spans; one marker word removed, one kept. **(a) Size.** 4,000: open at once. 4,001: waiting, no span row in the first commit. **(b) No return.** Hold an earlier read of the original past the fence deadline: no acknowledgement, no new read of it. Release and retry: one operation, the recorded result, the present state. Withdraw `read` before a retry, and between building and sending its answer: no `opening` field leaves. Isolate required log and data-replica faults before and after the canonical commit, before the decision: Amendment 14's exact refusal and retry; the original eligible only before. Change a span's language between staging and commit: the opened spans carry the new one. **(c) Reads.** Hold the opening. Ask for each marker, an absent word and its negation: count, age and name, no absence, no `exact`, though segments and delta are finished. A language filter that excludes the note: not counted. A search stopped early: number unknown, no absence. Every other read and an export: the state, no byte of the text. Without `read`: data, text, counts and sizes as in a world without the replacement. **(d) Opening.** Purge the original first. Crash after the first commit, between batches and before the last commit. Before that commit build segments over the batches' positions; after it continue a search from an earlier snapshot, with a matching language filter and a time filter that holds the first commit and not the opening. Require no span early, all once after it, the earlier snapshot unchanged. A deletion queued during a batch commits before the next; with captures kept queued, each kind takes its turn after barriers. A plan with a wrong origin, or a range shifted between character boundaries, is refused before the entry. **(e) Meanwhile.** On copies, delete, correct, suppress and redact again, between batches and just before the last commit; finish the first opening while the second redaction is prepared; send a language tag and a rendering. Require §12.5's outcomes and no batch after an effective deletion. **(f) Failure and restore.** On copies remove the payload, damage it, change a written row, cut the plan short: never served, the reason in status. Repaired bytes open the first two, rebuilt rows the third; the fourth stays closed. Cut archives before the first commit, between batches and after the opening. Then, live and open, correct the tags of one span written at the second cut and one not, and on a copy delete the note. Restore each: Amendment 11's gap for the first cut, both tags on the opened spans, no opening after the deletion. *Mutants:* acknowledge before the fence; absence because segments and delta are finished; a hidden note changes a count; serve written spans early; take the batches' positions as covered; use the original's rows; open without the check; a batch before a waiting barrier; no deletion check in the last commit; a replayed tag on the row alone |

## 4. Limits

- Not measured: a 10 MiB note's whole first commit, second plan, last check and wait. On a test store saving the plan of 182,909 spans took 0.46 to 0.78 s as JSON and 0.04 to 0.16 s packed. Earlier: 4,000 spans took 0.78 s, all rows of a 10 MiB note 21.9 s. D-223 reopens its question 1 if the first step alone misses 2 s or the cheaper form of its choice 2 meets it.
- Neither a `span` row nor the plan has a digest: a changed but valid class, origin or language is not noticed.
- The third count adds to a `search` answer's structure (§10.10); its largest size is not measured.

**Code (none changed).** `lifecycle.py`; `purge.py:_clean_fields` (removes the original's rows); `index.py:coverage` (by record position); `lexical.py:SURVIVING`; `index_jobs.py`; `search.py:_waiting, _content`; `overview.py:events, changes` (would miss an opening); `delivery.py:acknowledge` (size-only today); `restore.py:replay`; history, export, daemon.

## Quoted inputs (SHA-256)

- `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681`
- `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5`
- `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6`
- `UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md` `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311`

## For the owner

You remove words from a very long note. UPMS confirms once the old words are blocked for everyone and the cleaned note is saved. Before that save the old words can be read. The cleaned note opens later; nobody can promise when. Meanwhile you see "saved, waiting to open", for how long and why. Notes up to 4,000 passages open at once as today.

**The price.** Until it opens you can read neither text, and searches it could affect cannot say "nothing found". A fault or steady removals can keep it closed without end; some faults leave only deletion. The next removal may wait for one small step of an opening. After a restore, the block holds only as far as the restored log reaches, and the cleaned note can be missing although another archive has it. New code is needed. The whole first step is not measured.

- **Adopt it: yes.** Otherwise long removals keep holding up everything else.
- **Another removal while the note waits: accept it (recommended).** It takes effect like the first and needs the saved text to be readable. Simpler: refuse it until the note is open.
- **When the disk is nearly full: the note waits (recommended).** The old words stay blocked. Otherwise it uses part of the reserve that removals need.

## Review 2

| Finding | Answer, place | Reason |
| --- | --- | --- |
| F-A18-12 | Rejected; limit in §4 | A `span` row has none (§5.2). §§8.2 and 14.5 digest payloads and archive parts only |
| -13, -14 | Taken, §§12.5, 3 | Right |
| -15 | Taken, §12.5; "verify" reworded | No plan digest |
| Cuts | Taken | Said elsewhere |
