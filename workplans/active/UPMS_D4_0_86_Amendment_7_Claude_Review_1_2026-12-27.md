# Amendment 7 of D4 0.86, draft 1 · review 1 by Claude

27 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6); author Codex (Sol). Design review.

Draft `f7e50ab31df4ca8bc7ea5c59122c9b7ed9f5a11f8664ab243e94d84f248ea5d1`
Page `f0d18eab512f99951b549064fe0301f54213114525d51e41f9215f6ca3b31491`

**Verdict: NO-PASS as a whole.** Six musts. With the words below, 16 votes become 14 and 51 edits 40, plus inventory rows (-11).

- **PASS:** 9 (build later, -08), 10, 13
- **PASS with the words of the finding:** 1 (-02), 3 (-12), 7 (-06), 8 (-07), 11 (-09), 14 and 16 (-12)
- **NO-PASS as drafted, words given:** 2 (-03), 4 (-04), 5 (-01), 6 (-05)
- **Drop:** 12, 15 (-10)

**Page: NO-PASS** (-13). **Script: PASS.** On a copy: 154 earlier and 51 new anchors, each once; same output hashes. The changed D2 and profile are not written out.

## Must

**F-A7-01 · point 5.** A new limit, not a kept one: today only escalated calls draw engine time (`escalation.engine_window`). R9 and D2 §§7.3–7.4 do not ask it of ordinary calls.

- *How soon 30 s:* a whole search call took 0.107 s (24 notes, P97): about 280 searches. The word index alone took 42 ms at 600 notes (P98). At the 1 s cap, by extrapolation some 16,000 notes, 30 searches are enough.
- The 50,000 tokens would usually end first (13 full recall answers).
- *Then* each further call needs the owner's approval, good for one call. A new task name gives a new 30 s, so the limit does not hold. Each read costs two more commits.

Replace the D4 insertion; drop the T158 edit:
> Only escalated calls draw on its engine time. Every other build is bounded by its class's engine cap (§10.3 step 7).

C-10.6-5: "Task budget 30 s for escalated calls / 50,000 tokens per `task_ref`". W-119: "With no engine time left, an ordinary search and `discover` run and draw none; an escalated call gets `escalation_required`. Mutant: an ordinary call draws."

**F-A7-02 · point 1.** Leaving the lists out for everyone is right. But a search for an identity that stands only in a list then reports absence; D1 F-46.1 forbids that for skipped parts. `get_evidence` still gives byte positions that change with hidden references (F-B78-02). Replace:
> **Checkpoint hits.** No route searches a checkpoint's reference lists (`evidence_refs`, `decision_refs`, `obligation_refs`, `artifact_refs`), for any reader. They are in no index, vector, match or count. A hit cites the whole revision, in place of the span of §10.5, and takes its excerpt from the projection of §12.2. No read gives byte positions in a checkpoint. Beside a statement of absence, data and text add: "Reference lists of checkpoints are not searched."

W-115 must add the similarity route, extraction, `NOT`, `get_evidence` and that sentence. The cost looks too low: every index must leave the lists out.

**F-A7-03 · point 2.** The external form puts authored text into `authority_basis_ref`, which §5.2 does not protect: a rule's name would stand in clear in the database. "Reject a UPMS revision locator" does not say "by form", so a refusal could tell whether a record exists. The program accepts identities only; keep that (15–40 lines, by reading). Drop the core §5.4 edit. D4 §12.1:
> `authority_basis_ref` is an identity (§5.1); only its form is checked when it is written. In data and text, on every delivery, show it only if the reader may read the record it names, and name that record in the release. Otherwise say "authority basis unavailable", with the same words for a hidden, deleted, absent or outside rule.

Core §6.9:
> Show the authority basis only to a reader who may read the record it names; otherwise say "authority basis unavailable".

Price: an outside rule shows only if saved as a note.

**F-A7-04 · point 4.** In the log table, "Replay leaves containment and permissions in place" applies to every `restore_review`. *Case:* an archive under containment, then the review, then a proved restore. The replayed review neither opens the scope nor sets the rights. Replace the row:
> Scope identity, restore identity, the revisions the review committed. A renewal (§14.6) names instead the latest completed review, the `scope_config` revision it commits and the new binding. Its replay applies that revision and changes neither containment nor permissions.

