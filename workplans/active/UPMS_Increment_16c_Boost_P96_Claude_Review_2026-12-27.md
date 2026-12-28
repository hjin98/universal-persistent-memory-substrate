# Review of P96: ratified points of Amendments 2 and 4

27 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Built by Codex. Judged against D4 0.86 and Amendments 1, 2 and 4.

**Verdict: NO-PASS.** Two musts in the deletion of tagged records. Unapplied repairs: `F-RP96-01.diff` and `F-RP96-02.diff` in `scratch/rp96-probes`.

## Must

**F-RP96-01. A confirmed deletion is answered "not found", for good.** A rendering of note X links to note N. The owner tags N, previews its deletion (both are named) and confirms. The deletion commits and the purge ends, but confirmation, retry and every status say `not_found_or_unauthorized`. Cause: the check of the surviving rendering calls `authz.deleted_link`, which refuses N for its tag, without the owner's exception. Breaks D4 §12.6 ("Each step of the deletion … status, stored result, retry"). Repair: give `deleted_link` the same `own_deletion` exception. Probe `test_a_link_to_tagged`.

**F-RP96-02. `upms delete --logical-id` removes a tagged rendering without naming it.** Deleted by revision, a note names its tagged rendering and tagged dependent. By logical identity, preview, receipt and status name neither, and the rendering is purged. Cause: `snapshot` ties showing to choosing. Breaks §12.6 ("names every record … a rendering that goes with it or a dependent") and D1 F-53. Repair: keep the restriction for the choice only. Probe `test_b_logical`.

With both, the probes and all 18 tests of `test_p96` pass. Of two runs of `DeletionCase` (51 tests) on the repaired copy, one passed and one had a failure (`test_OV2_T55…`, overview `incomplete`), which passes alone. Cause not found.

## Limits

- **F-RP96-03. Status of a large deletion.** It checks each deleted record singly, twice, once inside the commit. Owner: 3.2 s at 1,000 records, 12.6 s at 4,000, 51–54 s at 15,000 (base: 0.1 and 0.24 s at the first two). A save beside it took up to 2.0 s. An agent's 1,001 records took 10 pages, 40 s. Repair: one set query, as in `_readable`.
- **F-RP96-04. A restricted entry does not say whether the record goes or stays.** The text allows "identity and kind" alone; its owner should decide on an `effect` field.
- **F-RP96-05. The question can be untrue for a corrected note.** It accepts a superseded revision and says "Nobody can read … this record afterwards"; the present text stays readable. Repair: refuse in `question` when the target is not the current revision.
- **F-RP96-06. A rebuild now waits for ever after a repeated failure that is not of the text** (`index_input`; six rounds). The base finished after two. X27 asks for this; a question for D4's owner. No planted fault guards the rule.
- **F-RP96-07. Two older, re-anchored faults now survive.** `p84_outage_taken_for_a_hole` and `p84_hole_without_a_readable_text` pass their named test, and also `RebuildHoles` and the two X27 tests of `test_p96`. A second check at the switch seems to cover them; I saw no wrong behaviour, but no test I ran proves either rule. The builder's logs show only their anchors. Repair: a test for each, or drop the redundant line. The lead should run all re-anchored faults; I ran four (two were killed).

## Wishes

- **F-RP96-08.** The tool schema still offers `restriction_tags` to agents, who are always refused.
- **F-RP96-09.** With a key and its last record both selected, the notice still says that the key stays "unless you delete it too".

## Answers

1. No leak found. Preview, class, count and status of an agent's deletion were the same with and without a tagged rendering and dependent. A first tag in the hour cancels, a second does not; what is deleted is what was confirmed.
2. No tag without a yes was found. The yes is bound and checked again at commit; a retry gives the first receipt. Agents' coordination calls refuse tags. An older log entry replays; its reissue needs a new question.
3. Readable text is not left out: each hole is opened again at the switch. See F-RP96-06.
4. Owner only. Superseded revisions count as live. Totals right after redaction, deletion and purge; 0.05 s at 100,000 records.
5. Sentences true where shown, except F-RP96-05 and -09.
6. Right: ranked by verified cut, then creation time; damaged copies are named. Each command takes one folder, as the text says.
7. **F-P96-01 does not hold.** D4 §14.6 says that E1 "runs no processor", and R-24 agrees; W-111 is true as written. The proposed words are not needed. **F-P96-02** is no defect: the schema admits one human. Not followed: vote 1 of Amendment 4 in part (F-RP96-01, -02); vote 6a–c in part (first retrieval before the sweep, report of overdue work; F-CG-06). No other found.
8. Little can go. The 29 new faults match their claims, by reading and the builder's logs. The older test changes each follow a ratified sentence. Missing: tests of both musts.

## Closing statements

- **Material findings:** F-RP96-01 to -07. No other agents.
- **Realized results:** I ran probes on synthetic data and read the builder's logs in part. Not examined: whole modules, the other faults, real restores or remotes, Unix-socket cases, P97's files, the reference chunker.
- **Variants:** the piece, its base, one repaired copy, three copies with one planted fault each. One repair per must, the smallest found.
- **Recorded tensions:** relied on D1 F-46.2, F-49, F-53 and D2 §8. Searched both texts, the amendments, their records and the semantic history. Found D-205 B8 and F-CG-06. Not reached: full decision register, private discussions.
