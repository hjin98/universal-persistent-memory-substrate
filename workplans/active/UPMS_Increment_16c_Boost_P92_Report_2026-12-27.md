# Piece P92: the longer warning after an unproven restore, and refusals without a request number

**Author:** Claude (AI, Opus 5.6). This is a builder's report. It accepts nothing. The outside review is still to come.
**Texts:** D4 0.86 and evidence 1.90 with Amendment 1 (D-244), points 1 and 6(a); core 6.35 §§12.4 and 12.7 (D-243).
**SSDP version:** none is named, so 7.2.1. No contract change, no schema step.

## 1. The sentence (repaired)

**What was wrong.** Search, `expand`, history and the other answers said "records committed between ... and ... may be missing" after every restore. After an unproven restore the texts now ask for the longer sentence. The base had two more faults:

- A proved archive restore made by a build before schema 19 also gave no line. Those builds wrote no gap for it.
- The restore line in the status put the credential sentence before the restore's identity. So the exact sentence of §14.4 step 4 was not in it. Its time followed the time zone of the database connection.

**What changed.** `restore_coverage._gap_line` alone decides which sentence a gap gets. Every surface takes its lines from `gap_lines`, for data and text. The restore line in the status uses the same function for the loss sentence.

| Restore record | Sentence |
|---|---|
| `unproven_acknowledged` | "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)" |
| any other recorded gap | "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)" |
| proved, gap whose two ends the clocks do not order | the older wording "... after ⟨t₁⟩ may be missing; gap end unknown ..." (reading I-175, unchanged). The texts have no sentence for this case |
| proved archive restore of a build before schema 19 | the ordinary sentence, from the archive's time to the recorded custody time or, without one, the restore's commit |
| no archive and no gap | none |

Both intervals of one unproven restore begin at the cut. They get one line. The sentence follows the proof and not the recorded gap, so an unproven record without a gap would have its line too. No build that I read writes such a record: only an archive restore can be acknowledged unproven, and it always gets a gap.

**A record that cannot tell its kind.** Schema 3 brought the column `proof` and set older rows to `proven`. No build before it wrote restore records, so such a row should not exist. If one does, its line is the ordinary sentence with the recorded bounds. That is true for either kind, but weaker. It does not say that the log was proved.

## 2. Which answers a gap can affect

| Surface | Line |
|---|---|
| `expand`, `get_history` of a record | each gap, except those of restores before a plain capture began |
| `expand` and `get_history` of a checkpoint, a rendering, a decision or another coordination record | every gap: they can rest on older records |
| `get_evidence` | every gap: its sources can be older |
| `get_overview`, `get_context`, `search`, `discover`, with their continuations | every gap |
| `upms status`, `restore_coverage` | every gap |
| `upms status`, `restore_lines` | the restore line: loss sentence, then the credentials |
| key offer, deletion status, `explain_access` | none, as before: they have no coverage line, and D-123 accepted only that line. An offer can miss a lost open record, see section 6 |
| restore report, confirmation and review view | none of the two: they show the warning before the acknowledgement and the interval |

**My reading of "outside".** BK-3 asks for a read outside the interval without the line. The base had none: every answer carried every line. Outside is now only an `expand` or a history of a plain capture whose first revision was committed after the restore. Nothing lost can be a revision of it or act on it. The check uses commit positions and no clocks. A later correction of an older record stays inside.

**Weak point.** A search or count limited to a later time still carries the line. A search also reports the capture gaps of all sessions, which lost turns can change. For `discover` the line is more than needed. A reviewer who takes such a read as the control will find the line there.

## 3. Limits

With the pinned tokenizer the loss sentence has 55 tokens and the ordinary one 67. So the longer line costs less. Each line stands once in the data and once in the text, and the page sizes count both.

If the lines do not fit, the page has fewer rows and a continuation, or it is refused whole (`budget_limited`, `page_over_limits`). It never goes out without a line. Measured in one fixture, all restores unproven:

| Restores | L0 overview, context, `discover` | `expand`, history, evidence, L1 | `search` |
|---|---|---|---|
| 1 | complete | complete | complete |
| 6 | L0 and context cut with a continuation, `discover` complete | complete | complete |
| 20 | refused | complete | complete |
| 60 | refused | refused | refused, with a call for a larger class |

