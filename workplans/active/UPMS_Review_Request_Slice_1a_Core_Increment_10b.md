# UPMS Review Request: Slice 1a-core Increment 10b, Chunks, Embeddings and the A Tier

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 10b against D4 0.51, core 6.29 with annex 6.28, D2 1.11, evidence 1.53, profile 0.60 and the approved workplan, and decide as stated in §6.**

## 1. Scope

**Workplan increment 10** is "Serving plane II: embeddings, chunks, renderings, E2". It was split under D-147:
- **10a:** renderings and rule-based E2, built and passed;
- **10b, this review:** the part that waited for the embedding model. The owner allowed the download on 25 November (D-185, `workplans/active/UPMS_Owner_Decision_Downloads_2026-11-25.md`).

**10b builds:**
- **the chunker (D4 §9.7):** versioned byte regions with span citations;
- **embeddings:**
  - the pinned local `multilingual-e5-small`: `model.onnx` and `tokenizer.json`, both verified by hash at load;
  - ONNX Runtime with telemetry disabled;
  - `float32`, the exact flat index;
  - versions 1 (served) and 2;
- **the A tier:**
  - encrypted flat segments;
  - readiness and atomic publication;
  - 16b's lane and disk admission;
  - barrier-aware physical purge (CH-3, V-6);
- **the 0.85 label-embedding criterion** for key offers and duplicate cues (D4 §12.1, V-23, T55);
- **cases realized:** CH-1, CH-2, CH-3, X27's A branches, Q2-2's prerequisites and F1-man's embedding branch.

**Not here:**
- retrieval, pinned agent-facing sizing and Q2-2's response behavior (increment 11);
- X6's timed share (16c);
- qualification (20).

**No case closes at 10b** (workplan §4.1). Claude's brief is `.dev/runs/s10b/brief.md`.

**Sol raises four possible SERIOUS CHALLENGES.** Claude has not dispositioned them; please do. They are in `src/upms/README.md`, after reading I-195.
- **SC-I10B-01 (D4 §§9.4, 9.7):** a legal author insertion can push a rendered chunk past E5's input limit. The real runtime accepted 512 tokens and failed at 608. The worker defers the build and keeps the published set.
- **SC-I10B-02 (core §8.4; D4 §§9.2, 12.1):** the first key offer can send an uncommitted label to E5. The foreground path uses transient vectors. Do such calls need a committed manifest and durable output?
- **SC-I10B-03 (D4 §9.7, bench plan 1.2 §2):** the pinned tokenizer maps a repeated `㌕` to three tokens each. A valid UTF-8 overlap can then cover 30 or 33 tokens, so an exact 32-token overlap is impossible for that input. The chunker keeps whole characters and the 256-token maximum.
- **SC-I10B-04 (core §7.4, F1-man/F-TAG):** the pilot has no rule authorizing E5 to process an `embargo`-tagged record. Production defers such input. The positive tag-union fixture uses a test-only binding.

**A finding Claude adds for your judgment.** With the pinned model, the 0.85 criterion scores the intended pair `db-choice` / `database` at 0.886, but also the unrelated pair `dog` / `database` at 0.860. Is the criterion as specified fit for its purpose with this model? Is that an implementation matter, a D4 value to revisit, or a D2 question?

## 2. Who wrote what, and the commits

