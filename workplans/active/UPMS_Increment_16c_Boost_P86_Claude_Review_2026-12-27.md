# P86: Claude review · 27 December 2026

**Verdict: NO-PASS**, for two small musts. Codex built P86; Claude (Opus 5.6) reviewed it.

## Findings

**F-RP86-01 · must · After a cut in the resolution, the call that the answer itself offers states a false absence.**
The cut plan stores the identifier as unresolved, and `_reissued` passes on only resolved literals. So the re-issue never asks again.
Seen (`test_a`, engine cap 0.5 ms, no function mocked): a readable record's ID gives a cut answer, which offers `plan_ref`. That call answers total 0 `exact`, with the absence sentence. If a note cites the ID, only that note is returned. The real caps are 0.2 to 2 s; one stall of a busy host is enough.
Broken: D4 §10.2 item 2, §10.4.

**F-RP86-02 · must · F-CG-01 remains for the identifiers of release, processing and control records.**
These readable records carry no text, so no search returns them. `_resolved_identifiers` accepts them, and the word leaves the search.
Seen (`test_g`, agent and owner): a note cites a release ID, which every answer shows. The search states absence. F-CG-01 named release and job identifiers.
Broken: annex R3, D4 §10.4.

**Repair of both** (whole in `scratch/rp86-probes/repair.diff`, not applied). In a private copy both probes answer correctly. The seven P86 identifier tests, F06, P-RES and the hidden-key test pass.

```diff
-" AND r.home_scope = ANY(%s) ...", (sorted(refs), tenant, tenant, scopes, bound)
+" AND r.kind = ANY(%s) AND r.home_scope = ANY(%s) ...", (sorted(refs), tenant, tenant, [*RECORD_KINDS, "key_registry_entry"], scopes, bound)
@@ if identifier_cut:
+    effective_plan = replace(effective_plan, fields={**effective_plan.fields, "identifiers_undecided": True})
@@ _reissued
-    return ..., _resolved_literals(old.compiled)
+    literals = (_literal_identifiers(old.request) if old.fields.get("identifiers_undecided")
+                else _resolved_literals(old.compiled))
+    return ..., literals
```

**F-RP86-03 · limit.** If the filters exclude a readable target, notes within the filter that cite it are not found, and absence is stated. Older; §10.2 allows it.

**F-RP86-04 · limit (reading).** In `get_context`, a cut of the alias lookup (at most 50 ms) also skips the identifiers. The answer says partial.

**F-RP86-05 · limit.** The fingerprint includes identifiers only for the current compiler number. At number 5, page 2 of every number-4 plan is refused (`test_j`). The line looks redundant: delete it. P85 also uses number 4, and the build order of Amendment 3 says "2". The merge needs one new number.

**F-RP86-06 · limit (reading).** A continuation whose resolution is cut is refused as `search_projection_changed`, although nothing changed.

**F-RP86-07 · limit, outside P86.** A test restore puts PostgreSQL's socket below the data directory. By arithmetic, a parent path over about 48 bytes makes it too long.

**F-RP86-08 · wish.** `ID,ID` and `event:ID` of a readable record state absence; `(ID)` finds only citing notes. Older.

## Answers

1. **Leak: none found.** Agent and owner searched one ID first as invented, then as a tagged, deleted, redacted or suppressed record. Only positions, times, sizes and the visible replacement differed; explicit recall shows suppressed records, as it may. A second person's four searches agreed. After a right is removed, the next page is refused. Timing was not measured.
2. True for identifiers that name nothing, also with other words, capitals and punctuation. Not true in F-RP86-01 and -02.
3. The cut answer is honest: total 0 `lower_bound`, and `identifier_resolution` is named. Its offer is not (F-RP86-01). 200 identifiers took 0.4 s.
4. None found, by reading. Waiting spans may stand beside absence (D4 §10.4, R-46).
5. The statuses are true, and the open parts make no answer untrue (reading).
6. Plans of number 3 without identifiers, or with readable ones, continue. Others are refused. A re-issue resolves again.
7. **The place, not the program.** The author's temporary folder was `/proc/<pid>/fd/9`.
   - BK11: the configuration resolves `data_dir`, the scan does not, so the key's own file counts as a leak. `rp86_place.py` gives the same message there and passes under a plain path.
   - BK11g: the resolved socket path has 166 bytes; PostgreSQL allows 107 and stops.
   - The lead's run passed with the same source, P86's four files aside, so no credential stays in storage.
8. The faults test what they claim, by reading and the author's logs. Missing: the offered call after a cut, and records without text.
