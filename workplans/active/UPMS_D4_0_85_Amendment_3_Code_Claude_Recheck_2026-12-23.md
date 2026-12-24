# UPMS D4 0.85 Amendment 3 · Claude recheck of the repaired code

23 December 2026 · SSDP 7.2.1 · D4 · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code. Subject by SHA-256: `src/upms/purge.py` `fc192902893ce93a26725571de2212d47b116be722e53e02643fe4561b1fb653`; `src/upms/daemon.py` `9b9a586db29e156d7bda74bf86501295ec083b11a5318c94e648686ffe925f09`; `src/upms/index_jobs.py` `cd38bffa62be86f846174f4a3b8469011954fa9016a2eda9151d74e468661802`; `src/upms/README.md` `a41bbd1dfc7c01c9a7fdfc64088ded97fe96b6240e75b11a84e002b2a120589b`; `tests/test_index_rebuild_db.py` `2465e52e67f3a4e3847b541ccb3f49f68b5af087a38e2a7dc3f793be009aa018`; `tests/review_mutants.py` `d7d3efbe028013320989a00e655b70ed56cc2313bdbc571b849de357374285df`.

## Verdict

**PASS** for this narrow recheck, judged against Amendment 3, draft 4, which is proposed and not ratified. I raise no SERIOUS CHALLENGE.

F-A3C-01 is closed: a failed item no longer holds back later ones. F-A3C-02 is closed. F-A3C-03 and F-A3C-04 are closed in what they asked for, and each leaves a small rest. I add four findings, F-A3C-05 to F-A3C-08. None blocks. The one to weigh first is F-A3C-05: while anything stays failed, ordinary deletions run several times slower.

This is a review result. It accepts nothing for the owner.

## Earlier findings

| Finding | Status | Basis |
| --- | --- | --- |
| F-A3C-01, one stuck correction holds all later ones | **Closed** | X32 cases for both scope layouts and for deletions pass. The four supplied edits that bring the stall back are caught. My own cases below also pass. |
| F-A3C-02, a rebuild publishes a staged part with the corrected note | **Closed** | 28 random histories of mine: no build published a corrected or deleted note, and no survivor was lost. With the repair taken out, 2 of 10 of these histories failed, so they can see this fault. |
| F-A3C-03, failures logged too often or not at all | **Closed**, with a rest in F-A3C-07 | Lines go through the daemon's log, once per change of class. A database error has its own reason. No line held content. |
| F-A3C-04, mistakes that X32 does not catch | **Closed** for the three points taken; new gaps in F-A3C-08 | The supplied edits for lease, leftover key and rewind are caught in the tiers they name. |

## New findings

### F-A3C-05 · A lasting failure slows ordinary deletions · low to medium · does not block

- **Place.** `purge.py`, `tick`, returns true when any item failed. `daemon.py`, `_purge_deletions`, then waits one more second before the next tick.
- **Scenario.** One correction or one deletion cannot finish, for example because of a damaged wrap. It is tried in every tick, or in every pass if there are several. Each time the whole controller pauses. An ordinary deletion does one step per tick, so it pauses too.
- **Evidence, run through the daemon's own loop.** One deletion over eight index parts. The figures are the sums of the waits, without the work time.

| State of the queue | This code | Version before |
| --- | --- | --- |
| Nothing failed | 11 waits, 2.75 s | 11 waits, 2.75 s |
| One failed correction in another scope | 20 waits, 12.5 s | 11 waits, 2.75 s |
| One failed deletion in the same scope | 20 waits, 12.5 s | 11 waits, 2.75 s |

- **Effect.** With one failed item, a tick waits 1.25 s instead of 0.25 s. The order of deletions stays right. The 24-hour target is not in danger at ordinary sizes: 1.25 s per step still allows about 69,000 steps a day before work time. Indexing in the scope waits longer, because it stops while a deletion is purging there.
- **Rule.** The amendment gives fresh deletions the first turn, and that holds. It says nothing about pace. The README says that the daemon pauses before a retry, but not that this slows other work.
- **Smallest repair.** Keep a "not before" time for the failed-deletion turn and the correction turn, and let the loop go on at 0.25 s. Or skip the extra second when the fresh deletion made progress. Or state it as a limit.

