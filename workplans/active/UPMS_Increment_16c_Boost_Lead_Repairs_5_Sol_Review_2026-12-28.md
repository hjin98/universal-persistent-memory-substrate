# Review B85 of small edits of the lead, with the lead's answers · 28 December 2026

Reviewer: Codex. Author of the edits and of the answers: Claude (lead). The review follows the answers unchanged.

## Answers of the lead

| Finding | Answer |
|---|---|
| F-B85-01, F-B85-02 | Not accepted as musts. `close_owned_mirror` has one caller, the end of the service, and the kernel then closes what is left. A failed start of a thread or an overlap at that moment costs no copy and no answer. Open as limits. |
| F-B85-03 | Limit. The grant pays for every second attempt at most, and a removal waits for one begun write. A mirror whose stage needs more than 8 s takes no checkpoint. |
| F-B85-04 | Repaired: a stage that hangs now stops the short checks, and the three checks before a listing, a reopening and a folder sync are back. A check may still wait half a second behind one that was given up. Limit. |
| F-B85-05 | Limit, the comment is corrected. Only E1 keeps a note whole, and only there does a split leave an open border. In E2 and A the ordinary order splits notes in the same way. |
| F-B85-06 | Limit. No store has given out tokens of the older form. |
| F-B85-07 | Repaired: the closing test holds each lane in turn, the listing test also stops after a name was read, two more planted faults. |

The lead's answers to F-B85-01 and -02 stand against the reviewer's verdict. They are for a later reader to judge.

## Review

| # | Question | Judgment |
|---|---|---|
| 1 | Mirror lanes, custody, lock time and hang reporting | holds with limits |
| 2 | Longer wait after a late stage | holds with limits |
| 3 | Descriptor shutdown and a new start | does not hold |
| 4 | Whole-note batches, bounds, age sweep and `_apart` | does not hold |
| 5 | Refusal of pre-P113 continuation tokens | holds with limits |
| 6 | Tests and planted faults | does not hold |

**Verdict — NO-PASS.** Shutdown can lose the only callback that closes a mirror store. A single failure starting the new lane’s close callback is enough.

### Findings

### F-B85-01 · High · must — A failed close callback leaves the store open

**Sentence.** “Retire the target without closing descriptors that a worker is still using.” `src/upms/mount_io.py:204`. The new third callback is registered at `src/upms/replica.py:273`.

**Case and evidence.** With all lanes idle, the publication and probe callbacks finish. Starting the staging lane’s callback thread then raises `RuntimeError`. That lane has already set `_closed = True`, the countdown stays at one, and a later close cannot recover it. I reproduced this with the actual close methods and a serial thread-start stub. The store’s close count remained zero. **Repair.** Keep ownership of a pending callback until it can run. A failed dispatch must leave a way to complete it, and must not prevent the other lanes from retiring.

### F-B85-02 · Medium · must — Close calls can lose ownership of the same store

**Sentence.** “The descriptors are closed after three lanes have drained.” The handoff is at `src/upms/replica.py:250–273`, with the one-shot lane close at `src/upms/mount_io.py:205–216`.

**Cases and evidence.** I reproduced two orderings with serial stubs. First, one close detaches the store, and a second close retires the lanes with no callbacks before the first registers its countdown. All three lanes close and the store stays open. Second, the first binding probe finishes just before shutdown, while `self.mirror` is still `None`. Shutdown retires the lanes, then the probe sees the same `None` it sampled and installs the newly opened store on the retired core. Another close leaves it open. These ownership windows existed before the third lane. I found one production caller of the close method, so the overlapping-close case has narrower reach than the late background probe. A fresh daemon start builds a separate `Core` and opens its own descriptors. A worker that never returns still pins its old descriptors.

**Repair.** Give `Core` one lock and one retirement state for detaching the store, accepting a probe result, and electing the single closer. Dispose of a newly opened store if retirement won. Keep the countdown tied to the detached store.

### F-B85-03 · Medium · limit — Failed stages can keep renewing the longer wait

**Sentence.** “A learned allowance pays for one admitted stage, never for the queue.” `src/upms/mount_io.py:128`. The grant is `min(8, 0.5 + 4 × elapsed)` at `src/upms/mount_io.py:195–197`.

**Case and evidence.** A worker that never returns earns nothing. In a serial fake-clock probe, two five-second syncs produced four refusals with next allowances of `8, none, 8, none`. The first attempt stops after the first sync. The extended attempt reaches the second sync and finishes past the cap. Starting over repeats the cycle. Three successive transfers ending in a hard I/O error at three seconds each also renewed eight seconds each, with no completed write. The earlier single-call measurement could renew eight seconds even after the ten-second attempt. The whole-stage cap removes that renewal, but an aborted prefix or an error can still buy another long attempt.

