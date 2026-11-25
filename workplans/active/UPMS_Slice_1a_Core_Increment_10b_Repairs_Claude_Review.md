# UPMS Slice 1a-core Increment 10b Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude Opus 5.5 (Anthropic family), model ID `claude-opus-5-5`. The author, GPT-6.2 Sol, is OpenAI family.
- **Harness:** a Claude Code subagent, read-only. I used read-only git, grep, sed and sha256sum.
- **One deviation from the constraints:** I ran one Python command (`.dev/env/bin/python -I -c`) to print the installed `regex` and `unicodedata` versions. It loaded no model and wrote no project file. I cannot rule out that the interpreter wrote a bytecode cache.
- **Date:** 25 November 2026.
- **Independence:** I read Astra's round-one review, as the request permits, and no round-two Astra record.

## 2. Files and hashes checked

The request, `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b_Repairs.md`, hashes to `42a4454310b7a106238133fea034653433a7df4a8093c28e30b2375b3707429e` and matches.

Every file in request §3 matches its stated SHA-256:

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md` | `158be2bfc8e686c0b6c2f5d7a6a6af7827365a71e616a92af6c0c369bac68edc` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Claude_Review.md` | `91d5f411f80cdfbaf9ee0e14444572fc53d4ecf8eaea49439dde31366696bc7a` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Astra_Review.md` | `2dac37b4860ff84816d27b33aa297eca2a640ae21210782e19cf4aa2459022a4` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `.dev/runs/s10br1/brief.md` | `7503f58f3aa00bdd78a5e3c38bcd541f715f89ff7c8f9c42e29f188b046beffd` |
| `.dev/runs/s10br1/report.md` | `c5902f42f69302807b6efec5127a99763a75941718fb2b09feb0b0666f26c4b9` |
| `.dev/wt10b2/src/upms/README.md` | `96f6bde324cb38168eef4728e62db49f4c470f3321b92138d89f92f7a02829ff` |
| `.dev/wt10b2/src/upms/chunks.py` | `f76b0b241cc99043928f168b15b7b13415ab5180c823df5d0b1aa6cbc7384784` |
| `.dev/wt10b2/src/upms/coordination.py` | `1ee42c4404ab9d49dfb69f354bf5f9114912619c31f3867d67dfe4dba0b7f91f` |
| `.dev/wt10b2/src/upms/daemon.py` | `cf3e8e00d7b6534ad61b6ebcec960ab3c5ad7833ffad4a6ac60edae4af2d9342` |
| `.dev/wt10b2/src/upms/db/migrate.py` | `4bb54107a6fbfa0590148a72ee83ee62fd43cbb3b3891bfd8d212c2106dc8582` |
| `.dev/wt10b2/src/upms/db/migrations/0021_embedding_coverage.sql` | `ec2b451858bdf1d2700248731f899572b7acfd6f31cb1ecd4414d59272a05334` |
| `.dev/wt10b2/src/upms/deletion.py` | `ad4bbe6bebe42b8606680bdc088a8b7cd3bead3eeb8b7a44335f3bf6f7dfe8f3` |
| `.dev/wt10b2/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` |
| `.dev/wt10b2/src/upms/index_jobs.py` | `f62d3c1d7bc0b8305e6157e0af3e3d3d7eca792f255933488d259b0d23708164` |
| `.dev/wt10b2/src/upms/label_index.py` | `b6cb34ed0631cdc23f3b19dc6b6b5a4b01018b2559c411fa1b11a0c98eddca08` |
| `.dev/wt10b2/src/upms/purge.py` | `9aa85ca5d463e432e0497c2bc97d98c78ba84a3a2c861ba47ee3ba0e187207a7` |
| `.dev/wt10b2/src/upms/reads.py` | `7bc283140daf77dd47193256c47a3ce62b58ee13a5151536412d0e404283ae2e` |
| `.dev/wt10b2/src/upms/similarity.py` | `0457f6459b8f7e515dc3812213b356aee8a4ac1754722121e37f3e6a703694a7` |
| `.dev/wt10b2/src/upms/worker.py` | `e26ccc954f4eae5803084a2d3d0a561c561b4185a4083e377ae2d38cf7bd0df5` |
| `.dev/wt10b2/tests/README.md` | `0d152e1dd7e504874d7cb8f375c45ca15650c4111304d7e2c6f4584eb4d9bc4f` |
| `.dev/wt10b2/tests/review_mutants.py` | `3e6ff99315b8b1f6d4d2181c9d43abc83f2b2914fe7082f5af82602912071946` |
| `.dev/wt10b2/tests/test_increment10b.py` | `28e6da25b619fdd9955b4f16b74f83eb9d444aa9167ce8912a0a4ca9fb188745` |
| `.dev/wt10b2/tests/test_increment10b_db.py` | `205eccbbba829455e49e8b958baceb9e257c45231d942597d4363e03f02ae69f` |
| `.dev/wt10b2/tests/test_index.py` | `d381e1e30f9fa048c7fc436853ce4974d7133be32a63b60dbf612ec45e27c559` |
| `.dev/wt10b2/tests/test_migrate.py` | `f371433d6edbfcb7353b5a611dbbfaec9cf992a194ad10485a9dcd6c752780f6` |
| `.dev/wt10b2/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` |
| `.dev/wt10b2/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` |
| `.dev/wt10b2/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` |
| `.dev/wt10b2/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` |
| `.dev/wt10b2/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

