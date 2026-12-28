# UPMS increment 16c · P103 · Claude review

27 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Codex built the change. **Verdict: NO-PASS, three musts, 43 changed lines to repair them.**

The main promise holds: no answer I compared tells of a hidden, absent or deleted reference, except as F-RP103-05 and -07 say.

## Must

**F-RP103-01 · A language correction that is re-issued after a restore changes another passage.** `correct` now translates the retrieval number into the stored number and logs only the stored one. `restore._reissue` hands that number back as a retrieval number, so it is translated twice. Seen: passage 1 tagged `fr` (stored 2). The re-issue of that entry tagged stored 4 and answered `applied`. D4 §14.4 step 3 asks for "the same kind over the same targets". The base is right.

```diff
--- lifecycle.py
-            replay.update(mode="language_tag", language_tag={**requested, "span": span, "generation": generation + 1})
+            replay.update(mode="language_tag", language_tag={**requested, "span": span, "generation": generation + 1},
+                          named_span=requested["span"])
--- restore.py
-            args["language_tag"] = {key: s["language_tag"][key] for key in ("span", "tag")}
+            args["language_tag"] = {"span": s.get("named_span", s["language_tag"]["span"]), "tag": s["language_tag"]["tag"]}
```

**F-RP103-02 · The wording of a decision left the text in force.** Core §6.9 and D4 §12.1 fix "decided by ⟨decider⟩ under ⟨authority basis⟩ for ⟨purpose⟩, effective ⟨interval⟩". Amendment 7 leaves that sentence alone. The code now says "decided by … for …, effective … (authority basis …)". The replay oracle was changed to fit, without a sentence for it. Restore the old check too: with this repair, the base version of `test_overview_replay_db.py` passes.

```diff
--- coordination.py
-                      display=f"decided by {decider} for {render(doc['purpose'])}, effective {effective}"
-                              f" ({decision_authority_text(fields)})")
+                      display=f"decided by {decider} under {authority} for {render(doc['purpose'])}, effective {effective}")
```

**F-RP103-03 · A checkpoint save starts one identifier process for each retained part.** Same host, one save:

| Work entries | Base | P103 | Repaired |
| --- | --- | --- | --- |
| 0 | 0.4 s, 1 process | 1.7 s, 4 | 0.4 s, 1 |
| 10 | 0.5 s, 1 | 4.8 s, 14 | 0.5 s, 1 |
| 30 | 0.5 s, 1 | 11.4 s, 34 | 0.5 s, 1 |
| 300 | 0.5 s | 123 s | not run |

Core §14.2 sets 1 capture per second as a target, so I count this as a must. Read as a planning target only, it is a limit. The builder's report gives no timing. Repair: one process reads the retained parts joined by a line break, and its spans are cut at the parts.

All three repairs are in `scratch/rp103-probes/repairs.diff` (SHA-256 `6c68a0a5b483a072e92175a3951124afad155c392a366de59b63e46acbddfed2`), not applied. On a repaired copy `test_p103.CheckpointSearch`, `test_p91` and my repair probes passed; the rest of `test_p103` is unconfirmed.

## Limits

- **F-RP103-04 · Checkpoints saved before the upgrade are never found again.** After a full rebuild, search by word and by identity says "No item of the population satisfies the plan". The base finds them by identity. The order excuses old data, but the owner's page speaks only of one rebuild. On live data this would be a must.
- **F-RP103-05 · An excerpt judges every reference of a checkpoint, outside the time budget.** Five hits with 1,000 absent references each: 2.9 s, against 0.2 s without references; the base needs 1.1 s for both. In another run, at 1,500, one of three searches ended in `payload_unavailable{key_deadline}`. The time also grows with withheld references. Judge the references in one batch and pass the deadline as `check`.
- **F-RP103-06 · The mark sits in `span.notation`.** Core gives that field to LaTeX; no sentence allows this use. A missing mark fails safely: the span is not searched. For D3/D4.
- **F-RP103-07 · Not from this change.** With 120 hidden references `get_context` comes back empty, in the base too.
- **F-RP103-08 · Test gaps.** Three of my six faults survive `test_p103`: a proposal whose shown references are not named in the release, and two that name waiting checkpoint spans. The first guards a leak and needs a test, as do F-RP103-01 and -03.

## Wishes

- **F-RP103-09.** Drop `checkpoint_span_basis` and its test: no sentence asks for it. Drop the checkpoint filter for waiting records in search: a checkpoint cannot be redacted.
- **F-RP103-10.** By reading: an excerpt is the start of the projection, so long readable lists can push out the objective.

## Answers

1. **Leaks.** Compared: empty (twice), one hidden, eight hidden five times over, absent, deleted; for an agent and the owner; with built tiers. Word search without tiers was not evaluated. Differences: ages, timings, token estimates and proposal order, which also differ between two empty ones, and F-RP103-07.
2. **Stored spans** cover all bytes in the random documents tried; stored text is unchanged.
3. **Function.** English, Chinese and Russian words, `NOT` and identity were found. The absence sentence stood beside each absence and nowhere else.
4. **Versions.** With old parts only, the delta answered, and coverage named the missing similarity.
5. **Points 2 and 3** hold on every surface tried, except for F-RP103-02.
6. **Purge and restore:** read, not run.
7. **Older tests:** rightly changed, except for F-RP103-02. By their logs, the five faults die where intended; not rerun.

## Not examined

Whole modules, real restore and purge, logs, key offers, session begin, deletion status, phrases and proximity, large corpora.
