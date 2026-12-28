# UPMS P104 · Review by Claude

27 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Builder: Codex. Rules: D4 0.86 with Amendments 1 to 4, 6 and 7.

**Verdict: NO-PASS.** One must, repaired in a few lines.

## F-RP104-01 · must · a named survivor that is deleted later breaks the answers

`deletion._restricted_now` looks up the effect of a surviving tagged record in today's descendants (`surviving[ref][1]`). A purge deletes the `declaration`, `coordination` and `rendering` rows that lead to it. After the survivor's own deletion and purge, the lookup raises `KeyError`.

| After the survivor's purge | P104 | Base |
| --- | --- | --- |
| Status and receipt retry; link by declaration, rendering or decision basis | `KeyError` | answers |
| Status and receipt retry of a cancelled deletion | `KeyError` | not run |
| Scheduled deletion: status, receipt and list | `KeyError` | not run |

The list is part of `upms status`, so the owner's whole status fails while that deletion is scheduled. This breaks "Status and receipts repeat it" (point 11).

By reading: after a restore to a cut before the survivor existed, status and receipt say `not_found_or_unauthorized` and the list leaves the deletion out, as in the base.

**Repair**, tried in a private copy: all five probe cases answer, and `test_p96` `Deletion` and `Restore` pass (21 tests). Add a witness that purges the survivor.

```diff
@@ _restricted_now
     rows = list(row["selection"].get("shown_restricted", ()))
+    effects = row["selection"].get("restricted_effects", {})
@@
-    return [(("target" if ref in targets else "derived" if ref in units else surviving[ref][1]), ref, home, kind)
-            for ref, home, kind in rows]
+    return [(effects.get(ref) or ("target" if ref in targets else "derived" if ref in units else surviving[ref][1]),
+             ref, home, kind) for ref, home, kind in rows]
@@ Operation.prepare
-            replay["selection"] = {k: v for k, v in replay["selection"].items() if k != "shown_restricted"}
+            replay["selection"] = {k: v for k, v in replay["selection"].items()
+                                   if k not in ("shown_restricted", "restricted_effects")}
             if restricted := _restricted_rows(fresh["visible"]):
-                replay["selection"]["shown_restricted"] = restricted
+                replay["selection"].update(shown_restricted=restricted, restricted_effects={
+                    ref: effect for effect, ref, _, label in fresh["visible"] if isinstance(label, list)})
```

## Limits and wishes

- **F-RP104-02 · limit · seven of my nine faults survive.** The code is right in these places, but no test I ran notices: the renewal's check of an unresolved scope at commit; its check of review and revision at commit; the offer's second gap check; the gap line on `fresh_preview`; `restricted_counts` in the list; receipt counts over a page cut; and hidden records' releases in status. The first two are the sentence "Recheck scope state and binding at commit".
- **F-RP104-03 · limit · many restores take key offers from agents.** Each unproven restore costs about 105 of 4,000 tokens. 25 restores still fit (2,755). By extrapolation about 36 fill the page, and the builder's test is refused at 60. From then on every agent offer is `budget_limited` alone. The owner's direct entry has no such limit. I found no sentence that allows the loss. The smallest better way is one line per wording that names all its restores. That needs new words from the text's owner.
- **F-RP104-04 · limit, by reading.** `physical_restore` still takes the local clock as the gap's end, except after node loss. Justify it or use the unknown end.
- **F-RP104-05 · wish.** Renewing a binding that is already current commits an equal revision.

## The questions

1. **Renewal: right.** Through the daemon, only the re-authenticated owner gets it. It is refused without a review, while closed, while contained and on a stale page. Containment, permissions and the other settings stayed. A repeat replays, also after a further upgrade. After a crash between log and commit, the restart commits it.
2. **Exposure: right.** Status lists every send state, for readable records only. Releases of a purged event and decision stay listed, as in the base. Check 4 needs one begun send among the cited releases, or in the session.
3. **Gaps:** right in the offer, status, history and expand, except for 03 and 04. Access explanations stay open (F-B78-08).
4. **Outside copies: right.** Only a scheduled deletion can be cancelled. If the barrier wins, the line stays (by reading).
5. **Effects:** right until 01. Page counts equal the rows shown. Other callers are refused. Cost, by reading: one more descendant query per status page, two per receipt page, one per listed deletion with tagged rows; none per record.
6. **W-119** proves its witness: search and `discover` run at zero balance and draw nothing. The only reservation outside escalation stands behind an approval.
7. **Older tests:** I read each change, and each follows its sentence. The builder's log shows nine faults killed at the intended assertion. Not repeated.

## Closing statements

**Material findings:** F-RP104-01. **Realized results:** disposable fixtures only. Not examined: whole modules, the reference tests, Unix sockets, live hosts, physical restore in a run, and point 9. **Variants:** one repair, chosen by reading and not compared in a run; nine own faults, chosen by reading before their results. One fault's test selection and three probes were corrected after a failed start or a wrong setup. **Tensions:** no judgment rests on D1 or D2 alone. I searched the amendment, D-249 and the semantic history for recorded tensions and found none beyond the amendment's own challenges. Private discussions: not reached.