- **Worktree:** `.dev/wt10b2` is at `48535e6b8544e1a41b54281b8f133101b874799c` with a clean working tree. The subject diff, `git diff af1cd50 48535e6`, covers 20 files (+1133/−200).
- **regex pin:** the installed `regex` is 2026.9.29, which equals the pin in `chunks.py`. I could not verify that its sentence-break data is Unicode 18.0.0.

## 3. SERIOUS CHALLENGE

None new.
- SC-I10B-01 to 04 remain as dispositioned in round one, routed to D4, with SC-04 also to the evidence owner for T111.
- Readings I-196 (SC-02), I-197 (SC-01) and I-198 (SC-03, SC-04) state them truthfully and do not claim resolution.
- The 0.85 breadth question remains a D4 calibration matter, and both reviews agree on that.

## 4. Disposition of the round-one findings

### This reviewer's findings

**F-C10B-01 (High): closed.**
- `_begin_a` (`index_jobs.py` around 478-535) now excludes tagged revisions, renderings of excluded or absent sources, and nothing else.
- Fields are guarded by `job.units`, which holds only model inputs.
- Carry-forward drops excluded revisions (`worker.py:220-235`). Readers filter by `similarity.eligible_spans`.
- The exclusion is recorded in the manifest's `input_coverage`, in `serving.a_unprocessed` and in status.
- The rest publishes: `test_X27_C01_…` covers APPEND and MERGE on both versions. I found no path by which an excluded revision or its rendering reaches E5 or a published body.

**F-C10B-02 / F-I10B-A04: closed.**
- No model call remains inside `apply` or `committer.commit`.
- The model loads at `Instance.start`.
- Caller-label inference runs in `_prepare_offer`, before `_write`, under the `ordinary` lane, with a 1 s deadline and `RunOptions.terminate`.
- Commit revalidates readability and processor eligibility (`coordination.py:441-498`).
- Projections read stored vectors only.
- The stall test shows capture and a scope barrier committing during inference.
- Residual: F-C10B-R04 below.

**F-C10B-03: repaired as specified, with two new defects (F-C10B-R02 and F-C10B-R03).**
- Same-version MERGE and REBUILD carry vectors forward.
- The projected size is checked before any inference (`worker.py:236-245`; the test asserts `passage` is never called).
- APPEND is the fallback.
- I note my own part in this: my round-one repair text proposed carrying under REBUILD too, which led to R02.

**F-C10B-04 / F-I10B-A01: closed.**
- Incoming tags are checked before any model call (`_prepare_offer`), and again in `_offer`.
- Stored labels are filtered by tags in `_KEYS` and in `label_index.permitted`, independently of reader authorization.
- A test asserts that the model is never called, and a mutant guards it.

**F-C10B-05: closed.** A table's flag now survives a following blank line and the end of the text (`chunks.py`, `_blocks`). There is a test and a mutant.

