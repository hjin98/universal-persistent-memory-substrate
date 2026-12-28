# UPMS increment 16c · P106 · Review

28 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Codex built the piece.

**Verdict: NO-PASS.** Three musts. The repairs are in `scratch/rp106-probes/repairs.diff` (+27/−10 lines with F-RP106-04), tried in a private copy, not applied.

## Must

**F-RP106-01. The mirror's identity changes when nothing was replaced.** `ObjectStore.custody_locator` uses the device number. Linux gives device-mapper, NVMe and network file systems that number when it finds or mounts them, so a reboot can change it. Probe p1 starts the service again with only that number changed. The mirror in use is then also a "former" mirror. A later deletion never reaches `managed_complete` unless the owner attests that the working mirror is destroyed. Repair: a random mark kept in the store, with the two inode numbers.

**F-RP106-02. A new standby that fails is never recorded.** The binding is committed only after the log copy and the new standby have answered. Probe p2: a full clone is configured, does not come up, and another clone takes its place. The first clone holds the wrapped keys, and no deletion lists it. This breaks the new sentence of D4 §12.6. Repair: record the binding first in `retry_replica`, as a local commit.

**F-RP106-03. After one restore the repository in use is named as a lost copy.** The history changes, so the same repository counts as former. Probe p3 (restore record inserted by hand): the deletion of an older unit gets an "unreachable" repository copy, although the repository is bound, reachable and empty. No program step ends it. Repair in `_bound_secondary_copies`:

```diff
-            if not former or restored is None:
+            if not former or restored is None or role in current and current[role].target == target:
```

## Limits

- **F-RP106-04. The pin (F-P106-04).** Left at 49, it turns `tests.test_restore.SourceVersionStage` red: 10 tests, 8 failures and 3 errors counted with subtests. The base passes, and with 50 all pass. The stage has no caller in the product, so no live route breaks. 50 is right: the stage runs at schema 44, before the new table. Change it before the merge.
- **F-RP106-05. A former standby never ends.** It is listed for every later unit (p8) and for units purged before it existed (p4). After one replacement no deletion ends without an attestation of its own. The program cannot know that the old server stopped receiving, so listing is the safe side. The owner should decide, before the first live standby, whether one attestation per target may end it from a stated time.
- **F-RP106-06. Untested claims.** Seven of my twelve faults survive the five W-123 tests that I could run: `history_ignored`, `any_epoch_counts`, `purge_with_other_target`, `standby_has_cut`, `former_residual_not_attestable`, `pending_cut_moves`, `history_not_stripped`. An eighth, `history_not_carried`, needs the restore test, which I could not run. `standby_has_cut` matters most: it gives the former standby an end that nobody proved.
- **F-RP106-07. Form of the frame.** `secondary_binding` and `secondary_history` are in neither the table of D4 §14.1 nor the entry form of §14.2. No reader refuses them. The text needs one line.

## Answers

1. **Rule.** Two replacements, a return, a waiting or scheduled deletion and a staged redaction work. Missing: F-RP106-02, and a new server at the old address (first challenge).
2. **Exclusions.** On the safe side, by reading. Unknown positions are listed. Proofs count per target and epoch.
3. **Too much.** Three rounds of disable and enable with one mirror make no new epoch (p7). A store without a second copy sees nothing new and pays one look-up per logged operation (p5).
4. **Log.** By reading: a void keeps the history, a failed append sends it again, and replay ignores known epochs.
5. **Schema 50.** Migration and contract are sound by reading. The table holds digests of addresses and paths, no content.
6. **Challenges.**
   - *F-P106-01 holds.* The code sees no replacement at the old address, and no text says what makes a standby the same one. The owner decides whether each standby carries a unique name that UPMS checks, or whether the owner declares a replacement.
   - *F-P106-02 holds.* Nothing that survives names the target, though an archive restore leaves an open unresolved-copy entry. The owner decides whether that question also covers standbys and mirrors, and whether a binding gets its own log kind, written at once; today a proved restore can also miss a binding that no later operation carried.
7. **Size.** `smaller.diff` drops the field on the enable entry (16 lines out, 3 in) and passes the five tests. The `log_copy` role, the repository's tenure (which also repairs F-RP106-03) and `former_secondary_targets` could go too. The smallest form I would accept: the table, tenures of standby and mirror, the listing, proofs per target, the repository on inventory rows, the history field.
8. **Older tests and faults** follow the new rule. Twelve older mirror cases pass, with and without the repairs.

## What ran

Unix sockets are blocked here. The probes used a file in place of the log service. Not run: the archive restore test of W-123, the upgrade and migration modules, a real reboot, a real restore, whole modules.

**Material findings:** F-RP106-01 to -07. **Realized results:** eight probes and the runs above, on disposable fixtures. **Variants:** two repair trees and twelve faults, chosen by reading; probe p3 was corrected three times before it ran. **Tensions:** no judgment relied on D1 or D2. A word search in the active workplans found none.