### F-A3C-06 · A deletion can be reported as failed when nothing failed · low · does not block

- **Place.** `purge.py`, `_live` and `failed`. The check for durable progress compares only `rewrite_segments` and `purged_position`.
- **Case 1, run.** The clean-up of units goes in batches. The commit of a batch succeeded and its reply was lost. Pending units went from 3 to 2, yet the deletion became `purge_failed`, with the surface `payload` failed and the reason `database`.
- **Case 2, run.** The step from `serving_blocked` to `purging` committed and its reply was lost. The deletion became `purge_failed`, and tier A was named as failed, although no part had been touched. The version before raised the error to the daemon and the deletion stayed `purging`.
- **Case 3, run with a state that I set by hand.** A database error came while the barrier was being acknowledged. The deletion went from `requested` to `purge_failed`, and tier A was named as failed. The version before left it `requested`.
- **Case 4, run.** The reply to a committed correction rewrite was lost. The discard is then never logged. The log says only `correction_rewrite_retry`, although nothing is left to retry.
- **Effect.** Only the report is wrong. All four cases finished without help, with nothing lost and nothing done twice. The deletion loses its place among the fresh ones. The reason `database` stays on the finished deletion. By reading, the delivery result can be given as `incomplete`.
- **Rule.** "After an uncertain commit, resume from the durable catalog and rewrite queue." The work does resume. Cases 2 and 3 also change behavior outside the amendment's rule, because the wider error handling now covers the steps before the purge.
- **Smallest repair.** Mark a failure only for an error inside `_step`. Let errors of the two earlier steps leave the state alone and only be reported. For the batch, compare the number of pending units too, or accept it as a stated limit.

### F-A3C-07 · A changed cause can stay out of the log · low · does not block

- **Place.** `purge.py`, `_corrected_vectors`, the call of `_report_failure`; `daemon.py`, `prior_error`.
- **Case, run.** A correction first failed on a damaged wrap. I repaired the wrap and made the key service refuse. The log held one line, `kind=UpmsError`, for both. An owner must repair the first and only wait for the second. A deletion does tell a refusing key service apart from other causes, through its reason field.
- **By reading.** The daemon's own line `purge_retry` also gives only the class. It is now written once while the class stays the same, so a second fault of the same class is silent.
- **Smallest repair.** Add the error's code and reason to both lines and to the comparison. Both are fixed words without content.

### F-A3C-08 · X32 does not test some of the new controller rules · tests · low · does not block

I made eleven edits of my own and ran 13 of the 23 X32 cases against each: all cases on turns, logs, corrections and wraps, the pin case, and the key refusals of E1 and A. Three edits were caught. Eight were not:

| Edit | What it breaks |
| --- | --- |
| A deferred deletion keeps the head of the queue | The stall comes back for a deletion that waits for a sender. My own case shows it: the second deletion never finished in 30 ticks. `test_deletion` does not catch it either. |
| A held worker lock counts as progress | The same rule, by another way in. |
| Productive fresh work does not return to barrier order | The order of deletions. `test_deletion` does not catch it. |
| A correction runs while a deletion is purging in its scope | The order between the two. |
| A database error in a correction leaves the tick | "Continues its other duties". |
| A database error while a failure is being recorded leaves the tick | The same. |
| A failure that comes back after success is not logged | What the repair claims. |
| The daemon writes the same class every time | What the repair claims. |

**Smallest repair.** Add the first case: two deletions, the first waiting for a sender. Add a database error in a correction with another duty behind it. The log cases can follow.

## The five questions

1. **The controller's tick.** I found no reachable state in which one failed or deferred item holds back other work without end. A deferred first deletion let the second finish after 6 ticks; in the version before, the second was still waiting after 30. A deletion held by a worker lock did not stop a correction in another scope. Within a pass the set of work is fixed, so a failed item is reached again. A deletion and a correction that shared a part, with the deletion failed on another part, ended clean. I found no skipped work and no work done twice. Ordinary deletions keep their order, but see F-A3C-05 for their pace.
   One observation: if the step of the only fresh deletion raises an error that the handler lets through, that tick ends there. Corrections, key retirement and the outbox get no turn. I forced this with a made-up error, and each of the next 19 ticks ended that way. The version before does the same. I looked for a real cause tied to one item and found none; the ones I found stop all commits anyway.