The owner's direct entry has no such limit and gets all 60. An instance with about twenty restores would lose its L0 page. The texts give no rule for joining old gaps.

## 4. W-11 (no repair needed)

I left out the request number in each of the 26 kinds of change, for each caller that may make it. Each was refused with `plan_invalid`. Every row of the store, the log and the payload files stayed as they were, apart from the size-only entry, the position it takes and the committer's lease.

- Agents and attributable captured turns: exactly one size-only entry. If that entry cannot commit, the reply is only `release_unavailable`.
- The owner's direct entry: an entry where the reply is an envelope. A bare refusal has none, as §13.1 allows.
- `session_open`: no entry, since no session exists yet.

The test also checks that every other operation of the program is on the list of reads, worker calls or controls that §6.2 exempts. `rebuild` and `index_key_rotate` name their own reason (`rebuild`, `index_rotation`) and not `request_id`. D4 names no code, so I left them.

## 5. Tests

`tests/test_p92.py` (9 tests). The expected sentences are written from the texts.

- **BK-3:** a real archive, a lost record, a restore without a log, the acknowledgement. `expand` and history, first and after another capture. The control is the later capture. The archive's time comes from the manifest. A second test uses the restored `upmsd` through its connections: seven surfaces, contained, again, and for an agent after the review.
- **T13:** a proved recovery with the surviving log. A capture after the cut is lost, because the log holds none. The test sets the end of the gap itself and takes the start from the manifest.
- **Other forms:** all surfaces for agent and owner with three restores of different kinds; records of older builds; what is outside; limits; status in another time zone; W-11.

Three tests asserted the old words after an unproven restore: two in `test_increment16c8e_db` and one in `test_upgrade_serving.U4RestoreAfterTheUpgrade`. They now assert the sentence of the amendment.

**These need Unix sockets and did not run here:**

- `test_increment16c8e_db`: `test_BK3_archive_only_command_reports_gap_after_acknowledgment`, `test_BK3_viii_command_with_no_is_closed_and_then_contained`, `test_BK3_viii_command_with_unknown_is_closed_and_then_contained`
- `test_upgrade_serving.U4OverTheInstance`: `test_the_restore_command_with_a_log_that_the_owner_does_not_know`
- `test_restore_assembly`: `test_BK3_ii_vi_marker_blocks_affirmation_and_vii_unknown_stays_closed`, `test_BK3_iii_owner_attestation_is_durable_before_serve_and_replays`

I changed all six. Four of them use one helper, `test_restore_assembly.loss_is_named`. I ran that helper here once against the restored `upmsd` without a socket, and it passed. The six tests themselves have not run. BK-3 branches (iv), (v) and (vi) acknowledged through the command still have no separate pair of reads.

**Runs in the sandbox**, on the final code. I chose the modules that read or write what the change touches.

| Module | Tests | Result |
|---|---|---|
| `test_p92` | 9 | pass |
| `test_restore`, `test_contained_restore_db`, `test_credentials` | 63, 17, 11 | pass |
| `test_increment16c8e_db`, `test_increment16c8b_db`, `test_restore_assembly`, `test_upgrade_serving` | 21, 93, 72, 17 | pass; 8, 16, 34 and 5 skipped (Unix sockets) |
| `test_overview`, `test_overview_replay_db`, `test_hidden_changes` | 100, 2, 55 | pass |
| `test_increment11b_db`, `11c_db`, `11e_repair2_db`, `11e_repair3_db`, `test_lookup_plans_db` | 62, 42, 11, 6, 19 | pass |
| `test_deletion`, `test_logged`, `test_p47`, `test_p82`, `test_archive_custody`, `test_increment16c6b_db`, `test_backup_p51_policy` | 99, 41, 99, 14, 15, 22, 15 | pass |
| `test_p74` | 19 | 17 pass; 2 errors in their set-up, because the sandbox refuses the Unix socket of the off-site log (`test_BK6_known_configuration_replay_and_disable_at_the_gate`, `test_W67_capture_refusal_separates_the_commit_and_reply`) |

The whole suite did not run. A first run of many modules in one process ended at my own limit of 25 minutes, without a failure up to there; the table has the later runs, one process for each module. I stopped a second, needless run of `test_overview`. It had overwritten the log of the full one (100 tests, pass), so that log on disk is not complete.

