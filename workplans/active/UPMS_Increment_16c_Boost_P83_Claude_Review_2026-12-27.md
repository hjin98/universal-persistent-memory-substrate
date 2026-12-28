# UPMS Increment 16c · P83 · Claude review

27 December 2026. Author: Claude Opus 5.6; Codex wrote P83. Probes and logs: `scratch/rp83-probes`.

**Verdict: NO-PASS, for F-RP83-01 only.**

## Findings

**F-RP83-01 · must · The text of a rendering's insertion is not screened by itself.** §8.2 step 2: "A match rejects the capture". `capture.py:714` and `lifecycle.py:285` screen each insertion's `basis`, and its `text` only after joining it to the source. An `AKIA…` text inserted directly after "He" has no word boundary in the joined text. `add_rendering` accepts it, and so does `correct` of a rendering. The opened record holds the exact key shape in `edits[0].text` (`probe_leak`). The gap is older than P83. Repair (tried in a temporary copy: refused; 50 affected tests pass):

```diff
--- src/upms/capture.py
-            for insertion in edit.edits:
-                _never_store(insertion["basis"])
+            screen_fields(edit.edits)
--- src/upms/lifecycle.py
-            for insertion in edit.edits:
-                capture._never_store(insertion["basis"])
+            capture.screen_fields(edit.edits)
```

**F-RP83-02 · limit, repair advised · The broad catch answers where only a closed connection is true.** It needs a program error after a commit (injected here).
- *Index worker.* `worker.py` reads any typed refusal of `index_publish` as "not committed" and deletes the staged body. After the injected error the published E1 segment had no body. The base tree kept it. Search still found the record; a rebuild healed the index.
- *`begin_send`.* The right stays `sending` while `upms-mcp` lives on. Two owner corrections then ended in `barrier_deadline_failed`.

Repair, first in the new `except Exception` (`daemon.py:3217`): `if conn.transmitter_name == "indexer" or frame.get("op") in ("begin_send", "end_send"): raise`. Tried: the body stays; `upms-mcp` exits and the right turns `uncertain`, as in the base. Its end at process exit was not observed.

For a committed note `release_unavailable` is acceptable: the same request returned the saved note.

**F-RP83-03 · limit · Some bad input is still called `release_unavailable`.** A NUL in `search` `filters.languages` or `filters.channels`, and nesting of about 990 levels in `correct`, `redact`, `suppress` and `lift_suppression`. A retry cannot succeed.

**F-RP83-04 · limit · The commit check of referents is no longer tested.** §8.4 says "readable by the writer at commit". With line 877 removed, 166 tests in five modules pass, because the new check at line 732 answers first. Remove line 732, or test a referent withdrawn between the two.

**F-RP83-05 · limit · An old turn sent under a new request.** With its `source_message_id` and old wrong declaration it is now refused, though the store has it.

**F-RP83-06 · limit, old · A line over 8 MiB to `upms-mcp`** gets two parse errors: its rest is read as a second line.

**F-RP83-07 · wish · `upms_save_note` lost "Save a note."** (`mcp.py:92`) to pay for `min_position`.

## Answers

1. Besides F-RP83-01, no tried argument stored the shape in a capture, turn, checkpoint, coordination record or correction. Search plans do seal it. §8.2 speaks of captures; no sentence found asks for more.
2. Old notes work: expand, evidence, correction, redaction, suppression, deletion and rebuild. The same request returned the saved result in all 20 capture cases, and for an old tag and an old language correction. Restore: the author's test, read only.
3. About 7,300 calls through `upms-mcp`, 2,800 owner calls and 2,100 deeper ones: one answer each, next ping answered, no exit. Two marker texts never reached the log. Exceptions: F-RP83-03 and -06.
4. `expand`, `get_history`, `get_evidence` and `search` give `position_unsatisfied` with `reached`. The field-name finding is right: D4 names no field, and `search` already used `reached`. `get_overview` and `get_context` still refuse the argument; the report should say so.
5. Can go: `daemon.py:2461–2465`, `capture.py:732`, and the condition at `overview.py:828`, which `snapshot_at` repeats: about 7 lines.
6. The 38 faults and the tests test what they claim, with results from the texts. Not covered: F-RP83-01, F-RP83-02 and F-RP83-04. I did not rerun the faults.

## Evidence and limits

**Null envelope.** Deterministic outcomes. Each probe had an accepted control, except `set_session_grant`, `set_permissions` and several backup, restore and deletion commands, whose deeper code was not reached. Not examined: Unix sockets, imports, live replay from the recovery log, whole modules.

**Variants.** Three trees besides P83: its base, one repaired copy, one planted fault. Probe files were corrected between runs.

**D1, D2.** No judgment rests on them. No tensions searched.