**Implementation.** GPT-6.2 Sol (OpenAI family, Codex) wrote it in a fresh session in `.dev/wt10b`, branch `upms-increment-10b`, from `c93f4ae` (16b's passed state). **The subject is `c93f4ae..af1cd50`:**
- `0b1d4b2`: the build;
- `a8500d4`: Claude's record of the first mutant run. Its kills are marked not evidence: most intended tests errored without mutation;
- `af1cd50`: Sol's fixes from Claude's first Unix run (11 failures).
  - The 10b test classes inherited 32 deletion tests, whose tagged records correctly blocked E5. They now reuse only the deletion helpers, so discovery drops from 1,173 to 853 tests.
  - Also: a test SQL `LIKE` pattern, two overview test doubles, and one CLI regression in `upms init`.

**Claude's changes.** No product code. Claude ran the suites and mutants with `UPMS_E5_DIR` set to the pinned model and `ORT_DISABLE_TELEMETRY=1`.

**Reviewers:**
- **This review (independent):** a Claude reviewer.
- **Additional, not independent:** Astra (GPT-6, OpenAI family).

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. You may read the model directory's files only to check their hashes. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b/`, at `af1cd50`.

**Reported results:**
- **At `0b1d4b2`, the whole suite alone over Unix sockets with the model bound:** 1,173 tests, 1 failure, 10 errors, all repaired in `af1cd50`.
- **Sol's own runs at `af1cd50`:** 99 tests over Unix sockets in 82 s, and all 28 `c10b_` mutants failing at intended assertions after a clean control.
- **Running at `af1cd50`:** the whole suite alone, then all 28 `c10b_` mutants, class-scoped, over Unix sockets.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b_` mutant being killed by its intended behavioral test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§5.2, §8.1, §8.4, §9.1 to §9.7, §12.1, §12.6, §12.7, §16, §18, §22, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§7.4, §8.4) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted annex 6.28 (R2, R7, R15, RT rows) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted D2 1.11 (§3 to §8) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 (CH-1 to CH-3, X3, X25, X27, Q2-2, F1-man, V-6, V-23, T55, F-STRUCT) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 (§3.1, the similarity-index row) |
| `workplans/active/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` | Accepted bench plan 1.2 (§2) |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 10 and §4.1 |
| `workplans/active/UPMS_Owner_Decision_Downloads_2026-11-25.md` | `e391183452b16898a4b6e75468bd5bbd71050fca0d9356f8bf22f935bb7febbc` | Owner decision D-185 (the downloads and their hashes) |
| `.dev/runs/s10b/brief.md` | `e80155a72295430e2871d1e328debcfb402beea6bfa86393015d7d21369038ed` | Claude's brief to Sol (untracked) |
| `.dev/runs/s10b/report.md` | `64b2090673199cc611ea3ec5ffa7aff045d714b9ff1f83cab9c2e777c96bb460` | Sol's report (untracked) |
| `.dev/runs/s10bf1/brief.md` | `3d1bf5fd8243dd48527a92539171b843e876727a2325b238cf624230a2a79208` | Claude's fix brief (untracked) |
| `.dev/runs/s10bf1/report.md` | `111fc09029883e1c8ab907f88ba799c39ecd407ff1c42f702dced6aa4f51a365` | Sol's fix report (untracked) |
| `.dev/downloads/multilingual-e5-small-614241f/onnx/tokenizer.json` | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` | The pinned model's tokenizer (untracked; read only to hash) |
| `.dev/wt10b/src/upms/README.md` | `6d363fb72e7beeb5d58490adf382aa9d551fd799d99356884d65f680fcef6a7d` | Subject (changed) |
| `.dev/wt10b/src/upms/bootstrap.py` | `24f2d9dad77f26f4d260171e4b1a734d2bfda83ee62cca14e19c44fe88ad687f` | Subject (changed) |
| `.dev/wt10b/src/upms/chunks.py` | `fb303e89f9afcb7fc8060bab2ca041b02df42576aab0b17a4d8ddda59afba2ae` | Subject (new) |
| `.dev/wt10b/src/upms/cli.py` | `6629e556794573b57224c4d626156c949cb4bad46cb3b256e973606061fbaa88` | Subject (changed) |
| `.dev/wt10b/src/upms/config.py` | `240c3e7bc4514a690e7556066e01129036ec7e54241123ca6286bedc2a70ea65` | Subject (changed) |
| `.dev/wt10b/src/upms/coordination.py` | `b41002bb4fea3b29744373b7b3dc6b6f521a7e6e314a62917ff8a34ce771fef4` | Subject (changed) |
| `.dev/wt10b/src/upms/credentials.py` | `0814d46a4570ef640cf7769a7e02503f92d67860c8fe7a37ea623c2abd980f53` | Subject (changed) |
| `.dev/wt10b/src/upms/daemon.py` | `949b96d6fd82666dcc982fe9ac38a4a27c5a9bb8ed6844ac842c11f8c8893b18` | Subject (changed) |
| `.dev/wt10b/src/upms/db/migrate.py` | `57514b8ddac802871e88bbeb5b8b99c5bce346fedf8f48d1ff6125e1d4376801` | Subject (changed) |
| `.dev/wt10b/src/upms/db/migrations/0020_similarity.sql` | `9662dc75b97fda11d7c19ad0974bdba0622f621816b60676ce6e0a4476d29095` | Subject (new) |
| `.dev/wt10b/src/upms/deletion.py` | `f3655bbe5c106082927425efd1148f4d0e0bf83e2f81d80adfcd0e06ddfb1f22` | Subject (changed) |
| `.dev/wt10b/src/upms/delivery.py` | `aed574ead19c40ce5fac8af04a846d83a9257e90f3aae04838af04c9109ee6d9` | Subject (changed) |
| `.dev/wt10b/src/upms/embedding.py` | `6d021b92b5014f197a448aa09d74b9b59f60913ba4f03a0378eeee3da6bcf564` | Subject (new) |
| `.dev/wt10b/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` | Subject (changed) |
| `.dev/wt10b/src/upms/index_jobs.py` | `a6ac7e0cca483a55863752393d4a49bb940b03749b30bd4067166b63d8c1de9b` | Subject (changed) |
| `.dev/wt10b/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` | Subject (changed) |
| `.dev/wt10b/src/upms/lifecycle.py` | `ea69bb792fc9b1f1e86cac0a27a64d1969782e7993f8cb442c1d85acea4d95e4` | Subject (changed) |
| `.dev/wt10b/src/upms/purge.py` | `c4174950b240e9c026f2e9e827b749d0b8f16fb36888ce71a02334db8ec8e070` | Subject (changed) |
| `.dev/wt10b/src/upms/restore.py` | `17f8e7d17c9d6e2c83db03a8e56d5ff89c404748d7237b5cad7ed3583c9f1575` | Subject (changed) |
| `.dev/wt10b/src/upms/restore_coverage.py` | `69c90f7b4bc0c549b5cb6904ee8082c7bbf47d35e0f0709703c5ab4b84955c32` | Subject (changed) |
| `.dev/wt10b/src/upms/scope_controls.py` | `ef23bb30da4a7ca39c211f0598b763ddb4b088ee43d2480f3b7cb0419633a4d0` | Subject (changed) |
| `.dev/wt10b/src/upms/similarity.py` | `24a28885d65f5980f34f24f51ce7a6d2b435f22dd3e68dedff68030dbb1021ad` | Subject (new) |
| `.dev/wt10b/src/upms/worker.py` | `b25a503c5332e2a7739ef50ad0296eef0ad48166e14967250ff9ea92b595e7f6` | Subject (changed) |
| `.dev/wt10b/tests/README.md` | `0491b72c0fcef11ce9dd924c4a1fd75d685d99b436163de3c51a744b438b4ec2` | Subject (changed) |
| `.dev/wt10b/tests/review_mutants.py` | `e7fe4fe8c5e36ed0a72e1588f1e2c16facc26d348ce801b80b462922eedc935d` | Subject (changed) |
| `.dev/wt10b/tests/test_deletion.py` | `80298b043dd795645c13af65ebe73057e854122ecde84f57f569d3893a01876d` | Subject (changed) |
| `.dev/wt10b/tests/test_increment10b.py` | `1105715f61f0bee0cdb08abd02d90b21e73ca320d64a2b5fa35a2aec0ac84baa` | Subject (new) |
| `.dev/wt10b/tests/test_increment10b_db.py` | `c332addab44993e2b8b77a4cc0e63f6efab82a4aee092644e2532be260e6b8aa` | Subject (new) |
| `.dev/wt10b/tests/test_increment16b.py` | `c5e7dfaacdd7b545e2c48b86a0702155967cec9856903a49f4cd413a117e35bc` | Subject (changed) |
| `.dev/wt10b/tests/test_migrate.py` | `c83a4050f799d378bed7114bc69492f2cec526a72b7f81038f79eb24d3fac459` | Subject (changed) |
| `.dev/wt10b/tests/test_overview.py` | `2a9e74092c22d80e512c7eb07267b07fc1ced76314a195070c9b3d08fbfac1c2` | Subject (changed) |
| `.dev/wt10b/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` | Context (unchanged in 10b) |
| `.dev/wt10b/src/upms/rendering.py` | `311370f89f3613bfe1014c67595c2ead299ca55958efec115c62defe4b747003` | Context (unchanged in 10b) |
| `.dev/wt10b/src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` | Context (unchanged in 10b) |
| `.dev/wt10b/src/upms/capture.py` | `39f4fdaa2df4272868f33eeb90ef41cbaea2cb5dad25510850ae72d336889e1c` | Context (unchanged in 10b) |
| `.dev/wt10b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in 10b) |
| `.dev/downloads/multilingual-e5-small-614241f/onnx/model.onnx` | `ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665` | The pinned model (untracked, 470 MB; its hash per D-185) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **Chunks (§9.7, CH-1, CH-2, bench plan 1.2).**
   - Are the regions, overlaps, versions and span citations as specified?
   - Do they hold across languages and Unicode edge cases?
2. **Embeddings (§9.2, §9.7, §22, profile).**
   - Is the model pinned and verified before use?
   - Is telemetry disabled in every process?
   - Is version 1 served and version 2 kept apart?
   - Are the vectors correct (prefixes, normalization, pooling) for this model?
3. **The A tier.**
   - Encryption at rest (§9.6), readiness and atomic publication (X27).
   - Admission under 16b's reserve (X25, W-18).
   - Purge of every A copy behind the barrier (CH-3, V-6).
   - Interrupted attempts (X3).
4. **The 0.85 criterion (§12.1, V-23, T55) and the breadth finding above.**
5. **Authorization (core §7.4, F1-man).** Can E5 process anything the scope's binding or a restriction tag does not allow?
6. **SC-I10B-01 to 04.** Is each a real defect in accepted authority, a design choice the implementation can make, or a limit?
7. **Tests and mutants.**
   - Do they test what their case names claim?
   - Does the removal of the inherited tests lose any coverage?
8. **Regression** in `index`, `index_jobs`, `worker`, `coordination`, `deletion`, `purge`, `restore`, `keys`, `daemon`, `cli` and `config`.

## 5. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what the authority requires, without relying on the readings' rationale.

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Review (Claude)` or `# UPMS Slice 1a-core Increment 10b Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, including your disposition of Sol's four and of Claude's breadth finding;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of the new readings (I-191 onward).

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
