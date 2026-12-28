# P71 · Claude review of the build of Amendment 18

26 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6), cross-family; Codex wrote the code · Merged state F152 · Probes: `scratch/rp71-probes`

**Verdict: NO-PASS, for one must.** I found no path that serves the original after the first commit, or the waiting text early.

## Findings

**F-RP71-01 · must · A removal is confirmed while the opening worker holds the text.** `opening.py:264-280` opens the whole payload without enrolling as a reader. Amendment 21, Text 3: "Register each holder before it can receive or open a covered key or protected content". Probe `rp71_holder`: with the worker paused in the last check, a further redaction was confirmed after 0.45 s while the text was still held. Enrolled through `committer.reading()`, the confirmation waited. *Repair,* an estimated 5 lines: let `next_revision` return the home scope and enrol `(scope,)` from before the snapshot of the step that opens the payload until the text is dropped. By reading, the older language worker (`deferred_language._outputs`) has the same gap.

**F-RP71-02 · limit · The plan is made again for changes that did not touch it.** `lifecycle.py:530` compares the scope's evidence epoch. Suppressing another note was enough (probe a).

**F-RP71-03 · limit · The reason goes stale.** After `disk_reserve` ended, batches went on and the status still said `disk_reserve` (probe b). *Repair:* reset it to `queued` in the batch's commit, except `check_failed`, which steers the rebuild. I advise this before acceptance.

**F-RP71-04 · limit · A false "not found".** If the note opens between the refusal and its answer, `delivery.py:567` tells an entitled reader `not_found_or_unauthorized` (probe c). A retry heals it. *Repair:* `release_unavailable` when the state is `open`.

**F-RP71-05 · limit · A stuck note costs work without end.** The loop waits 0.5 s between looks; the text allows 60 s. At 182,909 spans one look took 0.34 s, inside `processing.capture()`, which defers ordinary index work. *Repair:* back off per note up to 60 s.

**F-RP71-06 · limit · Language or class filters unpack the whole plan inside the search budget.** `search.py:820` runs first. Unpacking took 0.29 s; the orientation class has 0.2 s in all. By reading, such a search evaluates nothing while the note waits.

**F-RP71-07 · limit · `open_span` disables the seek index of step 26.** With 600,000 spans, reading the newest record took 77 ms instead of 6, a 256-span seek 108 to 178 instead of 8 to 9. Index workers use such ranges.

**F-RP71-08 · limit · The staged text can miss the mirror.** By reading: if a pending redaction commits after a replica was switched on, `_publish` does not repeat `mirror.stage`. This needs an outage.

**F-RP71-09 · limit · A plan value that the table refuses** stays `queued` and is only logged (probe e).

## Questions

**1.** Otherwise yes, by reading and the 22 opening tests that ran (one skipped: Unix socket).

**2.** The path counts. D-223 reopens if "the first step alone misses 2 s at 10 MiB", the amendment puts the second plan into the first commit, and I-5 judges the acknowledgement. But 2.93 s was one run at load 31 on 32 threads. At load about 9, two runs each:

|Case|Acknowledged, s|Commit call, s|
|---|---|---|
|Plan once|1.04, 1.05|0.08|
|Made again, one span changed|1.61, 1.64|0.63|
|Made again, no span changed|1.56, 1.61|0.63|
|Patched, one span changed|1.32, 1.37|0.30|
|Patched, no span changed|1.08, 1.11|0.12|

So question 1 is not reopened yet; I-5 on the idle qualified host decides. *Cheapest way:* keep the text-free rows, ask for spans whose `analysis_generation` moved, replace those and pack again. An estimated 15 lines; it fits the text. I did not compare the patched plan with a full one: add that test. Planning outside the lock does not shorten the acknowledgement; a typed conflict needs a new sentence. During the commit call every other commit waits, including the release record of each answer.

**3.** No command gives the text out. An archive holds the sealed payload and the opening row (§14.5). Shortest sentence for W-93 (c): "Every other read: the state, no byte of the text."

**4.** Notes take turns. A long save beside a waiting purge was not rolled back (one run each way). `upms status` gives number and reason, not which note.

**5.** Can go, about 45 lines, not built: `Turns` (`opening.py:29-52`) for the existing `FairLock` (one test changes); `_copy_spans` (`lifecycle.py:725-744`) for `project` and `insert`; the second disk check (`opening.py:298-303`).

**6.** Only signatures differ from the author's diff. The one loss is F-RP71-01.

**7.** The faults fit their claims by reading; I did not rerun them. Gaps: `project` checks values it has just built, so its origin test fails only under a patched `_mapped`; the turns test never uses a real capture; absence is tested on the internal outcome, not the answer.
