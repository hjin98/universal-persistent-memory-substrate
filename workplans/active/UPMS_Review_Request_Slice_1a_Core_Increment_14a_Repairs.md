# UPMS Review Request: Slice 1a-core Increment 14a, Repairs (Delta Review)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the second round of increment 14a's two reviews, read-only

**Please review the repairs of increment 14a against your first review, and decide as stated in §4.** This is a delta review. The first-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14a.md`.

## 1. What happened

**Both first reviews were NO-PASS:**
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_14a_Claude_Review.md`:
  - F-1, blocking: the confirmation digest bound effects the caller cannot read;
  - F-2, F-3 and F-5, major;
  - F-4 and F-6 to F-11, limits.
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_14a_Astra_Review.md`:
  - SC-I14A-A01, the same leak, read as an authority conflict;
  - F-I14A-A01: key destruction ignored later archives;
  - F-I14A-A02: checkpoint references were missing from the effects;
  - A03 and A04, limits.

**Claude's decision on F-1 and SC-I14A-A01 (D-147).** Claude takes the Claude review's reading: D4 §12.6's "any effect" means an effect of the preview, which is limited to what the caller may read (core §12.3, evidence X11). That is put to the owner for ratification. The residue, a cascaded rendering the requester cannot read, which holds the target's own bytes and is purged, is routed to D4.

**The repairs.** Sol made them from `.dev/runs/s14ar1/brief.md`:
1. **F-1:** the confirmation binds the visible effects, the units acted on, the bulk classification and the caller's rights. A hidden dependent no longer refuses; X11's three branches are tested.
2. **F-I14A-A01:** destruction and status account for archives cut after live purge while the wrapped key still exists; BK-2 checks the later archive's key material.
3. **F-3 and F-I14A-A02:** schema 17 stores checkpoint citation edges, which join deletion effects.
4. **The rest:**
   - **F-2:** the throttle applies only to pending, unfailed deletions in their final hour, with `capture_rejected{reason: "purge_backpressure"}`;
   - **F-5:** renderings cascade through `of_revision` only, and link-only renderings survive marked "input deleted";
   - **F-6:** bulk is classified against the readable population;
   - **F-7:** one deletion per preview;
   - **F-8:** per-deletion failure isolation;
   - **F-11:** `source_revision` is bound in the ingestion lookup;
   - **F-10 and A03:** the added tests and mutants;
   - **F-4, F-9 and the split's conditions:** stated in the readings.

Sol's report is `.dev/runs/s14ar1/report.md`. Claude changed nothing.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. The subject is `.dev/wt14`, branch `upms-increment-14a`, commit `0234f8f`, which follows `f3f68d1`. Every `src/` and `tests/` path below is under `.dev/wt14/`.

**Reported results:**
- **Run so far:** the ten modules gave 281 tests, OK, 5 skipped, with PostgreSQL over TCP.
- **Sol's offline checks:** 116 tests (115 OK, 1 skip), and an anchor preflight: "586 mutant definitions, 0 invalid anchors".
- **Still to run:** the full suite, the Unix run and the mutants.
- **Conditions:** a PASS is **conditional on those runs and every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.3 to §12.6) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 (X11, BK-2) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14a.md` | `d94c3b9948d4bb831dec9390221056e69bbab0ffe3296c72ffd187835b8dbdfe` | The first-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14a_Claude_Review.md` | `90fc5fece33770a9e5dc80a1ac6f48aa9db2e5d0c307cd8b716e03dab4d26f2a` | Claude's first review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_14a_Astra_Review.md` | `60403408f0ab6e0af752257a8a2eec046083e0a635fe1408400f3a3d9513cc8e` | Astra's first review |
| `.dev/runs/s14ar1/brief.md` | `8cd2e3d079f3094c9745259ffd279dba68428a46ead254ef14308ad0ee6d120c` | Claude's repair brief (untracked) |
| `.dev/runs/s14ar1/report.md` | `b8c9dd9ce0f44f3934ac80a58af3334e72a9d3760042d3bb80014ad3fcb0cd1c` | Sol's report (untracked) |
| `.dev/wt14/src/upms/README.md` | `96552441487555f1db8700cd991f7901d771b0b86639a6aa5a67082474ac59c3` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/authz.py` | `958f9cf63617184e3c8ca87b06dfa7761d090682e181893886859885c8ac65bc` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/capture.py` | `5c6566c4aa8bd2b43856762140158402f3f646d03a70fb47e4e56652deaa6776` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/checkpoint.py` | `206622e58cb009039dcae4654c22a435dee26c5ed9713194d63d57ee616d784d` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/daemon.py` | `62db274d0f4e475771dde47fdc909886c7f3a4bb6b774d0e7634d6ff3a33214d` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/db/migrate.py` | `a92bd2f106eda82c90791472caa5673e6774e729d1cc81cd44aebb9ae73cee11` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/db/migrations/0017_deletion_review.sql` | `d3cb6c23ad058cf950c123ea58403225bdcaeac83666101040deabd632198dd7` | Subject (new in the repairs) |
| `.dev/wt14/src/upms/deletion.py` | `0b38a8d8034333575cee905dd5688f7e11f96455a0d85149ee66fe71892c423c` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/errors.py` | `934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/history.py` | `cd83bc621f5015b855a53c3d302675bcf2613d0ceff5b8b36e0326c25c7f1854` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/keys.py` | `481646bbd6077203b10a3f0825402ae20fe82e3769c2fddd48c21e9f0e92a6fd` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/lifecycle.py` | `c30df88a0e4939a51fac883513c8bdc065092efca9c10aab10a62c8a505a4ceb` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/purge.py` | `3de84180c3d19d52d251ac9bfc3fc7477b5cb9563733b715a120424cacdc1da7` | Subject (changed in the repairs) |
| `.dev/wt14/tests/README.md` | `8201d9102cb0c505336084fe00023921822d9a7fe29088a64c7724df6f33733d` | Subject (changed in the repairs) |
| `.dev/wt14/tests/review_mutants.py` | `98b68072d93847a8d7e15e6bd061f2cdbc6fc4a599fd938a4b0b41d819c78eb3` | Subject (changed in the repairs) |
| `.dev/wt14/tests/test_deletion.py` | `95bed7d227a1deb81310d941d18b56c5378899f008a7544d1491dc5f6ad0753c` | Subject (changed in the repairs) |
| `.dev/wt14/tests/test_migrate.py` | `4e4b6c8eba1a3d694146da4e0fc2c0098ee375511db19131ad51f043a4846c55` | Subject (changed in the repairs) |
| `.dev/wt14/src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Context (unchanged since your first review) |
| `.dev/wt14/src/upms/backup.py` | `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294` | Context (unchanged since your first review) |
| `.dev/wt14/src/upms/db/migrations/0016_deletion.sql` | `bb032948e9dca634d37f0d50f94af06f8c9c4cf9839ae743775a1545721d02ee` | Context (unchanged since your first review) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **Each finding of your first review.** Is it repaired, with a test that would fail without the repair?
2. **The confirmation digest.**
   - Can a hidden change still refuse a confirmation, other than the stated rendering residue?
   - Can a visible change, or a change to the units acted on, now fail to refuse?
3. **Key destruction.** Can a key version still be destroyed while any known copy of its wrapped form remains?
4. **Migration 0017.** Is it correct, bracketed and inventoried?
5. **Regression** in the changed files.
6. **The owner's rulings.** Apart from the owner questions (the §12.6 reading and its rendering residue), does any implementation blocker remain? Please say explicitly.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 14a Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 14a Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your first review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings.

Then decide **PASS or NO-PASS for increment 14a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so: the owner prefers scoping a claim to chasing narrow edge cases (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