One failure of my own test came up in a repeat: `release_revoked` in the served BK-3 test. After the owner's review the waiting language detection runs, and its barrier revokes a reply that is under way (§13.2). The product was right. The test now waits for that work. It then passed 5 times in fresh processes, and again in the last run.

**Planted faults.** 19 with the prefix `p92_`, each killed at the intended assertion. The first form of `p92_an_agents_refusal_has_no_entry` survived: it broke a second place that also writes entries, and this path does not reach it. It now breaks `_refusal`, which writes the entry, and is killed. `c16c8e_gap_not_named` had to move to the new query and is killed. Two older faults on the changed file ran again and are killed (`p66r_restore_coverage_hides_outage`, `c11c_r3_unreadable_coverage_is_empty`). Not run again: `c16a_gap_omitted`, `p64_count_without_entitlement` and `c16c8f_r2_bk3_expand_unnamed_gap`; their tests need sockets. `--check-anchors`: 4711 definitions, 0 invalid.

## 6. Findings

- **F-P92-01 (repaired).** Proved archive restores of builds before schema 19 gave no line in any answer, though captures after the cut were lost.
- **F-P92-02 (open, D4).** A key offer lists open records and says nothing of a gap. After a restore a lost open record is missing there. D4 §12.1 names no coverage line for it.
- **F-P92-03 (open, D4).** §14.4 step 4 has no sentence for a gap whose ends the clocks do not order. The program keeps "gap end unknown".
- **F-P92-04 (open, evidence).** The texts do not say which reads the interval "could affect". Section 2 is my reading.

**Realized results and null envelope.** I ran software tests and one size measurement on synthetic records. No scientific results were produced, run or reviewed, and no gate evidence was prepared. Not examined: the six socket tests, the restore commands at a terminal, a real replica, a real older archive with restore records (I wrote such rows by hand), and speed. I counted as material what could change an answer's warning, a refusal or what a test proves.

**Variants.** One design of the sentence decision. For "outside" I considered limits by time in search and `discover` and did not build them. The limit test ran with three sets of restore counts (4, 16, 64; every count from 1 to 40; then 1, 6, 20, 60). The last was chosen because it shows complete, cut and refused pages. Test fixtures were corrected after failed runs. One of the 19 planted faults was replaced after it survived. No measured result chose the design.

**D1 and D2.** No judgment here rests on them. D1 §11 matters only through D-123, which accepted the restore line. I read D-123, the D-244 record, the amendment and the parts of its reviews 1 to 3 on this point. Review 1 records F-W26-03: naming objections in a loss warning is not the same as reporting objection coverage. I found no other tension on this point in those. I did not search hosted issues or the wider project history.

## 7. Files

| File | SHA-256 |
|---|---|
| `src/upms/restore_coverage.py` | `36ea727aea95f28acefce6fb155251203c72fc53698e8fbf78f7361dadc6ad48` |
| `src/upms/restore.py` | `f4219615466b3026c4eaf09004406b32203d6ca253fcb25dd3fd1b85b2f1cd06` |
| `src/upms/history.py` | `401c2754c64e139ba6bbb627ce20783b6df2daa2e6162d4c5e7511142cb225a9` |
| `src/upms/reads.py` | `cab8ef96907a4a62dddbf0b255458c7380c62179db23e805733d1a79146997df` |
| `src/upms/README.md` | `fbb54a41ce9b2d618f096c192659b266a27beea30121c0bbd8b9a023049ad570` |
| `tests/test_p92.py` | `972bd876fe2a225ef13b43853e7a48e6c797c762c22d0a984cf46c64f7ba6d8e` |
| `tests/test_increment16c8e_db.py` | `8b951c9907de2dc4e49d6140a88e56aff41f2eb7403286b0e3398d0defc745dd` |
| `tests/test_restore_assembly.py` | `70a0f4421ea317bed29fd3acd09502cbdb177e0d64be1c70b7844d5e3409eaba` |
| `tests/test_upgrade_serving.py` | `fbdc02db7f7468cd42f2f9db13e473dcb8f38caddb93571a3bbb58153966c245` |
| `tests/review_mutants.py` | `f349c06252a2242b313f88bdc8d3ff8632e30ab597a72476368b4affa8d9189f` |
| `tests/README.md` | `5655fbcf05bfd7a4a0154d3546ccd215ca5299e74b8a6d412a3bd3b7adcf571f` |
