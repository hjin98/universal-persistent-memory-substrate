# Increment 16c · Boost P55, step 1: one clock for keys and opened content

26 December 2026 · SSDP 7.2.1 · D4 design, no code · Written by Claude (AI, Opus 5.6) · **PROPOSED, not reviewed.** Base F120. Text: Amendment 15 draft 11 (D-227); core Amendment 1, question 4 (D-223).

## 1. The gap

A syntax-tree search over `src/upms` (without `gateb*`, `crypto.py` and the upgrade image) finds **77 calls** that ask for a key, seal, open, or read a stored result. **22 look at a deadline, 55 do not.** 13 of the 22 were found by the search, 9 by reading: there the caller hands in a lease. The worker comes on top.

| Process | Calls (checked) | Today | Text | Met |
| --- | --- | --- | --- | --- |
| `upmsd`, shared code | 65 (22) | Reads, hub lines, index and vectors check. Stored results, stages, key creation and seals in a commit do not | "Before each use, and again after each wait" | in part |
| Archive, backup | 4 (0) | `_check_cut` unwraps **every** data key first and holds all to the end | "in every process, restore, archive and upgrade included" | no |
| Restore | 5 (0) | Payloads are opened right after the unwrap, no time taken | same | no |
| Upgrade | 3 (0) | Same. A time refusal would say `reason: payload_unavailable` | "use `schema_unsupported{reason:key_deadline}`" | no |
| Index worker | 24 lines | Each use is checked and a watchdog ends the process. But a batch **renews** leases and keeps what it built under earlier ones | "keeps the earliest of its attempt deadline and its applicable input deadlines" (core §14.2) | no |
| Language helper | 1 (among the 65) | Gets text by pipe; limit set before the unwrap | same | but for the clock |

**No boundary checks:** SQL commit (`Committer._transaction`), log append, payload publication, finished answer (`Delivery.read`, `_size_only`). The key cache takes its time after the unwrap, so a slow key store adds life, and it installs late replies.

## 2. The clock

`CLOCK_BOOTTIME`, as in `hostcheck.py`. Keys and copies use `time.monotonic` today, which stands still during sleep. Probe here: 200,000 reads never went back; a second process reads the same scale, so deadlines sent to the worker stay valid. A failed read raises `OSError`, and the check refuses. Tests inject the clock as now (`KeyCache(clock)`, `Worker(clock=…)`) and can make it jump or raise. They cannot fake SQL time or a real suspend. Timers do not count sleep, so they only tidy up; their waits are cut to 5 s. Barrier, budget and send times keep their clock.

## 3. The design

**One `Attempt` in `crypto.py`, carried in a context variable**, as `_READ_SINCE` is today. Its deadline is set at the first covered act, 60 s ahead.
- `take(until)` accepts a key or cached copy: it checks, then lowers the deadline to the input's. A late reply is refused and not cached.
- `check()` refuses with `payload_unavailable{key_deadline}` at the deadline or without a clock.

**Checked** at hand-out: the key cache, `open_wrapped_key`, `seal` and `open_sealed` (before and after). That covers the 77 calls without changing them. At acceptance: last step before COMMIT in `_transaction`, the `admission` hook of `log.append`, the `admit` hook of the object store. At completion: in `Delivery`, once text and sizes are fixed. Loops that wait between two hand-outs call `check()` where they now call `lease.use(clock)`.

**Scope:** one request, background step, log entry being resolved, index job, or unit of a long check. An inner scope joins the outer one. Only work that uses nothing opened outside it may have its own: a unit of a long check, or a transaction that only cancels a right or records a failure. These places are listed and tested. A covered act outside any scope is refused.

**Cached copies** with under 15 s left are refreshed first; otherwise an entry of 59 s would leave a whole answer 1 s. If the key store is down, the live entry is used (KMS-1).

**Replaced or deleted:** the `Lease` deadline arithmetic (about 100 lines in 17 files mention it), the second opening in `open_copy`, `renewing`, the reopening in `_eligible_vectors`, and the renewals and replays in `worker.py`. Reopening one copy cannot give the rest of an answer new time. Revocation stays.

**Compared, by reading only:** (a) this; (b) the same object as an argument: more visible, but new signatures around 55 calls; (c) more checks at callers: the deadline is still lost once a function returns text, which is today's fault.