2. **Staged and retired parts.** I found nothing stale published, no survivor lost and no loop. The excluded part and its dependents are discarded when the job is bound. The next steps look for uncovered notes from the start, not only after the last scan point. A correction that commits during a batch changes the epoch, and the job is refused.
3. **Errors and logs.** The work resumes correctly after a lost reply. The false reports are F-A3C-06. The lines hold identities, tier, class and a fixed reason word, and no content. An unchanged failure gives one line until it changes, succeeds or the daemon restarts.
4. **Outside the rule.** Apart from F-A3C-05 and F-A3C-06, I found no change outside the rule. The code agrees with draft 4 on turns, on staged parts and on the requested rebuild. The README agrees with the code; it leaves out the slower pace. The new reason word `database` appears in the deletion status.
5. **Tests.** The X32 cases test what they say. All 24 supplied edits fail their named cases. The gaps are in F-A3C-08.

## What I ran

Python 3.12 and PostgreSQL over TCP, at low priority, at most six test processes. Scripts and logs are in `scratch/` of the review tree.

- The 23 X32 cases on the unchanged code: all pass.
- 12 named trials of my own on the unchanged code. Seven of them also ran on the version before (`e6ea961`): the three pace trials, the start step, the acknowledgement, the held first deletion and the forced error.
- 28 random histories of 45 steps each: short and long notes, corrections, deletions, requested rebuilds in small batches, appends, ticks, damaged bodies and damaged wraps. Each ended with a full check of vectors and keys. All pass.
- The 24 supplied edits on their named cases: all caught.
- 11 edits of my own on 13 X32 cases: 3 caught, 8 not. The supplied edit that reuses a corrected stage, on 10 random histories: caught in 2.
- `test_deletion` (38) on the unchanged code and on two of my edits: all pass. `test_restore_assembly` (44, of which 25 skipped here) on the same two edits: all pass.

One trial failed at first, because I had damaged a part that the deletion reached second. I corrected the trial and it passed. A first call of the X32 base class ran no tests.

## Limits

- I did not repeat the earlier review of the destructive part.
- I did not run whole modules that need Unix sockets, a standby or mirror, live archives, a real crash of the process, or large data. The integrator runs the socket modules.
- The replica path of an uncertain commit I judged by reading only.
- The pace figures count waits, not work time.
- The two order edits may be caught in the 25 skipped `test_restore_assembly` tests. I cannot say.
- In the deletion trials all deletions were in one scope. Corrections were in two.
- I did not open the three reference-chunker files. Text searches ran over the test folder and I copied it whole for my edits, but nothing from these files was shown.

## Answers for the record

**Material findings, including from tools I launched.** F-A3C-05 to F-A3C-08. None blocks. I launched no agents.

**Realized results or gate evidence, and null envelope.** Yes. I produced and ran developer evidence for a proposed D4 change, on synthetic notes only. I examined the turns of the controller, deferral, lost commit replies, database errors, the staged-part rule in random histories, the log lines and the strength of the tests. Within that range I found no stale vector, no lost survivor, no endless wait and no content in the log. What counted as material was the amendment's rule and the questions of this recheck. The areas I did not examine are under Limits. This is no evidence about retrieval quality, real timing or real data.

**More than one variant.** Yes. 37 code states: the subject, the version before, 24 supplied edits and 11 edits of mine. The edits are counterexamples. I selected no variant and tried no repair. I chose my edits by reading, before I saw their results. The trials were written after I had read the code and the supplied tests; three were added or changed after the first results (the acknowledgement error, the held first deletion, the shared part). The random histories used seeds 0 to 27, all reported. Synthetic cases served both to find and to check, and there is no held-out data. The author reports five product states and three states of the tests. With the earlier rounds, 37 is a lower bound for the whole line of work.

**Reliance on accepted D1 or D2 authority.** None for a consequential judgment. I judged the code against the proposed D4 amendment. So I made no search for recorded tensions with D1 or D2, and I report none searched, not none existing.
