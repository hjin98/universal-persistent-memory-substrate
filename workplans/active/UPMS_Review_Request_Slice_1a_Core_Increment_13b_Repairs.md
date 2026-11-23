# UPMS Review Request: Slice 1a-core Increment 13b, Repairs (Delta Review)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the second round of increment 13b's two reviews, read-only

**Please review the repairs of increment 13b against your first review, and decide as stated in §4.** This is a delta review. The first-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b.md`.

## 1. What happened

**Both first reviews were NO-PASS, on different counterexamples:**
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Claude_Review.md`:
  - F-13B-C01: the scope quota refused barriers;
  - F-13B-C02: a redaction copy rewrote the provenance frame;
  - nonblocking: C03 to C05 and O-1 to O-5.
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Astra_Review.md`:
  - F-I13B-A01: history released decision text without its qualifications;
  - F-I13B-A02: unavailable historical payloads vanished;
  - A03, nonblocking;
  - SC-I13B-A01, sustained.

**The repairs.** Sol made them from Claude's brief `.dev/runs/s13br1/brief.md`, whose §2 states each decision Claude made under D-147:
1. **C01:** barriers draw on reserved capacity, not the scope quota. `quota_exceeded` is no longer a void reason. The step-3 checks that keep `capture_rejected → schema` are named in a reading.
2. **C02:** a redaction copy reseals the original's context frame, and keeps its declaration state while dropping declaration rows whose mentions could repeat removed bytes.
3. **A01:** full history and changed-text excerpts use the shared decision formatter. Their supporting revisions are in the release.
4. **A02:** history reports `payload_unavailable` per revision and per comparison side, distinct from redaction withholding.
5. **C05 and A03:** the proxy mutants are replaced by a stage-expiry no-op and a true two-transaction split.
6. **Readings:**
   - checkpoint redaction refused;
   - correction and redaction of the current revision only;
   - inspection-route fencing;
   - acknowledgement visibility;
   - checkpoint fallback under suppression;
   - the qualification limits.
7. **V-12 (SC-I13B-A01):** the reviewers differ on its severity. Claude puts the evidence wording to the owner, and the fixture keeps both observation points.

Sol's report is `.dev/runs/s13br1/report.md`. Claude changed nothing.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. The subject is `.dev/wt13b`, branch `upms-increment-13b`, commit `c5a1010`, which follows `77f86d4`. Every `src/` and `tests/` path below is under `.dev/wt13b/`.

**Reported results:**
- **Run so far:** the seven modules gave 193 tests, OK, 5 skipped, with PostgreSQL over TCP.
- **Sol's offline checks:** 112 tests, and an anchor preflight: "544 mutant definitions, 0 invalid anchors".
- **Still to run:** the full suite, the Unix run and the mutants.
- **Conditions:** a PASS is **conditional on those runs and every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§8.6, §12.5) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b.md` | `b5594e9be4ed9c049a611c8d4478d72c8b57620266c73a4d11aa8328a3d41632` | The first-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Claude_Review.md` | `237b94853616772751cec58b7d7086259faa898734d5d71bce8bb8b5b50ef601` | Claude's first review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Astra_Review.md` | `335cbfd02061141c4e2b3a122390cc8f50fec30f24ead388469c7f1a384edbde` | Astra's first review |
| `.dev/runs/s13br1/brief.md` | `6579e13ee5eef7e9191a8ccb57c459fd362942854d7c0a48105961523b9115e2` | Claude's repair brief to Sol (untracked) |
| `.dev/runs/s13br1/report.md` | `0eed511c5c7157d173a2e6695e92960ae76f44e3960cd385c4d13ea160454931` | Sol's report (untracked) |
| `.dev/wt13b/src/upms/README.md` | `960841b78f9334de4d9bb2a121b35e33cad4847b3b644d0bba862dd5fdc0db5a` | Subject (changed in the repairs) |
| `.dev/wt13b/src/upms/coordination.py` | `ac544e1003ac934fdd46ee2cfd8533bfd5e9c6f2b8b7aa3c72bccd6ff31eea41` | Subject (changed in the repairs) |
| `.dev/wt13b/src/upms/history.py` | `62cd7be00826899cd4750031c346ae8c0c91e8fc3a09b06bcc96feff17da6fb8` | Subject (changed in the repairs) |
| `.dev/wt13b/src/upms/lifecycle.py` | `92fc89cd6cf19c1f34ed33301a66128ddf989758e2c0fb27281c5d034e9ac8c8` | Subject (changed in the repairs) |
| `.dev/wt13b/src/upms/logged.py` | `0cd96e25f4ca6c5cecdea7ee481ccc2a61eeb42225134e963dffe6392032c63a` | Subject (changed in the repairs) |
| `.dev/wt13b/tests/README.md` | `064104ea0976800ab715c5dc2f91f877ebb8fa5997e5580a023414cab670b692` | Subject (changed in the repairs) |
| `.dev/wt13b/tests/review_mutants.py` | `1b0784da156215a73c946f24afbe438b68d20b1c5df1fc69f4ff70c179f4694f` | Subject (changed in the repairs) |
| `.dev/wt13b/tests/test_lifecycle.py` | `710998da1c7ffd12925ae2b7f691f9648014e05a1b45e0a32efd53564d21647a` | Subject (changed in the repairs) |
| `.dev/wt13b/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` | Context (unchanged since your first review) |
| `.dev/wt13b/src/upms/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` | Context (unchanged since your first review) |
| `.dev/wt13b/src/upms/overview.py` | `c899d5a64d369b45967b64872b44c9573291e4c3ce8bcd89188ae42a137ab953` | Context (unchanged since your first review) |
| `.dev/wt13b/src/upms/db/migrations/0014_lifecycle.sql` | `9c0d5c4088ef594d254e6ee8eb52beb1f0e919ce64e883be3b8312b53b298780` | Context (unchanged since your first review) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **Each finding of your first review.** Is it repaired, with a test that would fail without the repair?
2. **Barriers without the quota.** Can removing the quota check let anything that is not a barrier bypass the quota?
3. **The frame copy.** Can a redaction copy now carry any provenance that differs from its original's, other than removed bytes?
4. **History.** Can a decision or an unavailable payload still be presented unqualified?
5. **Regression** in `coordination.py`, `history.py`, `lifecycle.py`, `logged.py` and the tests.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 13b Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 13b Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your first review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings.

Then decide **PASS or NO-PASS for increment 13b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so: the owner prefers scoping a claim to chasing narrow edge cases (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
