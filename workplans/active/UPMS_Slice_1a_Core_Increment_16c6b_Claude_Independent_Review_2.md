# Review of increment 16c-6b, round two

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI).
- **Subject:** branch `upms-increment-16c6b` at `345e2612030f66f27e753096ca45bd73366ce2e0`. The diff against `93f1aa8` is in `src` and `tests`. The first-round record is at `5113cc3`.
- **Protocol:** SSDP 7.2.1. **Authority:** as in round one.
- **Verdict: PASS with recorded limits.** Both blocking findings are closed. One new finding does not block (F-16C6B-R2-01).

## Round-one findings

- **F-16C6B-01: closed.** The migration now keeps `continuation`. Resume ignores it for a predecessor rendering. A shared join finds the segment for deletion and correction. Rerun of `rt_win.py` (`Windows`, three cases): after the upgrade and the deletion's purge, no vector of the rendering stayed on disk. Surface A reported `complete`. Appends after the upgrade rebuilt the rendering from window 0, and every window was served.
- **F-16C6B-02: closed.** The set-based read uses the 16c-6c validator. `rt_elig.py` with 60 populations each:
  - Malformed rows: 1,440 calls, no extra or missing record, and no exceptions in either path.
  - Well-formed rows: 1,440 calls, no difference.
  The `authz.py` merge proof itself was not rerun.

## Limits from round one

- **L1: closed.** With a later review that approves the same binding, detection ran for a span deferred under the earlier restore. The later review was an inserted configuration row, not a real second restore. Sol's test uses a real one.
- **L2: closed.** A redacted revision keeps the deferral, and detection then tagged it `en`.
- **L3: replaced by F-16C6B-R2-01 below.** The record growth is bounded now.
- **L4: closed** by the same change as F-16C6B-02.
- **L6: closed.** Read in the code and checked in isolation. A plain `zh` tag on a Han span records the resolved script (`Hans` or `Hant`) in the log entry, so replay gives the same script. Ambiguous text (`Hani`) keeps the old script. `chinese_script` gave `Hans`, `Hant` and `Hani` on three samples.
- **L5:** unchanged. It is an open authority question.

## New finding

### F-16C6B-R2-01 (Medium, does not block): two transient failures stop detection for a span for good

- **Where:** `src/upms/deferred_language.py:165`.
- **Cause:** a transient failure (`kms`, `key`, `key_deadline`, `payload_io`) gets one retry after 30 s. A second one sets `language_retry_at` to `infinity`. No other code clears it except a correction.
- **Reproduction:** `rt_win.py`, `Deferred`: two runs fail with `payload_io`, then the payload is readable again. The span stays `und` and deferred, and later runs never take it up.
- **Effect:** a key-service outage longer than about 30 s can leave reviewed spans on the fallback analysis for good. Answers stay correct and say "n-gram only". The owner can correct the tag by hand.
- **Broken rule:** D4 8.3 (detection runs once the review approves the binding).
- **Smallest repair:** for transient reasons, back off without end (for example, double from 30 s up to one hour). Keep `infinity` for integrity failures only. Or clear `infinity` for transient reasons when the daemon starts.

## Other checks

- **Cached embedding-version hash:** `identity` is now a `cached_property` on a frozen dataclass without slots. For both versions, the cached value equals the old formula on repeated reads. A changed copy gets a new value. `asdict` and equality are unchanged. No answer changes.
- **Migration 0036 edited in place:** this does not matter for an instance, because no instance ran round one. Only local databases or archives made by round-one code would carry the old 0036. Sol reports that the digest check refuses such a database. Discard those files, and name the edit in the change map.

## What ran and what did not

- **Ran:** `rt_win.py` (four cases) and `rt_elig.py` (two cases) over PostgreSQL on loopback TCP, one process at a time, with `nice -n 19`; one direct check of the version hash and `chinese_script`.
- **Did not run:** the regression suite, Sol's mutants and timings, the merged tree, a real second restore, a key-service outage, and Sol's new tests.
- **Variants:** one code version (the subject). The well-formed and malformed permission populations were inputs, not variants.
- **D1/D2 tensions:** none searched. No judgment here relies on D1 or D2.