**F-C10B-06: closed.** Both dependency clauses (`_block`'s `ren.of_revision`, and `queue_rewrite`) are exercised with rendering vectors in a later APPEND segment, with mutants.

**F-C10B-07: closed for 10b.** An over-long rendered chunk is skipped per chunk, and `output_coverage` and `a_unprocessed` report it. The representation itself stays with D4 (I-197).

**F-C10B-08: closed.**
- Version 1 no longer receives `channel`.
- Version 1 manifests list `payload`.
- Carried inputs are listed as `a_vector`.

**F-C10B-09: closed.** The binding is now `upms.e5@<sha256>`. I-191 states that a bare `upms.e5` no longer grants eligibility, which affects only development instances.

**F-C10B-10: closed.** The comments are corrected and the setext limit is stated.

### Astra's findings

**F-I10B-A01: closed**, as C04 above.

**F-I10B-A02: closed.**
- `queue_rewrite` always enqueues `serving.a_cleanup` for the scope.
- `_corrected_vectors`, under the A worker's advisory lock, deletes the scope's unpublished A bodies and retires abandoned keys, with or without a published segment.
- `_begin_a` defers while cleanup is pending.
- The test covers both cases and inspects every `a_body`.

**F-I10B-A03: closed within the stated limit.**
- `_sentence_characters` applies SB5's ignore rule in both directions, keeping the first ignored character after start of text or a paragraph separator.
- SB6 to SB11 are evaluated on the reduced string and mapped back, so boundaries fall after the attached marks.
- The `ä.B` witness is fixed.
- The version-2 identity names the rules, and the worker refuses a different `regex` version.
- A full UAX #29 conformance corpus is still open, as the README states.

**F-I10B-A04: closed**, as C02 above.

## 5. New findings

### F-C10B-R01: High. One legal key label stops all stored-label embedding, and canonical processing records grow without bound.

**Location:** `src/upms/label_index.py:57-62` (`_pending`: oldest first, `LIMIT 1`, no record of failures) and `:84-138` (`run_once`: commits the manifest and an `uncertain` attempt before inference at `:123`), with `daemon.py:1735-1740` (repeats every 0.5 s and logs `UpmsError`).

**Counterexample:**
1. The owner creates a coordination key labeled `"㌕" * 200`. That is legal: `_string` allows 256 characters.
2. The first offer's foreground inference fails `embedding_input_too_long` and falls back silently; the key commits.
3. `_pending` now returns that key first. `run_once` commits an input manifest, a record and an `uncertain` processing row. `model.query` then raises `embedding_input_too_long`, because the tokenizer gives about 3 tokens per `㌕` (SC-I10B-03's witness), which is more than 512.
4. On the next tick, the same key is picked again.

**Result:**
- About 3 canonical rows per 0.5 s, permanently.
- No later registry label is ever embedded, so the fourth criterion stops working tenant-wide.
- The ordinary lane is taken on every tick.

Any other deterministic failure loops the same way, for example a destroyed unit-data key making `_open` raise.

**Bounded repair:**
- Record a terminal per-key outcome (a `failed` processing row, or a label coverage entry with a reason) and exclude those keys in `_pending`.
- Order so that one failure cannot hold the head of the queue.
- Check the token count of `query: ` plus the normalized label before `begin`, and record it as `embedding_input_too_long` coverage instead of attempting inference.
- Add a test with an over-long label followed by an ordinary label: the second is embedded, and attempt rows stay bounded.

### F-C10B-R02: Medium. Carry-forward makes A unrecoverable from one damaged prior body, and an explicit `upms rebuild --tier A` no longer rebuilds from the fidelity plane.

**Location:** `index_jobs.py:479-484` (`complete` checks only that summary and statistics exist, then sets `carry`), `worker.py:225-235` (any failure in `similarity.vectors` or the prior-key lease aborts the build) and `worker.py:137-154` (only `embedding_segment_full` falls back).

**Counterexample:**
1. Corrupt one byte of a published `serving.a_body.postings`, the case D4 §9.3 item 5 anticipates, or make a prior segment's key unavailable.
2. `ready_scopes` still reports the scope ready. After 45 s, `schedule` picks MERGE.
3. Every MERGE carries the damaged body and fails with `payload_unavailable{embedding_segment}`. APPEND is never selected again.
4. `upms rebuild --tier A` (REBUILD, `complete` is true) carries the same body and fails too.

**Result:**
- A stops advancing, the C01 symptom by another route.
- One `uncertain` attempt is committed per poll.
- D4 §9.5's "every serving-plane structure is rebuildable from the fidelity plane" (R1) fails for A.

**Bounded repair:**
- Never carry for an explicit rebuild request (`job.requests`).
- On a carry failure for a prior segment, drop it from `carry` and re-embed its surviving spans from canonical text, or refuse the carry and fall back to a full re-embed.
- Add a test: corrupt one prior body; both MERGE and `rebuild` publish a complete set.

### F-C10B-R03: Medium. Above the cap, every poll commits a doomed MERGE attempt before falling back to APPEND.

**Location:** `worker.py:137-154`, together with `_begin_a`, which commits the manifest, the `uncertain` attempt and a KMS-wrapped segment key before the worker projects the size. Scheduling still selects MERGE, at `index_jobs.py:333-337`.

**Counterexample:**
1. A scope is over 128 MiB of vectors, and the delta's age stays at or above 45 s, because APPEND does not raise the lowest watermark.
2. On every poll (0.5 s), the worker begins a MERGE (canonical rows plus a key wrap), decrypts and re-seals the whole carried body, projects the size, fails, and then runs APPEND.
3. That is roughly 172,800 uncertain attempts and key wraps per day per scope, each paying a full decryption pass.
4. `test_X27_C03_projection_refuses_before_inference_and_append_fits` exercises one such wasted attempt.

**Bounded repair:** in `_begin_a`, project `sum(sizes)` plus an upper bound for the delta before committing anything, and turn an over-cap MERGE into APPEND there. Or have `schedule` choose APPEND for such scopes. Keep 16c's bounded replacement as the real fix.

### F-C10B-R04: Low. The fourth criterion is skipped silently under lane contention or capture priority, and the offer does not say so.

**Location:** `coordination.py:441-479`, `embedding.py:177-207` and `resources.py:150-155`.

**Counterexample:**
- While any ordinary-lane job holds its single slot (an A build can run for minutes), or any capture is in flight, `request_vector` is refused and `_prepare_offer` returns an empty set.
- The offer then omits pairs that only the embedding criterion matches. The saturated test shows this: `db-choice`/`database` would be missed, and only shared tokens match.
- T55's "the key offer showed the existing key" becomes timing-dependent. I-196 states the fallback, but the caller is not told.

**Bounded repair:** add `criteria_unevaluated: ["label_embedding"]` with its reason to the offer result, or give foreground label inference its own bounded admission slot.

### Regression: nothing found

- E1 publication: `publish(job, skipped=())` and `output_coverage` default to `{}`.
- `_block`'s parameter count is 5, matching its placeholders.
- `_clean_fields` purges `a_label` and `a_unprocessed`.
- `reads.Target.embedding_exclusion`.
- `daemon` now gives `record_coordination` capture priority around `_write` only.
- `test_index`'s staged-body assertion.
- Migration 21's grants (the worker has no access to the new tables).

## Decision

**NO-PASS for increment 10b within its stated scope.**

**The counterexample it rests on:** F-C10B-R01. A legal 200-character label permanently stops stored-label embedding tenant-wide and adds canonical records every 0.5 s. The repair is bounded: a terminal per-key outcome, an input-length check before `begin`, and ordering that one failure cannot block.

**Also to repair:** F-C10B-R02 and F-C10B-R03 (Medium). Both share R01's root, committed attempts repeated without a terminal outcome, and R02 also breaks D4 §9.5's rebuild guarantee for A.

**Carried, not blocking:** F-C10B-R04 (Low).

**What I checked:** every round-one finding from both reviews is repaired as dispositioned in §4. I read the full subject diff for repaired behavior, tests, mutant intent and regression in `index_jobs`, `worker`, `similarity`, `label_index`, `coordination`, `embedding`, `chunks`, `daemon`, `purge`, `deletion`, `reads` and migration 21.

**Any later PASS** stays conditional on the whole suite passing and on all `c10b_` mutants being killed by their intended tests. `.dev/logs/wt10b2_unix1.log` had not finished when I read it.

## Closing questions

**Material findings.**
- F-C10B-R01 (High);
- F-C10B-R02 and F-C10B-R03 (Medium);
- F-C10B-R04 (Low);
- the closure of C01 to C10 and A01 to A04 as stated in §4.

I launched no agents.

**Realized results and null envelope.** I produced no results and prepared no gate evidence.
- I reviewed Sol's repair report (85 focused tests, 47 plus 4 mutants reaching their assertions) and the unfinished whole-suite log at `48535e6`, as reported, without rerunning anything.
- My only execution was the one Python command reading module versions (§1).
- I did not examine:
  - test execution;
  - model outputs or token counts. R01's token count rests on SC-I10B-03's reported three tokens per `㌕`;
  - the Unicode data version inside `regex`;
  - timing, concurrency under load, or KMS behavior;
  - retrieval (11).

**Variants.** None. I evaluated no analysis, pipeline, model or parameter variant.

**Recorded tensions against accepted D1 and D2.**
- **Searched in round one:** D2 1.11 for key-label similarity, the 0.85 threshold and filtering; core 6.29 §5.4 and §7.4; evidence T111 and F1-man; semantic history.
- **Searched this round:** D4 §9.3 and §9.5 for the rebuild guarantee relied on in R02.
- **Found:** no new tension. The core §7.4 versus T111 tension (SC-I10B-04) remains routed.
- **Not reached:** remote records, D1 1.22 (not relied on) and Astra's round-two record.
