# UPMS Review Request: Slice 1a-core Increment 13a, Second Repairs (Delta Review)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the third round of increment 13a's two reviews, read-only

**Please review the second repairs of increment 13a against your second review, and decide as stated in §4.** This is a delta review. The second-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Repairs.md`.

## 1. What happened

**The second reviews:**
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Repairs_Claude_Review.md`: **PASS**, conditional, with nonblocking N-1 to N-3 and O-4.
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Repairs_Astra_Review.md`: **NO-PASS**, on:
  - F-I13AR-A01: the deadline fallback strips qualifications;
  - F-I13AR-A02: an unavailable payload erases a known ownership conflict;
  - F-I13AR-A03: whole-line work between checks.

**The repairs.** Sol made them from Claude's brief `.dev/runs/s13ar2/brief.md`, whose §2 states each decision Claude made under D-147:
1. **A01:** fallback lines keep their decision status, D-123's labels, attributed conflicts and claimed fulfilment, or are omitted and counted.
2. **A02 and N-3:** ownership conflicts come from canonical key identity even when one payload is unavailable. Value-dependent pairs show "unknown: payload unavailable".
3. **A03 and N-2:**
   - at most eight conflicts, duplicate cues and sources per line, with omission counts;
   - 240-byte coordination excerpts;
   - chunked fingerprints;
   - page materialization capped before tokenization;
   - one deadline shared across reassembly.
4. **N-1:** no top-level `anyOf` in `upms_record_coordination`'s schema. The daemon still enforces declarations. The schema measures 1,970 stand-in tokens.
5. **O-4:** I-120 says that a write-only session cannot record coordination in this slice.

Sol's report is `.dev/runs/s13ar2/report.md`. Claude changed nothing.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. The subject is `.dev/wt13`, branch `upms-increment-13a`, commit `231401b`, which follows `f7099b0`. Every `src/` and `tests/` path below is under `.dev/wt13/`.

**Reported results:**
- **Run so far:** `tests.test_coordination`, `tests.test_overview`, `tests.test_migrate`, `tests.test_session_capture` and `tests.test_skeleton` gave 135 tests, OK, 3 skipped, with PostgreSQL over TCP.
- **Sol's offline checks:** 23 tests, and an anchor preflight: "496 mutant definitions, 0 invalid anchors", with 90 `c13a_`.
- **Still to run:** the full suite, the Unix run and the mutants.
- **Conditions:** a PASS is **conditional on those runs and every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§6.9) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Repairs.md` | `4c7cf70e44a9c49278d4fd34d01c8e21c6d3d97abfe9573f90e0e9109d76431a` | The second-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Repairs_Claude_Review.md` | `b2443db7ddce096d1a3670bbb2997a8b0f94587c13d43a669d4a813a147d5fa1` | Claude's second review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Repairs_Astra_Review.md` | `a139b560e55c38ef2f25bfec941567ae1ae50e24a90988d731b0c6eb0c336256` | Astra's second review |
| `.dev/runs/s13ar2/brief.md` | `32868e580921847c224a012c9dd69a1b1c1552cb134e559671b60ea1a3753d44` | Claude's repair brief to Sol (untracked) |
| `.dev/runs/s13ar2/report.md` | `b3e367c950978a448d34923b2684589c1af09ebbb3469001e2c81e14468dd192` | Sol's report (untracked) |
| `.dev/wt13/src/upms/README.md` | `e1b4090e0d51ef3d4a49c21bf109c1de806fe52fd05784b165c9b41b2d4c9208` | Subject (changed in the second repairs) |
| `.dev/wt13/src/upms/coordination.py` | `5e91196b5d681763fa84370e2b8f8699ab30b63146b2e228467704d39a65ead1` | Subject (changed in the second repairs) |
| `.dev/wt13/src/upms/mcp.py` | `207ea65feed436266b5c0f58274630b1ba34124cbe84778ce7e336e2e6db54ee` | Subject (changed in the second repairs) |
| `.dev/wt13/src/upms/overview.py` | `0519c7fb71a305717fc4e095b183a8f7282d4cfd80dd46163d4bcf02ccc88f86` | Subject (changed in the second repairs) |
| `.dev/wt13/src/upms/reads.py` | `2b5a88b789abf1de65f4ff4f1f131baa302ca3c9c5aafa467f5a4f736b1122ce` | Subject (changed in the second repairs) |
| `.dev/wt13/tests/README.md` | `bfaa4b5a4b90bf9148bec62b4079ee35b906d203baa14a5db14de05369c12c12` | Subject (changed in the second repairs) |
| `.dev/wt13/tests/review_mutants.py` | `f3a4af455fe0147a04c3251136d43d83061341d274738715cc21547ee86691cb` | Subject (changed in the second repairs) |
| `.dev/wt13/tests/test_coordination.py` | `b03ae5ce64faa09594233e382575191c4370a2370c18f756ce628e4a863f5bb5` | Subject (changed in the second repairs) |
| `.dev/wt13/tests/test_overview.py` | `f74b8fc0f2b0414a14328a1c8c4340a96c1f7a87aeb640976877c3ada636246a` | Subject (changed in the second repairs) |
| `.dev/wt13/src/upms/daemon.py` | `f414921299eef9c45b2724203f9e10d776b51d1832b259a888845ffbd390172e` | Context (unchanged since your second review) |
| `.dev/wt13/src/upms/checkpoint.py` | `a616a4dfb55a800e1a10a7d014f25d1b3c1d486f9c56513b95565bdbc33572bc` | Context (unchanged since your second review) |
| `.dev/wt13/src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` | Context (unchanged since your second review) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **Each finding of your second review.** Is it repaired, with a test that would fail without the repair?
2. **The fallback.** Can any retained line now be presented without a mandatory qualification? Can an omission go uncounted?
3. **The caps.** Can a cap hide a conflict without its count? Can a single uninterrupted operation still grow with the population?
4. **Regression** in the changed files, `coordination.py`, `overview.py`, `reads.py` and `mcp.py`, and the tests.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 13a Second Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 13a Second Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your second review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings.

Then decide **PASS or NO-PASS for increment 13a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