W-118 add: "Replay a review and a later renewal; the review still clears containment. Mutant: the review replayed as a renewal."

**F-A7-05 · point 6.** Counting stopped sends is safe for source classes, not for check 4: a `recorded` decision would pass on a view that nobody was shown, against D1 Definition 2.10 and F-10 ("shown"). The draft also deletes true sentences: that a release proves no receipt or reading (§13.1, core §6.9), and §13.3's exact and superset reading, which C-13.3-2 tests. Drop the edits to core §§6.9, 8.2 and 15, R-6 and §13.3; keep the old §13.1 sentence. After "…not that anyone received or read it.":
> For later notes and decisions and in `get_evidence`, every committed release of items counts as possible exposure, also one stopped before its send began. Check 4 of §12.1 needs at least one whose send began (`sending`, `sent`, `uncertain` or `aborted`).

§12.6 Status: "and each release that held it, with its send state (§13.1)". Keep the three evidence edits. W-120 add: "A decision after only a cancelled release is refused with `exposure_required`."

**F-A7-06 · point 7.** "Mark withheld checkpoint record references" can be built as a mark that appears only when something is withheld, which tells of hidden references. Replace:
> Event and coordination bodies, whole. References to records are left out of every checkpoint, always with `refs: not_served_in_slice` (at `excerpt`, `old_refs` and `new_refs`), whether it has any or not. Every other readable kind has attribution and `body: not_served_in_slice`. Lifecycle restrictions apply.

## Should

**F-A7-07 · point 8.** Drop the `explain_access` label: a proved restore replays the rights, and after an unproven one the review confirms them, so "restored state" becomes untrue. "Commit order and dependencies" is too vague to test. The vote widens D-123 (coverage and history only; D1 §11): tell the owner. At 60 restores recall-size reads were refused (P92), so an agent may then get no key offer. D4, all after the "gap end unknown" sentence:
> The commit time of the restore record is no such end. Key offers and `deletion_status` carry the line too, in data and text, also when delivered again. Outside a gap is only an answer about one plain capture that was committed after the restore and names no turn or record that is absent or unreadable.

Core:
> Where the end of another gap is unknown, the line says so. Key offers and deletion status carry the line too.

**F-A7-08 · point 9.** Only a test option (`--test-replica-mirror`) binds a secondary. Adopt the words; "If it waits" becomes: "No harm before a real secondary exists. Build it before the first one."

**F-A7-09 · point 11.** Ordinary preview rows already have `effect` with other values (`target`, `derived`, `authored_descendant`, `decision_basis`), and the confirmation binds it. Replace the paragraph:
> Each such record has the same `effect` field as the other rows of the preview, and the text says how many go and how many stay. Status and receipts repeat it; the deletion's state says whether it has happened.

**F-A7-10 · drop 12 and 15.** *12:* §20 already counts failed work as outstanding. A label waits at most an hour between tries. *15:* 100–200 lines, and a suppression would wait during a replica outage. It changes no access (core §6.6); the restore line covers lost records. If the owner wants it said, end D4 §14.1's paragraph on other kinds with:
> A suppression and its lift have no kind here: after a restore they are among the records that the restore line says may be missing.

**F-A7-11 · evidence.** No new row names a mutant, which evidence §1 principle 4 asks for. New duties of points 1–4, 7, 9, 13, 14 and 16 have no row in Appendix B. Add both.

## Note

**F-A7-12 · words.** *3:* a full stop before "For every decision". *14:* "Quote the longest start of at most 240 UTF-8 bytes that ends at a character boundary", or an empty quote passes. *16:* move it to §10.5; it binds agent answers too. Price: Arabic and Hebrew text shows codes.

**F-A7-13 · page.** No costs. The draft's sum is 850–1,710 lines without tests; with my cuts, and 9 later, about 425–885. Add it, and replace:
- 1, add: "The index must be built once more."
- 2: "Show the rule behind a decision only to readers who may see it. An outside rule shows only if you saved it as a note."
- 5: "**Search time.** Keep today's practice: only extra-large searches use up a task's 30 seconds. Counting all would stop a busy task to ask you each time."
- 8, for the last sentence: "This widens the warning you accepted earlier."
- 9, add: "Not needed before a real second copy exists."
- Delete 12 and 15.
