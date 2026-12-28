# Increment 16c boost T165: tests for partly covered evidence rows · 27 December 2026

Author: Claude (AI). Method: SSDP 7.2.1; the task names no other version. Texts in force: evidence 1.90, D4 0.86 with Amendment 1, core 6.35, annex 6.33, profile 0.61. Not independently reviewed. No row is claimed as closed.

## Result

- The named tests of the 15 rows that the brief lists (13 lines below) left out a step, a state or an assertion. `tests/test_t165.py` adds 15 tests for them.
- All 15 pass. **No product defect was found.** No file under `src` was changed.
- Each test has one planted fault (`t165_`). All 15 faults were killed.
- No new test needs Unix sockets.
- Three points of wording or scope are listed under "Questions". None of them is shown by a failing test.

## The rows

"Now executed" is what the new test runs. "Still not" is what neither the new nor the named tests do, as far as I read them.

| Row | What the named tests left out | Now executed (class in `test_t165`) | Still not |
| --- | --- | --- | --- |
| D1 (T02) | Only `expand` was held at a release stage; the row says "reads". | `HeldReads`: search, `get_evidence`, `get_history`, `get_overview` and `get_context`, each held after its commit while the record is deleted, and again while it is corrected. The agent's stream gets `release_revoked` and nothing of the record. | Stages (b), (c) and (d) of T02 for these five reads. The real client (I-2). |
| F5 (T63) | Each test looked at one release or one class of write; none compared "exactly the releases before it" over a whole session, and none put resumed and new sessions side by side. | `Exposure`: one scripted session with hub, reads, a failed record, a committed release that is not sent, a deletion and a resume. Each write is compared with the harness's own ordered list. Second test: old, new and resumed session share one group under the conservative binding. | The real client (I-2). |
| O2 (T13, T16(a)) | Restore tests compare the state after a replay. None watched whether the replay calls a model or sends something. | `Replayed`: a proven restore replays a correction, a redaction, a language correction and a deletion. No processor call, no release and no processing row arises during it. | External queries are seen only through the program's own processors and release rows, not at the network. |
| TE-12 (T84) | "Nothing happens without confirmation" was looked at once, right after the preview. | `Unconfirmed`: the periodic work runs at days 1, 2, 40 and 400 on an injected clock; store, log, keys and text stay as they were. Then the same preview is confirmed and deletes. | T97 at its size. The rotation part of T84 stays with its named test in replica mode, which needs Unix sockets. |
| T16(a), U5 | A single step was left out only of the registries that end at step 40 or 44. | `Registries`: for start, upgrade and restore, every admitted registry of D4 §5.4 without each one of its steps is refused, unless the rest is itself admitted. | This asks the deciding function, not the command on a store. The reviewer's question d2 of the map is still open. |
| T150, RT7 | The author of a coordination line was checked, not how the declaration itself is shown. | `Declared`: a wrong but readable referent is accepted for a note and for a coordination record. `get_evidence` shows it under the agent's record, never as the owner's words. Search keeps the text as written and assesses nothing. | The session-log adapter (I-3) with a real client. The §6.7 measures need rated data. |
| RT3 (T144) | New texts were added beside a held merge. The interpretation of an old span, whose own segment is being merged, was not. | `HeldMerge`: both are found while the merge is held and after it, and agree with the reference matcher. A query pinned before sees neither. | T145 and T146 at full size. |
| RT6 (T160) | A citation had to stand on each line, not the right one. | `Statements`: every shown text cites its own record and span, `support unassessed`, in search at three consequence classes and in the L1 overview. The last line keeps the execution status, skipped parts, capture gaps and scope note. | The error rate of supported answers (§6.8) needs rated data. |
| RT10 (T159) | In the named run the first of the two narrowings leaves nothing out. | `Narrowing`: each narrowing leaves out a part of its own. The sizes equal counts made by hand, and unreadable records are not counted. | F-ENV at 100,000 records. |
| T149, T170 (CM-2) | Repeats were not charged up to the allowance; current eligibility was checked for search only. | `Refetch`: search, `expand`, `get_evidence` and `get_history`, three times each. Each is sent whole, charged, and refused at a spent allowance; no answer names an earlier release instead. All four are asked again after an embargo and after a deletion. | Compaction inside the real client. |
| T173 (CM-5) | The study's report was tested with invented numbers; the product's records were tested without the report. | `TaskTotals`: two mixed English, Chinese and code tasks. `X` of the report equals the sum that a transport tap counted. Unknown model tokens stay `unknown`. | I-6, a real task with its cost beside its outcome. The outcome in this test is a placeholder. |
| Restore evidence (T13 (a), (b)) | "No serving or derivation": only the missing committer was checked. | `Closed`: without a log, and with a stale copy, index builds of E1, E2 and A and a read are refused with `restore_unproven`. No model call; no row count changes in `canonical` or `serving`, apart from release records. | A real second host and provider. |
| Purge evidence (T168) | The crash was tested within the workload, the missed target without a crash. | `MissedTarget`: the target is missed, then the rewrite crashes twice, with a restart after each. The state stays `purge_failed`, debt is reported, nothing deleted is served, and the purge then ends. | The burst of 1,000 deletions and 100,000 records. An injected overload. |

Rows of the map whose gap is only a size, a host, a provider or a person were left alone.

## Questions, not shown by a failing test

