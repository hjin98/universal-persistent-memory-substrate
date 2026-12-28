# P67 · Claude review of Amendment 21 in code · 26 December 2026

Reviewer: Claude (Opus 5.6), not the author. State: F142. **Verdict: NO-PASS**, two musts. No path was found on which removed text leaves the service.

## Findings

**F-RP67-01 · must · The check begins at the opening, not at the snapshot that authorized it.**
Place: `reads._text`, `coordination._open`, `hub_storage.read_event`. `read_check` is taken when the opening starts. A read with a snapshot from before the deletion that opens after it passes. The drop comes before the commit, so a read between the two puts a key back.

Real requests (`probe_rp67.py`):

| Cut | F142 | With the repair |
| --- | --- | --- |
| `expand`, `get_history` paused between snapshot and opening; the deletion is acknowledged (`serving_blocked`); then resumed | The removed text is unwrapped and opened **after** the acknowledgement; for `expand` its key is cached again. The caller gets `release_revoked` | Nothing opened; `not_found_or_unauthorized`, or the history row "deleted" |
| `get_overview` reads a line between a correction's drop and commit | The page after the commit uses the hub key from before it: 0 new unwraps | 1 fresh unwrap |

Against: core §9.4, "cannot be newly opened"; D4 §15, "a fresh authorized unwrap ordered after the barrier"; W-90 R2, "also from an old snapshot".

Repair: `KeyCache.reading` is this check, but only the overview uses it, and starts it after the right. Take the count in `Delivery.read` **before** `release.hold`, build under it, and treat `KeyWithdrawn` as `Reassemble`. `variant-reading.diff`: 12 lines added, 12 removed. With it, committer, lifecycle and release tests pass (82, 2 skipped), and 22 selected overview tests. Still to do: `capture.add_rendering` and `lifecycle.prepare` open text outside `Delivery.read` and need the same wrapper.

**F-RP67-03 · limit · No P67 test covers the wiring.** With `current` removed at all three call sites, all six P67 tests pass (`nowire.txt`). Add the cuts above.

**F-RP67-05 · limit · A correction finds other scopes only through segments.** From reading: a rendering in another scope that no segment holds yet does not bring its scope into the fence, so a `committed` right over it could still be sent. Not reachable now: the schema allows one human and one scope per tenant. A second scope needs the scopes of the target's renderings too (about 4 lines).

**F-RP67-06 · wish · Smaller form.** After F-RP67-01, `open_copy` can ask the running read itself. `read_check` and the `current` arguments then go: an estimated 10 to 15 lines, not built.

## The challenges

**1. F-RP67-02 · must · A removal is confirmed while a daemon read holds the text.** Holds; no D3 decision is needed. Text 3: "Register each holder before it can receive or open a covered key or protected content … This applies even without a lease." Its case table names "Daemon thread as holder". The owner's page says: "The service confirms only after … affected parts clear their material or exit." My paused `expand` held only its authorization when the acknowledgement came, after 0.16 s; `test_X9_material_change_after_assembly…` (rerun, passes) gets it with the page already built. Discard before release keeps the text inside, but the confirmation is untrue.

Smallest repair, an estimated 25 to 30 lines, not built: a table in memory of rights being read, entered in `hold` under the commit lock and removed when the attempt has dropped its content; the barrier's wait counts them. The exit of `upmsd` clears its threads, so no row is needed. The two paths outside `Delivery.read` register too. Cost: a slow read delays the confirmation, past 2 s as `barrier_deadline_failed`. I advise against new wording: it would weaken what the owner voted for, and only the owner could make it.

**2. F-RP67-04 · limit · Lost commit reply.** Does not hold as a danger; the proof is incomplete. "Resume those acts only after proving that the same cut rolled back." While the original transaction is open, the second connection reads the old epoch (probe: 0, then 1). From reading, no removed text follows: rows are filtered by the current snapshot, the older right is fenced, and a retry is decided by the request's own row. It takes a connection lost while the server still commits. Simplest proof: before reading the epoch, take the tenant's `upms_meta.committer` row `FOR SHARE` with a lock timeout. The original holds that row until it ends (shown). About 3 lines.

## The other questions

- **Live readers.** A unit's key is dropped only for its own removal. For shared keys (from reading), a search or overview is assembled again because the epoch moved, and a worker's attempt was revoked anyway and retries. The reason is true. Frequency was not measured.
- **Merge.** F142's product code equals P67 byte for byte. Nothing is lost.
- **Faults.** All nine fail as named.
- **Cost of scopes.** One segment lookup for each correction; one update and one polling query for each scope.

## Not examined

By running: search at the first cut, workers, restore, replay, the replica, and the whole deletion, index and worker modules.
