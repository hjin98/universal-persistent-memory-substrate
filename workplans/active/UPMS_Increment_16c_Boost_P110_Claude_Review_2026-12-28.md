# UPMS increment 16c · P110: Claude review of the third round of P106

28 December 2026. Codex built the change; Claude reviewed it. Probes: `scratch/rp110-probes/probe_rp110.py`.

**Verdict: NO-PASS, for one must with a small repair.**

## Findings

**F-RP110-01, must. After a disable, an unknown mirror stays on every deletion.** If the mirror is unreachable at a start, its binding is recorded as unknown. If the owner then disables the replica, nothing replaces that entry: `observe_configured` returns at once in that mode. `_bound_secondary_copies` adds the unknown copy before any test of time or mode, and its attestation is refused.

Seen in `test_1`: with all other copies attested, three deletions stay at `purged_live`, one of them of a text captured after the disable. A restart and the mirror's return do not help while the replica is disabled. By reading, `keys.py` also withholds destruction of the unit's key.

D4 §12.6 says that a disabled or unreachable secondary's copies "leave by resynchronization's verified purge or by the owner's attestation". A dead mirror is a single likely cause.

Smallest repair in `src/upms/deletion.py`, not applied:

```diff
         if target is None:
-            copies.append(_unproved_secondary(row, role))
+            if conn.execute("SELECT replica_enabled FROM canonical.backup_config WHERE tenant_id = %s"
+                            " ORDER BY revision_no DESC LIMIT 1", (tenant,)).fetchone() == (True,):
+                copies.append(_unproved_secondary(row, role))
             continue
```

No byte goes to an unrecorded mirror, and a known former mirror keeps its own entry. On a private copy with this repair, `test_6` passes: the unknown copy shows while enabled, and all three deletions reach `managed_complete` after attestation.

**F-RP110-02, limit, older. A mirror that hangs after the check holds the commit lock.** `Core.transaction` calls `check_available()` under it. A read and a disable still waited after 8 s, although D4 §14.5 accepts a disable during an outage. The base has the same line. A restart helps: with a hanging mirror the start took 1.3 s, the disable 0.1 s. By reading, the repository scan in `_tick` has the same form. Repair both before the first live mirror.

**F-RP110-03, limit, older. A mirror exchanged while the service runs is refused until a restart.** No byte reached the exchanged store.

**F-RP110-04, limit. A failed probe leaves no reason.** `probe_mirror` swallows `OSError`. Without extended attributes the mirror stays unknown for ever, unexplained (by reading). Log the error's kind.

**F-RP110-05, limit. An unknown entry vanishes once a mirror is known.** Only an older installation with a used but unrecorded mirror could lose a copy from the list. None is live.

**F-RP110-06, wish. Two rules lack a test:** the comparison with the recorded targets in `custody_ready`, and the refused attestation of an unknown copy.

## Answers

1. The bound hash is right; the layout test equals F175. Older hashes of changed files occur only in dated records, not in a tool or test.
2. No path found that sends a payload, stage, base or WAL file before its record.
3. Start, status and inventory answered during the outage. A retry recovered without a restart; no descriptor stayed open.
4. The unknown target is shown and blocks completion; see F-RP110-01.
5. A copied store has other inodes, so it is a new target. Gate B's check ignores the attribute.
6. The challenge does not hold. D4 §14.3: "Not released: `release_unavailable`". §13.1: "Deletion status retains its ordinary release rules". The code follows both.
7. Missing state is log damage; store faults pass through.
8. Changed tests: each by a sentence.

## Closing statements

**Material findings:** F-RP110-01; F-RP110-02 before a live mirror.
**Realized results:** six probes and parts of `test_p106`, with a TCP stand-in for the log copy's Unix socket. I read the author's log summaries only. `gateb-storage.log` ends with one error (descriptor access denied); the later native B3 run passed. Not examined: other whole modules, a real stalled mount, power loss.
**Variants:** three planted faults, chosen by reading for untested rules. Two survived 15 of the 17 `test_p106` tests; the other two tests did not run. The third survived five tests and may be equivalent. One repair.
**Recorded tensions:** searched the report, Amendment 7, D4 §§12.6, 13.1, 14.2, 14.3, 14.5, 18, W-39, W-67, W-123. Found the open F-P106-01 and -02 and the challenge above. No D1 or D2 judgment.