**Repair.** Require evidence of completed staging progress for a grant. After an extended attempt fails, require a fresh qualifying observation before granting another long attempt. Keep the whole-stage cap and the binding check.

### F-B85-04 · Medium · limit — A staging hang is visible to its caller and can be invisible to the other lanes

**Sentence.** “One short lane for checks of pinned names. No payload read or sync uses it.” `src/upms/replica.py:276`. The check only consults `mirror_io.stalled()` at `:277–279`.

**Case and evidence.** A checkpoint’s mirror sync hangs. The checkpoint receives `replica_unavailable`, as it does for an unavailable mirror on the publication path. Once that stage is cancelled, another stage does not wait behind it (`src/upms/mount_io.py:113–119`). I reproduced that a definitely stalled staging lane still permits a fresh binding probe. By reading, a mount-wide stall can then wedge the probe lane too. Later callers can each spend another half-second there under the commit lock, before capture reaches its barrier-yield check (`src/upms/replica.py:356–362`, `src/upms/committer.py:911–929`, `src/upms/capture.py:915–920`). The protection check can still verify an earlier committed cut through the publication lane (`src/upms/daemon.py:539–575`). That verification and the ability to accept the next checkpoint are different facts.

There is also a cancellation gap at `src/upms/objectstore.py:269`, `:294` and `:301`. Removing `staging_step` removed the checks immediately before the listing, the reopen and the directory sync at those sites. For example, a close that returns after cancellation can be followed by a new directory sync. I reasoned this case from the source. The staging write at `:234`, `:249` and `:253` retains its checks.

**Repair.** Keep the three lanes, report a known staging stall separately, and fail fast on an already-cancelled probe before waiting again under the commit lock. Restore the three checks before the filesystem calls. The eight-second stage cap can miss the two-second acknowledgement **target**. I found no evidence that it extends the post-commit fence **deadline** or the key lifetime.

### F-B85-05 · Medium · limit — E2 and A split a later note that fits in an empty batch

**Sentence.** “Take each whole, in the same span order and batching as the sweep.” `src/upms/index_jobs.py:1226`. The split can come from either the remaining span count at `:1227–1231` or the byte cut at `:1237–1238`.

**Case and evidence.** With four span slots, a reached three-span note followed by a reached two-span note yields a three-plus-one batch in E2 and A. With six byte units, two notes of two two-unit spans each split the same way at the byte bound. I reproduced both using the checked-in selection statements with synthetic spans. E1 deferred the second note in both cases. I found no new overflow. The existing lone-long-span and E1 file-sized-note exceptions still apply (`:692–729`). `_apart` still isolated the first failed note on its first retry and one span on the next in the probe. By reading, the priority batch advances no age-sweep seek point (`:1338`, `:1562–1569`), and the reserved age lane still has a route to the older work (`:1040–1064`). I did not measure fairness under load.

**Repair.** Look far enough into the next eligible note to tell whether it fits. Defer it intact when it fits an empty batch. Keep the existing oversized-note and retry-isolation rules. The split breaks the stated repair. I did not establish a missing retrieval answer or a separate ratified whole-note requirement for E2 or A.

### F-B85-06 · Low · limit — An old token can get a false reason for a safe refusal

**Sentence.** “Older tokens retain their combined comparison.” `workplans/active/UPMS_Increment_16c_Boost_P113_Report_2026-12-28.md:10`. The later lead review explicitly supersedes that behavior at `workplans/active/UPMS_Increment_16c_Boost_P112_P113_Claude_Review_2026-12-28.md:11`. The code takes the presence of `h` to mean a split fingerprint (`src/upms/overview.py:722–731`, `:1228–1236`).

**Case and evidence.** An authenticated pre-P113 hit-bearing token with a combined hash can receive `hub_projection_changed` when the hub and hits are identical. The comparison establishes that the fingerprints use different inputs, so it cannot establish that the hub changed. The refusal itself is safe. I reasoned this from the code and the two reports. Under the brief’s premise, there is no deployed old store issuing these tokens. **Repair.** Give this fingerprint layout a version and refuse an unsupported layout with `position_unsatisfied` and a token reason. Keep `hub_projection_changed` for an actual change in a comparable hub projection.

### F-B85-07 · Medium · limit — The tests miss staging shutdown and a genuinely partial listing