1. **Suppression after the last archive.** D4 §14.1's table of logged entries has no kind for a suppression. A suppression made after the last archive is therefore lost by a restore; only the restore record's gap tells of it. Core 6.35 lists the restrictive controls without naming suppression. The program follows D4. Owner: D3.
2. **Support state in `expand`.** Its JSON carries `answer_support`; its text rendering has no "support unassessed". Annex T160 says "every statement of an answer an agent receives"; evidence row T160 names search results and an overview. The wider reading would cover `expand`. I did not decide it and wrote no test for it.
3. **Mutation of late gates.** Two planted faults removed a first check and a second one still refused (see below). That is good for the product, but it means that these two tests see the code of the refusal and not a leak.

## Weak points of the tests

- `HeldReads` holds one read at a time, at one stage.
- `Unconfirmed` calls the periodic work directly, three rounds per date. It does not run the daemon's own timer.
- `Registries` writes the admitted sets out from D4 §5.4 as I read it.
- `Closed` compares row counts, not contents.
- `Narrowing` sets the months of its records by SQL.
- `Replayed` answers the restore's question about the surviving log with "yes" by a patch of `input`.

## Planted faults

Fourteen were run with the s5win runner or with my own single runner, against the intended test only. `t165_the_report_leaves_out_envelopes` changes `tools/study/reports.py`, so it ran in a copy of `src`, `tools` and `tests`. `--check-anchors`: 4737 definitions, 0 invalid.

| Fault | Failed at |
| --- | --- |
| `t165_a_fenced_search_is_sent` | the answer is on the stream instead of `release_revoked` |
| `t165_exposure_forgets_acknowledgements` | list of releases before the write |
| `t165_a_keyed_session_leaves_the_group` | the release is missing from the other session's exposure |
| `t165_a_forgotten_preview_deletes` | a tombstone exists |
| `t165_a_declaration_is_the_owners` | class `A` instead of `M` |
| `t165_the_text_hides_skipped_parts` | skipped reason missing from the last line |
| `t165_the_sizes_are_not_summed` | size in the rendering |
| `t165_a_held_merge_hides_new_renderings` | the rendering is not found during the merge |
| `t165_evidence_is_free` | remaining allowance |
| `t165_old_revisions_stay_readable` | `release_unavailable` instead of `not_found_or_unauthorized`: the release gate still refused |
| `t165_a_late_purge_is_called_purging` | state `purging` |
| `t165_the_replay_identifies_languages` | three processor calls |
| `t165_a_closed_restore_builds_indexes` | `fenced` instead of `restore_unproven`: the missing committer still refused |
| `t165_a_step_left_out_is_admitted` | `MIGRATE` instead of `REJECT` |
| `t165_the_report_leaves_out_envelopes` | `X` against the tap's sum |

## Runs

- Whole module, final text: 15 tests, OK, 247 s wall, sandbox, TCP, load about 20. The slowest test took 29 s (`Closed`), without the class set-up.
- The existing suite was not run. Only tests, the list of planted faults and the README changed.
- Logs: `mutants1.log`, `mutants2.log`, `mutant_T144.log`, `mutant_T173.log` and `module.log` in the piece's log folder. `mutants1.log` and `mutants2.log` also hold the discarded forms named below.

## The four answers

- **Material findings.** None that a test shows. The questions 1 and 2 above are for the owner of the texts.
- **Realized results, null envelope.** I produced and read synthetic test results only. A served deleted or restricted text, an uncounted release, a deletion without confirmation, or derivation during a closed restore would have been material. I examined the 15 rows of the brief in the states listed above. I did not examine full sizes, real clients, providers or hosts, the network, concurrency beyond one held read or merge, the other rows of the map, or the open F-B69 findings that other pieces repair.
- **Variants.** One design per test. At least 10 corrections of the tests came after seeing a failure. Most were wrong fixture use. Two changed an expectation, each from the text: a deleted record's history is served without content (D4 §10.8), and a suppression after the archive is not expected to survive (D4 §14.1). Two planted faults were replaced. The held-merge fault had four forms: the first survived because a merge leaves no `building` row, the next two stopped the merge itself, and the fourth hits the assertion. The first T173 fault was caught by the tap's own check and not by the new assertion. Criterion: the assertion taken from the text decides. All data are synthetic; there is no held-out set. The count is a lower bound; it comes from my own notes. I launched no agents.
- **D1 and D2 tensions.** The expectation of `Statements` rests on D1 F-49 and Definition 16.7 (limitations by class), as D4 §10.5 carries them. I searched the acceptance maps and the review and ratification records in the merged tree's `workplans/active`. Bearing on waiting spans, not on this test: SC-16C8C-01 and F-080-01 (D1 F-46 item 3), settled by the owner in D-209. Open wording points: F-D122-01 (D1 F-39) and F-D207-R3-01. Open and referred to D1: F-W26-01. Open limit: the single-span evaluation of Amendment 6. Recorded as answered or settled: SC-D205-R3-01, F-A4-14, F-A4-21, F-FS7-04. Code defects against accepted text, given to P78: F-B69-08 (D2 §8) and F-B69-03 (D1 F-46); I did not check whether their repairs are in this tree. The records state AI asserters (Claude, or Sol for F-A4-14 and F-A4-21), apart from the owner's decision. I found no tension with F-49. Out of reach: GitHub issues, private records and other branches.

## Changed files, SHA-256

- `tests/test_t165.py` (new) — `784284905f03047052f37170d6940681ab6b266cdf7bd176e848abc5738d4574`
- `tests/review_mutants.py` (15 faults at the end) — `7887762501a0305ae07bf67295f35f0d72462871253147e001446ec9780c59f5`
- `tests/README.md` (the case list names `t165` in 11 lines) — `99a32a06d3b2eba0cbbff7f476cd4d4a21294900600308e51a883894a2eb10ac`