**Weak points.** The context variable hides a dependency. One deadline for all inputs is stricter than the text if an unrelated input ends first. An instant remains between the last check and the COMMIT message; I take the passed check as the admission.

## 4. Special cases

- **Archive content key, recovery private key:** they use `pyrage`, never the functions above, so they are exempt without code. Unit keys in an archive are not exempt.
- **Finished answer:** nothing looks at key time after the completion check. Rights and fences stay.
- **Commit accepted in time:** the check precedes COMMIT and the wait for the standby. Nothing later raises for time.
- **After a proved log entry:** a late commit starts its own attempt and first reopens the staged text. Until then the entry stays unresolved with its binding.
- **`--reissue`:** most `payload_unavailable` become "replacement lost, set aside". `LeaseEnded` already passes through, so the refusal keeps that type. **Upgrade:** `_as_refusal` must give `key_deadline` as the reason. **Lost-part check:** `purge.py` already keeps segment and job.

## 5. Slices, in order of worth (lines estimated)

| Slice | Lines | Files (`src/upms`) | Evidence |
| --- | --- | --- | --- |
| 1. Archive check opens one key at a time | +10 / −10 | `archive` | U5 (archive) |
| 2. Clock, `Attempt`, caches, late replies | +80 / −35 | `crypto`, `segment_cache`, `committer`, `lexical`, `index_jobs`, `worker`, `release`, `language_worker`, `deferred_language` | U1, S-7, ENC-1 (e)(i), KMS-1, C-15-4, -10, -11 |
| 3. One deadline for an index batch, checked at its publication | +25 / −70 | `worker`, `index_jobs`, `daemon` | U3, W-41, C-3.2-10 |
| 4. Checks at every hand-out, scopes | +45 / −90 | `crypto`, `daemon`, `logged`, `reads`, `coordination`, `hub_storage`, `index`, `e2`, `similarity`, `restore`, `physical_restore`, `upgrade_source` | U1, U5, U10, C-9.6-1a, -5a |
| 5. Acceptance and completion | +25 / −5 | `committer`, `logged`, `capture`, `delivery` | U2, U3, U7 |
| 6. Refusals | +15 / −5 | `upgrade`, `restore`, `capture`, `deferred_language` | U8, W-58 |

Sum about +200 / −215. U9 needs tests only. U10 with a real host sleep needs the owner.

Slice 1 ends the longest hold: archive and checks took 42 s for 2,000 large records, and the scaling report expects 0.5 to 1 h at 100,000. Slice 2 ends the unlimited hold during sleep, slice 3 that of long batches. Slice 5 waits for P49U (`delivery.py`); 3 and 4 change a few lines of `daemon.py` (P54X). `recovery_log.py`, `backup.py` and `keys.py` stay untouched.

## 6. Amendment 21 later (not ratified, nothing built)

The same object would also hold the subjects and epochs it took, and `check()` would refuse those that a barrier withdrew. Its "one private act" is what one `check()` allows. No slice would be undone.

## 7. Questions and limits

**SERIOUS CHALLENGE SC-P55-01** (D4 §15 "Covered"; core §14.2 "uncommitted derivative"). The text does not say whether a bare verdict ("opened", "equal", a count of failures) is a derivative. If it is, a check over many units must end within 60 s of its first key: no archive could be verified at full size (§14.5, BK-1), and no large restore or upgrade could finish. The text calls this "not settled" for upgrades only. Proposed: "A verdict on an opened copy that carries none of its content, bound to the identity and digest of the sealed bytes, is not a derivative." Slices 1 and 4 assume it.

**For the lead.** (1) May the staged text of a proved log entry be reopened as "stored content under its commit rule"? I assume yes; otherwise a restart could not finish a write. (2) May the time refusal go to the client, without a second attempt inside `upmsd`? I propose yes.

**For the owner.** Very large notes in dense scripts may never enter the exact index, since a batch can no longer renew. Probe, synthetic text, one run each, load 18: 10 MiB English 23 s; 3 MiB random Chinese 23 s, so about 75 s for 10 MiB if linear. The ratified limits accept this ("Missing search work stays unevaluated"). Splitting such a note over several segments needs a new text.

**Not measured:** embedding batches (a comment in `worker.py` says 39 s for one first split), rotation of a large scope in one transaction (unwrap and wrap alone: 42 µs a key), how many tests call inner functions without a scope, a real suspend.