**Sentence.** “A short binding probe owns its descriptors during shutdown.” `tests/review_mutants.py:22063`. The linked test parks only the probe (`tests/test_p111.py:203–231`). “A listing that stops midway withdraws no copy” is tested at `tests/test_p111_round3.py:464–478`, but the injected error happens before the scanner records any observation.

**Cases and evidence.** A wrong program can call the staging drain callback immediately even while its worker is using the store (`src/upms/replica.py:273`). The probe-only shutdown test still passes because staging is idle in that test. A wrong catalog can preserve the unknown-copy entry after an empty failed scan but withdraw it after a failed scan that already found one recognized artifact. The new listing test exercises only the empty failure. It does distinguish the registered `True`→`False` fault at `src/upms/replica_backup.py:327`. The moved-repository test directly exercises the changed-path refusal at `:278–279`.

One changed line has a clear witness: routing staging back to `_secondary_io` at **`src/upms/mirror.py:45`** would fail `tests/test_p111_round3.py:60–81`. The test waits until publication is parked on the commit lock, then requires a distinct transaction stage to pass while that lock is still held. These are source judgments. I did not run the tests or mutants.

**Repair.** Park a staging worker during shutdown, drain the other two lanes first, and assert that close happens exactly once after staging returns. Inject a listing failure after the scanner has recorded a recognized artifact, with an unknown copy still present.

### Scope and closing answers

**Material findings.** F-B85-01 and F-B85-02 block the review. The probes also established repeated long waits after failures, a staging stall invisible to the short probe, and avoidable note splitting in E2 and A. No agents ran. By source tracing, checkpoint capture and both lifecycle staging paths use the new lane (`src/upms/capture.py:952`, `src/upms/lifecycle.py:552,598`). Ordinary capture and prepared-opening preflight stay on the publication lane (`src/upms/capture.py:896`, `src/upms/lifecycle.py:410`). I found no reachable same-unit publication or purge race introduced by that split. Publication rechecks the live reference under the commit lock, purge works from canonical deletion units, and expiry preserves the committed and lifecycle runs it sampled.

**Realized results and null envelope.** I read the three supplied diffs, both named Claude reviews, the relevant P110–P113 and P93 report excerpts, the local `AGENTS.md`, the applicable D1 1.22 and predecessor D4/evidence passages, and selected conformity records. I read the named source and test paths and traced their callers through `capture.py`, `lifecycle.py`, `committer.py`, `daemon.py`, `logged.py`, `barrier_times.py`, `purge.py`, `deletion.py`, `secondary_custody.py`, `replica_backup.py` and `resources.py`. I used file searches, numbered reads, SHA-256 and short serial Python probes with fake clocks, inline callbacks and synthetic span rows. One probe stub initially dropped callback arguments. I corrected it and reran that check. I prepared no gate evidence and ran no test module, suite, mutant campaign, database, service, device or mount operation. The excluded reference files, live concurrency and I/O, process restart, deployed token replay, credentials, external files and network were outside the review.

**Variants and lineage.** Two staging designs were compared: P111 round 3’s single-call measurement by diff inspection and the lead’s whole-stage measurement by inspection and probe. I tested one delivered batch implementation across three tiers, two bounds and two retry levels. I inspected one delivered token implementation. No product variant was built or selected after seeing results. The supplied index diff contains the P113 peer walk and no batch-fill hunk, so I located the lead’s fill in the checked-in source using F-RP112-08.

**Accepted authority and recorded tensions.** I searched the local file inventory, ratification names, semantic history, conformity records and P111–P113 reports for the relevant clauses and earlier objections. The exact D4 0.86, Evidence 1.90, seven amendment texts, Core 6.35, Annex 6.33, Profile 0.61, D2 1.18 and their newer ratification records were absent from this copy. The on-disk `AGENTS.md` lists the older baseline. I used the brief’s authority list and treated predecessor passages and review quotations as supporting evidence. I found the prior distinction between the acknowledgement target and the post-commit deadline, the recorded unfinished-fence versus unreadable-log tension, the older release-exposure challenge in F-CJ-05, and the P111 warning about a physical backup path that stays the same when its disk disappears. None was independently resolved here. I raise no new **SERIOUS CHALLENGE** to the ratified text.

| Reviewed diff | SHA-256 |
|---|---|
| `scratch/mirror.diff` | `cb3fa8b2a223ab7217a3262d880537080a13c825ba28d061e733051199705b74` |
| `scratch/mirror-tests.diff` | `56592e5c584a297b615406165699028f99dcfa6006bf64f8cc5cfc2ab39b68d0` |
| `scratch/index_jobs-lead-and-p113.diff` | `146f5cf93206a03d73bb8ce1099068a60bcbb5dbf70fd5476bdd766d4a9664fd` |