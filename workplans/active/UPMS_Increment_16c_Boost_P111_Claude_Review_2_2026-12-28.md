# Review 2 of P111: slow or busy secondary storage · 28 December 2026

Reviewer: Claude. Author: Codex. **Verdict: NO-PASS**, for F-RP111-07 alone. The musts of round 1 are cured. I found no way in which the new split loses an acknowledged copy or reports one removed that is there.

## Findings

**F-RP111-07, must. On a slow mirror a correction or redaction never commits.** `_stage_payload` writes and syncs a new stage inside the transaction, with 0.5 s in all. A late stage is deleted, and the next attempt seals new bytes, so no attempt helps the next.
- *Seen (model, real stores):* 0.3 s per sync: 0 of 10 stages; old code 10 of 10. Same ciphertext repeated, only first syncs slow (1.5 s): 0 of 10.
- *By reading:* the log entry already exists. `_resolve_before` takes it before every later entry, so deletions wait too.
- *Why must:* the order names 1 to 3 s per sync under load as healthy, and allows a refusal only if a repeat cures it (§§14.2, 14.3). No test of the slow doubles has a correction.
- *Repair:* keep the late stage (an unused one expires) and reuse its ciphertext for the same entry. With the stage kept, the model finished at the third try. The lifecycle part is a sketch, not run.

A checkpoint's text depends on its position, so this does not help it: a limit to state to the owner. All repairs: `scratch/rp111-probes/repair2.diff`.

**F-RP111-08, limit.** `_publication` takes the commit lock, then asks once for the work lock. If the 60 s sweep holds that lock, the transfer of that file is thrown away (shown). Repair: `producer` first, then the commit lock (one line, tried).

**F-RP111-09, limit.** While the current repository is busy or hangs, attestation for a *former* repository is refused (shown; W-123). Repair: compare with `observed_target` (one line, tried).

**F-RP111-10, limit.** A name given in time is still removed if a later step is late. If that step has just consumed the stage, the mirror has neither (shown). The primary's copy repairs it, so loss needs a second fault. Repair: undo only if the link itself was late (6 lines, tried).

**F-RP111-11, wish.** No planted fault covers the new purge proof (binding, epoch, units).

## The questions

1. **Cured.** 3,000 MB: 7.7 s; old code 7.2 s. Load model with 1, 4 and 8 clients: no refusal in 249 captures; with 0.1 s more per sync, 0 of 26. A busy target refuses attestation.
2. **The split,** by reading:
   - *Purge:* names need the commit lock and a live reference, so none returns after the proof. Binding, epoch and units are compared again.
   - *Capture:* another binding refuses; a disable passes without the mirror.
   - *Sweep:* the cutoff is taken under the lock and does not go back with the clock.
   - *Repository:* rows precede bytes; a disable stops the name; `.physical` excludes a second tick.
   - *Small gap:* custody reads its known names after its scan. A rotation in between leaves a row for a file that is gone, for up to 7 days.
3. No deadlock or lost wake-up found. All calls made under a lock use the short limit.
4. The standby deadline says nothing false: only an answered, equal head counts. It relies on psycopg's private `_WaitTimeout`.
5. The changed tests follow the moved lock and are not weaker. Three faults of mine (no limit on naming, late stage kept, refused admission ignored) survived the 38 tests that run here. The lead should plant the first and third on the database tests. Those allow 4 s, so the first may survive there too.
6. F-RP111-07 removes the undo in `stage`; F-RP111-10 narrows the other two.

## Closing statements

- **Material findings:** F-RP111-07.
- **Realized results:** the probes above, 38 unit tests, 5,132 anchors. Not examined: database tests (no Unix sockets here), live or network mounts, power loss. All but the 3,000 MB runs use models.
- **Variants:** four repairs. My first load probe used the data lane for the commit check, unlike the product; I corrected and repeated it.
- **Recorded tensions:** no judgment rests on D1 or D2; none searched.
