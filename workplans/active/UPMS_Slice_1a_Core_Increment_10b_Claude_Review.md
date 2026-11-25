# UPMS Slice 1a-core Increment 10b Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude Opus 5.5 (Anthropic family), model ID `claude-opus-5-5`. The author, GPT-6.2 Sol, is OpenAI family, so this review is from outside the author's family.
- **Harness:** a Claude Code subagent, read-only. I ran only read-only git commands, grep, sed and sha256sum. I ran no tests, no PostgreSQL and no model. I hashed the model files and did not load them.
- **Date:** 25 November 2026.
- **Independence:** I did not open `UPMS_Slice_1a_Core_Increment_10b_Astra_Review.md`.

## 2. Files and hashes checked

The request itself, `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`, hashes to `158be2bfc8e686c0b6c2f5d7a6a6af7827365a71e616a92af6c0c369bac68edc` and matches.

Every file in request §3 matches its stated SHA-256:

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Decision_Downloads_2026-11-25.md` | `e391183452b16898a4b6e75468bd5bbd71050fca0d9356f8bf22f935bb7febbc` |
| `.dev/runs/s10b/brief.md` | `e80155a72295430e2871d1e328debcfb402beea6bfa86393015d7d21369038ed` |
| `.dev/runs/s10b/report.md` | `64b2090673199cc611ea3ec5ffa7aff045d714b9ff1f83cab9c2e777c96bb460` |
| `.dev/runs/s10bf1/brief.md` | `3d1bf5fd8243dd48527a92539171b843e876727a2325b238cf624230a2a79208` |
| `.dev/runs/s10bf1/report.md` | `111fc09029883e1c8ab907f88ba799c39ecd407ff1c42f702dced6aa4f51a365` |
| `.dev/downloads/multilingual-e5-small-614241f/onnx/tokenizer.json` | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` |
| `.dev/downloads/multilingual-e5-small-614241f/onnx/model.onnx` | `ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665` |
| `.dev/wt10b/src/upms/README.md` | `6d363fb72e7beeb5d58490adf382aa9d551fd799d99356884d65f680fcef6a7d` |
| `.dev/wt10b/src/upms/bootstrap.py` | `24f2d9dad77f26f4d260171e4b1a734d2bfda83ee62cca14e19c44fe88ad687f` |
| `.dev/wt10b/src/upms/chunks.py` | `fb303e89f9afcb7fc8060bab2ca041b02df42576aab0b17a4d8ddda59afba2ae` |
| `.dev/wt10b/src/upms/cli.py` | `6629e556794573b57224c4d626156c949cb4bad46cb3b256e973606061fbaa88` |
| `.dev/wt10b/src/upms/config.py` | `240c3e7bc4514a690e7556066e01129036ec7e54241123ca6286bedc2a70ea65` |
| `.dev/wt10b/src/upms/coordination.py` | `b41002bb4fea3b29744373b7b3dc6b6f521a7e6e314a62917ff8a34ce771fef4` |
| `.dev/wt10b/src/upms/credentials.py` | `0814d46a4570ef640cf7769a7e02503f92d67860c8fe7a37ea623c2abd980f53` |
| `.dev/wt10b/src/upms/daemon.py` | `949b96d6fd82666dcc982fe9ac38a4a27c5a9bb8ed6844ac842c11f8c8893b18` |
| `.dev/wt10b/src/upms/db/migrate.py` | `57514b8ddac802871e88bbeb5b8b99c5bce346fedf8f48d1ff6125e1d4376801` |
| `.dev/wt10b/src/upms/db/migrations/0020_similarity.sql` | `9662dc75b97fda11d7c19ad0974bdba0622f621816b60676ce6e0a4476d29095` |
| `.dev/wt10b/src/upms/deletion.py` | `f3655bbe5c106082927425efd1148f4d0e0bf83e2f81d80adfcd0e06ddfb1f22` |
| `.dev/wt10b/src/upms/delivery.py` | `aed574ead19c40ce5fac8af04a846d83a9257e90f3aae04838af04c9109ee6d9` |
| `.dev/wt10b/src/upms/embedding.py` | `6d021b92b5014f197a448aa09d74b9b59f60913ba4f03a0378eeee3da6bcf564` |
| `.dev/wt10b/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` |
| `.dev/wt10b/src/upms/index_jobs.py` | `a6ac7e0cca483a55863752393d4a49bb940b03749b30bd4067166b63d8c1de9b` |
| `.dev/wt10b/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` |
| `.dev/wt10b/src/upms/lifecycle.py` | `ea69bb792fc9b1f1e86cac0a27a64d1969782e7993f8cb442c1d85acea4d95e4` |
| `.dev/wt10b/src/upms/purge.py` | `c4174950b240e9c026f2e9e827b749d0b8f16fb36888ce71a02334db8ec8e070` |
| `.dev/wt10b/src/upms/restore.py` | `17f8e7d17c9d6e2c83db03a8e56d5ff89c404748d7237b5cad7ed3583c9f1575` |
| `.dev/wt10b/src/upms/restore_coverage.py` | `69c90f7b4bc0c549b5cb6904ee8082c7bbf47d35e0f0709703c5ab4b84955c32` |
| `.dev/wt10b/src/upms/scope_controls.py` | `ef23bb30da4a7ca39c211f0598b763ddb4b088ee43d2480f3b7cb0419633a4d0` |
| `.dev/wt10b/src/upms/similarity.py` | `24a28885d65f5980f34f24f51ce7a6d2b435f22dd3e68dedff68030dbb1021ad` |
| `.dev/wt10b/src/upms/worker.py` | `b25a503c5332e2a7739ef50ad0296eef0ad48166e14967250ff9ea92b595e7f6` |
| `.dev/wt10b/tests/README.md` | `0491b72c0fcef11ce9dd924c4a1fd75d685d99b436163de3c51a744b438b4ec2` |
| `.dev/wt10b/tests/review_mutants.py` | `e7fe4fe8c5e36ed0a72e1588f1e2c16facc26d348ce801b80b462922eedc935d` |
| `.dev/wt10b/tests/test_deletion.py` | `80298b043dd795645c13af65ebe73057e854122ecde84f57f569d3893a01876d` |
| `.dev/wt10b/tests/test_increment10b.py` | `1105715f61f0bee0cdb08abd02d90b21e73ca320d64a2b5fa35a2aec0ac84baa` |
| `.dev/wt10b/tests/test_increment10b_db.py` | `c332addab44993e2b8b77a4cc0e63f6efab82a4aee092644e2532be260e6b8aa` |
| `.dev/wt10b/tests/test_increment16b.py` | `c5e7dfaacdd7b545e2c48b86a0702155967cec9856903a49f4cd413a117e35bc` |
| `.dev/wt10b/tests/test_migrate.py` | `c83a4050f799d378bed7114bc69492f2cec526a72b7f81038f79eb24d3fac459` |
| `.dev/wt10b/tests/test_overview.py` | `2a9e74092c22d80e512c7eb07267b07fc1ced76314a195070c9b3d08fbfac1c2` |
| `.dev/wt10b/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` |
| `.dev/wt10b/src/upms/rendering.py` | `311370f89f3613bfe1014c67595c2ead299ca55958efec115c62defe4b747003` |
| `.dev/wt10b/src/upms/analyzer.py` | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` |
| `.dev/wt10b/src/upms/capture.py` | `39f4fdaa2df4272868f33eeb90ef41cbaea2cb5dad25510850ae72d336889e1c` |
| `.dev/wt10b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

- **Worktree:** `.dev/wt10b` is at `af1cd504781d5202dea9cd2776f30508c5e819fc` on branch `upms-increment-10b`, with a clean working tree. The subject is `git diff c93f4ae af1cd50` (37 files, +2142/−111).
- **D-185:** the pinned model and tokenizer hashes in `embedding.py:14-15` equal D-185's rows and the bytes on disk.

## 3. SERIOUS CHALLENGES and dispositions

### Sol's possible challenges

**SC-I10B-01 (D4 §9.4, §9.7): upheld. It is a real gap in accepted D4; route it to D4.**
- D4 §9.4 requires the chunk's rendered text (the original with all insertions in place) to be embedded. Nothing bounds the length of the insertions, but the pinned model takes at most 512 positions.
- The witness is legal: 600 one-token insertions into a short span (`tests/test_increment10b.py:244-252`).
- D4 must say what the rendering vector is in that case. Options:
  - window the rendered text the way the chunker windows original text;
  - bound insertions per chunk at `add_rendering`;
  - skip the vector and report it in `processing.unprocessed`.
- Urgency is low, because version 2 is not served. The implementation's interim handling is too broad (F-C10B-07).

**SC-I10B-02 (core §8.4; D4 §9.2, §12.1): upheld as an open D4 reading, not an implementation defect.**
- Core §8.4 and D4 §9.2 require a committed manifest before a processor receives input. D4 §12.1's first call "commits nothing", even though this code already stores the offer's result record.
- The foreground comparison has two kinds of input:
  - the caller's own new label, which is request content, like query text;
  - labels of other readable open records, which is stored content.
- The same question will arise for every query vector in increment 11, so one D4 ruling should cover both.
- A conservative realization is available without waiting:
  - embed registry-entry labels in a background processing job with a manifest, as A does;
  - embed only caller-supplied text in the foreground, under whatever ruling D4 gives for query text.
- It does not block 10b on its own, but see F-C10B-02 and F-C10B-04.

**SC-I10B-03 (D4 §9.7; bench plan 1.2 §2): a limit of the D4 text's precision, not a defect.**
- When the tokenizer maps one scalar to several tokens (`㌕`), a byte-range overlap of exactly 32 tokens can be impossible.
- Rounding outward to whole scalars (33 tokens), while keeping the 256-token maximum, is a design choice inside D4's delegated space. The code realizes it at `chunks.py:182-187`; the test is at `test_increment10b.py:163-172`.
- D4 should record "at least 32 tokens, rounded outward to whole scalars" at its next revision. It is not serious.

**SC-I10B-04 (core §7.4; evidence F1-man, F-TAG and T111): upheld as a SERIOUS CHALLENGE. It is a real tension in accepted authority; route it to D4, consulting D3, and to the evidence owner.**
- Core §7.4 says every processor must satisfy a record's tags. Neither D4 nor profile 0.60 defines how a processor satisfies a tag, and `authz.TAG_SEMANTICS` is empty, so every tag denies.
- Evidence T111 ("an `embargo`-tagged event feeds an embedding…") and F1-man's positive tag-union branch therefore cannot be realized in a conforming pilot.
- Refusing to send tagged input to E5 is correct under the conservative reading. Refusing the whole scope is not required (F-C10B-01).

### Claude's breadth finding

**Breadth of the 0.85 criterion: a limit and a D4 value question. It is not an implementation defect and not D2.**
- **Realization:** the code applies ≥ 0.85 inclusively (`coordination.py:63-70`) to normalized labels embedded with the served version's `query: ` prefix. That faithfully realizes D4 §12.1.
- **Ownership:**
  - D2 1.11 does not own key similarity; I searched it for key offers, labels and 0.85 and found nothing.
  - Core 6.29 §5.4 says only that similarity "comes from labels, normalization and retrieval, and is an inert proposal".
  - The 0.85 value is a D4 initial default (§12.1), so revisiting it is a D4 decision, adoptable under workplan increments 17 and 18.
- **Effect:** E5's cosine scores are compressed toward high values. An absolute threshold is therefore weakly discriminating: `dog`/`database` at 0.860 passes, while `apple`/`pear` falls below.
  - The harm is precision only: noisy offers, and false `possible_duplicate_key` cues on both records.
  - There is no safety or correctness harm, because cues are never conflicts.
- **Evidence:** one exploratory pair is weak. Before any value changes, measure the false-cue rate on a labeled set of unrelated and related label pairs in the pilot languages.
- **Options for D4:**
  - a recalibrated threshold for this model and prefix;
  - a model-relative rule, such as top-k with a margin.
- After that, V-23's 0.84 near-miss negative should be a real-model pair rather than a stub score.

### My own SERIOUS CHALLENGE

None beyond SC-I10B-01 and SC-I10B-04 above.

## 4. Findings

### F-C10B-01: High. One restriction-tagged record halts A publication for its whole scope, permanently.

**Location:** `src/upms/index_jobs.py:480-488` (`_begin_a`), with `index_jobs.py:333-337` (scheduling) and `scope_controls.py:113-121` (the tag control).

**The rule:** every A job includes every surviving revision of the scope from `first` (1 for MERGE and REBUILD). If any of them carries a tag outside `SATISFIED_TAGS`, which is empty, the job raises `processor_ineligible{embedding_restriction_tags}`.

**Counterexample:**
1. A scope has E5 bound and A published.
2. The owner adds `embargo` to one existing event through the restriction-tag control, or captures one tagged record.
3. New captures arrive. Within 45 s, `schedule` selects MERGE because the oldest span above the lowest watermark is old.
4. Every MERGE is refused in `_begin_a`. APPEND is never selected again, because the MERGE branch takes precedence.

**Consequences:**
- A for that scope never publishes again.
- `coverage.unindexed_spans.A` grows without bound.
- D4 §9.3 / annex R15's bound (publish before the delta exceeds 10,000 spans or 60 s) cannot be met.
- The similarity route, which is this slice's cross-language path (D4 §9.2), is lost for the scope.

**Evidence that it is real:**
- The pilot's F-TAG fixture and T14/T111 tag events by design.
- This is exactly the failure Claude's first Unix run hit (seven A errors).
- `af1cd50` resolved those errors by removing the tagged fixtures. `test_increment10b_db.py:112-118` asserts the whole-job refusal as correct.

**Why exclusion is the right shape:** under segment granularity, core §7.4's tag union would make a segment that included a tagged input unreadable to every reader anyway. Excluding is both what serving needs and what D4 §9.7's coverage rule ("a revision not yet embedded is reported in `processing.unprocessed`") permits.

**Bounded repair:**
- In `_begin_a`, exclude from `units` every revision whose tags the processor does not satisfy. Also exclude every rendering whose source is excluded.
- Record the excluded count in the manifest's `input_coverage` with reason `processor_ineligible`, and keep them in `unprocessed_embeddings`.
- Publish the rest.
- Add a test: two events, one tagged; MERGE and APPEND both publish the untagged one.
- Add a mutant: "refuse the whole job".

### F-C10B-02: Medium. Label-embedding inference runs inside the single committer's critical section.

**Location:** `src/upms/coordination.py:458-467` (`_offer`), reached from `record` → `_write` → `committer.commit` (`committer.py:487`, `with self._commit_lock`). Lazy model load is at `embedding.py:152-158`, configured at `daemon.py:148-149`.

**Counterexample:**
- The first key offer after `upmsd` starts reads 470 MB, hashes it with SHA-256 and builds an ONNX session while it holds `_commit_lock` and the open canonical transaction.
- Every later offer runs one E5 inference per distinct label of every readable open record of that kind.
- Estimated from P-7's 72 spans/s at one thread: about 7-14 s for 1,000 open records.
- Meanwhile captures, barrier commits and release-record commits wait. That inverts D4 §16's queue order (barriers and purge, then capture, then embedding).

**Bounded repair:**
- Load the model at daemon start, outside the lock.
- Compute label scores from a read snapshot before `committer.commit`. Inside the transaction, re-validate only the candidates' readability.
- Or use background-embedded label vectors, which also resolves SC-I10B-02 for stored inputs.

### F-C10B-03: Medium (scaling; carry with a named destination). Every A MERGE re-embeds the entire scope, and above the body cap it loops without progress.

**Location:** `src/upms/index_jobs.py:469-473` (MERGE gives `first = 1`), `worker.py:190-205` (`_seal_a` embeds every row from `segment.first`), `index_jobs.py:333-337`, and `similarity.py:75-76` (cap check after each embedding).

**Counterexample:**
- Under continuous capture, MERGE recurs about every 45 s.
- Each MERGE re-runs E5 over every chunk, even though `similarity.rewrite` already shows how to carry vectors forward without the model.
- At P-7's 72 spans/s (one thread, batched short spans), a scope above about 3,000 chunks cannot finish a merge inside R15's 60 s.
- Above about 75,000 vectors (128 MiB at roughly 1.7 KB per sealed vector), each MERGE embeds up to the cap, then fails with `embedding_segment_full`. MERGE is selected again on the next poll, and APPEND never is.
- The README's "10b limits" states that the replacement defers. It does not state the repeated full-cost failure or the loss of appends.

**Bounded repair:**
- In MERGE (and REBUILD under an unchanged version), decrypt and carry forward the prior same-version vectors that survive. Embed only spans above the highest watermark.
- Refuse before embedding when the projected body exceeds the cap.
- Fall back to APPEND while the bounded multi-segment replacement is owed (16c).

### F-C10B-04: Medium. The label path sends to E5 the label of a record its author is tagging.

**Location:** `src/upms/coordination.py:519-520` with `:446-467`.

**Counterexample:**
- The first `record_coordination{key: {label: "atlas launch"}, restriction_tags: ["embargo"]}` reaches `_offer`.
- `_offer` embeds "atlas launch" with E5 after checking only the scopes' processor binding. It never looks at `_tags(args)`.
- Under the implementation's own reading (SC-I10B-04: E5 does not satisfy `embargo`), the processor receives the content of an embargo record.
- Stored tagged records are not exposed this way, because `tags_allow` denies all readers, so `_open_rows` never yields them.

**Bounded repair:**
- In `_offer`, skip the label-embedding criterion when `_tags(args)` is not a subset of `embedding.SATISFIED_TAGS`.
- Add a test and a mutant.

### F-C10B-05: Low. A Markdown table followed by a blank line loses its "lines" unit rule.

**Location:** `src/upms/chunks.py:149-156`. The blank line sets `kind = "gap"`, and the next `yield` reports `kind == "table"` as False. The same happens at `:164-165` when the text ends with a blank line.

**Counterexample:**
- Under version 2, take a table of more than 256 tokens whose cells contain "Done. Next", followed by `\n\nAfter.`.
- The table is split by sentence cuts inside rows. Packing to 200 tokens can end a chunk mid-row.
- That breaks D4 §9.7 item 3 (lines are a table's units; a fitting unit is never split; C-9.7-4).

**Bounded repair:**
- Record the block's table flag when the block opens, not when it closes.
- Add a test with a large table followed by a blank line.

### F-C10B-06: Low (test discrimination). CH-3 and V-6 cannot detect a missing segment-selection clause.

**Location:** `tests/test_increment10b_db.py:308-348`. The production clauses are `deletion.py:432-437` (the A clause) and `similarity.py:222-233` (`ren.of_revision`).

**Counterexample:**
- The test builds one version-2 segment holding both the sources and their renderings.
- Dropping `ren.of_revision = %s` from `queue_rewrite`, or the A clause from `_block`, is invisible whenever a rendering vector lives in a later APPEND segment than its source.
- No `c10b_` mutant covers either clause.

**Bounded repair:**
- Build version 2 over the sources, add the renderings, then build in APPEND mode, so the rendering vectors sit in a second segment.
- Rerun the four operations.
- Add mutants that drop each clause.

### F-C10B-07: Low. An over-long rendered chunk fails the whole version-2 build of its scope.

**Location:** `embedding.py:101-103`, propagated through `worker.py:207-229`.

**Counterexample:** under the SC-I10B-01 witness, every version-2 build of that scope fails while the rendering exists, so the bench can never evaluate version 2 there.

**Bounded repair, pending D4's ruling:** skip that rendering vector, record it with `reason: embedding_input_too_long` in the job's coverage, and publish the rest.

### F-C10B-08: Low. The version-1 manifest omits an input the worker receives.

**Location:** `index_jobs.py:596` against `:496-498`.

**Issue:** under version 1, `index_fields` returns `channel`, but the manifest lists only `payload`. The model never sees the channel, but core §8.4 names "every input".

**Bounded repair:** omit `channel` from version-1 fields, or list it in the manifest.

### F-C10B-09: Low. The processor binding is a bare name.

**Location:** `embedding.py:16`, `bootstrap.py:70-71`, `scope_controls.py:24-25`.

**Issue:** D4 §14.6's restore review names eligible processors "by exact binding: processor identity, version, model hash and endpoint". The stored binding is `upms.e5`. It holds today only because the code pins the hash, so a later code change to another model would be covered silently by the old binding.

**Bounded repair:** store `upms.e5@<model sha256>`, or state this reading in I-191 and route it to D4.

### F-C10B-10: Info (documentation)

- `chunks.py:133-134` says line wraps become boundaries "only when no larger sentence unit can be preserved". The code always adds them (UAX #29 SB4). That is consistent with D4's literal "UAX #29 sentence boundaries", but it splits soft-wrapped sentences.
- Setext headings take only the last paragraph line, unlike CommonMark.
- Both fall within the stated "Markdown and Unicode conformance unverified" limit. Correct the comment.

### Checked with no finding

**Embeddings:**
- Verify before use: the model and tokenizer bytes are hashed, then handed to the parsers, so there is no time-of-check/time-of-use gap.
- Tokenizer truncation is disabled.
- Telemetry: `ORT_DISABLE_TELEMETRY=1` is set at every process start (`process.py:9`) and before import, and `disable_telemetry_events()` is called.
- Vectors: E5's masked-mean pooling, L2 normalization and little-endian `float32`.
- Prefixes: version 1 puts `query: ` on stored text and queries; version 2 uses `passage: ` plus the header and a line break.
- The header is shortened from the root, carries no person identity and stays under 48 tokens.
- Version separation:
  - the version identity covers every constituent;
  - the served version is 1 and the scheduler uses only it;
  - readiness is keyed by version;
  - publication replaces only same-version prior segments;
  - readers reject other versions.

**Chunks:**
- Region coverage and disjointness, sections and heading paths, citation clipping and determinism.
- Window overlap of 32 tokens on aligned text.
- Version-1 windows stay inside a span.

**The A tier:**
- Encryption at rest:
  - AES-GCM per vector, with associated data binding the segment and ordinal;
  - the body digest is authenticated in the summary;
  - the segment key is wrapped by the scope key and rewrapped on rotation (`keys.py:147-160`);
  - lease deadlines are enforced.
- Publication is atomic: the `segment.mid_publish` rollback test, and the old set serving during a rebuild.
- An interrupted attempt stays `uncertain`, and the retry gets a new identity.
- Admission: disk reserve at begin and publish, lanes, capture priority and purge priority.
- Physical purge covers deletion, redaction and correction (deletion `units()` includes renderings). Archive restores leave A not ready until rebuilt, and contained scopes are excluded.

**Retrieval primitives:** the flat reader filters by survival and eligibility before scoring, as D2 §5.2 requires, and groups by chunk before top-k.

**Regression:**
- The E1 and E2 purge refactor (`_rewrite_exact`) keeps its prior behavior, and its key retirement uses the same SQL.
- `keys._derived_in_use` correctly excludes A from index-key use.
- The CLI `init` regression is fixed.

**Removed inherited tests:** no coverage is lost against `c93f4ae`. The 32 deletion tests still run in `DeletionCase`, and the inherited copies existed only at `0b1d4b2`. The removal did, however, mask the symptom of F-C10B-01.

## 5. Disposition of readings I-191 to I-195

- **I-191 (local model and eligibility): accepted.** F-C10B-09 should be recorded in it. One intra-op thread is acceptable for 10b; P-7's 72 spans/s at one thread bears on F-C10B-03.
- **I-192 (chunks and model inputs): accepted.** These parts are legitimate D4-delegated layout choices: the header format `channel | root > leaf`, the suffix kept for an over-long leaf, the clipped citations, and one rendering vector per chunk intersecting the source span (D4 §9.4's "covers"). F-C10B-05 remains to repair.
- **I-193 (A publication and lanes): accepted with F-C10B-01 and F-C10B-03.** The manifest before input, the one-transaction flip and the A-last ordinary lane are correct. "Defers when an input carries an unbound tag" must become a per-revision exclusion.
- **I-194 (use and retirement): accepted.** Body authentication by segment and ordinal, grouping before the cap, fresh-snapshot rejection, purge rewrite and the correction work table all match D4 §9.4, §12.3 and §12.5-§12.7. Test discrimination is weak (F-C10B-06).
- **I-195 (comparable labels): accepted as a realization of ≥ 0.85, subject to F-C10B-02, F-C10B-04 and SC-I10B-02.** The value's fitness is routed to D4, as in §3.

## Decision

**NO-PASS for increment 10b within its stated scope.**

**The counterexample it rests on:** F-C10B-01, a concrete and reachable product trajectory. One `embargo` tag, added through the restriction-tag control or captured with a record, permanently stops A publication for its scope. That breaks D4 §9.3 / annex R15's publication bound and the realized X27 branch "the indexer publishes at either limit". The repair is bounded: exclude ineligible revisions per revision and report them as unprocessed.

**Also to repair in the same round, one line each:**
- F-C10B-04 (tag gap on the label path);
- F-C10B-05 (table flag).

**Carried with named destinations, not blocking:**
- F-C10B-02: before increment 11, whose query embedding raises the same issue;
- F-C10B-03: 16c's bounded tier-1 batches;
- F-C10B-06 to F-C10B-10.

**What I checked:** everything in §4's "checked with no finding" list, against D4 0.51 §8.4, §9.1-§9.7, §12.1, §12.3-§12.7, §14.6, §16, §22 and §24; core 6.29 §5.4, §7.1, §7.4 and §8.2-§8.5; annex R15; D2 1.11 §4, §5, §6 and §8; evidence 1.53's CH-1 to CH-3, X3, X25, X27, F1-man, T55, V-6, V-23, V-30, T111, F-STRUCT and the reference chunker; profile 0.60's similarity row and P-7; bench plan 1.2 §2; and workplan candidate 4's increment 10 and §4.1.

**Any later PASS** stays conditional on the whole-suite run at the repaired tip and on every `c10b_` mutant being killed by its intended test. At my reading, Claude's whole-suite log at `af1cd50` (`.dev/logs/wt10b_unix2.log`) had not finished.

## Closing questions

**Material findings.** F-C10B-01 (High); F-C10B-02, F-C10B-03 and F-C10B-04 (Medium); F-C10B-05 to F-C10B-09 (Low); F-C10B-10 (Info). Also SC-I10B-01 and SC-I10B-04, upheld and routed to D4 (SC-I10B-04 also to the evidence owner). I launched no tools or agents beyond read-only shell commands.

**Realized results and null envelope.** I produced and ran no results and prepared no gate evidence. I reviewed reported results:
- Sol's two reports;
- the tails of Claude's logs (`wt10b_unix1.log`: 1,173 tests, 1 failure and 10 errors at `0b1d4b2`; `wt10b_unix2.log`: unfinished; the `m10b_s*.log` shards from `a8500d4`, which the request marks as not evidence).

Material areas I did not examine:
- test execution or mutant kills;
- the model's actual outputs, ONNX output names and any score, including the 0.886 and 0.860 values, which I took as reported;
- timing, so the throughput figures in F-C10B-02 and F-C10B-03 are estimates from P-7;
- the full UAX #29 and CommonMark conformance of `chunks.py`;
- the restore paths beyond the A readiness lines;
- the increment-11 retrieval assembly.

**Variants.** None. I evaluated no analysis, pipeline, preprocessing, model or parameter variant.

**Recorded tensions against accepted D1 and D2.**
- **Searched:** D2 1.11 for key-label similarity, 0.85, filtering and embedding versions (§4 to §8); core 6.29 §5.4, §7.4 and T55; evidence 1.53's T111, F1-man and T14 against core §7.4; `history/SEMANTIC_EVOLUTION.md` and the active review records for 0.85, label embedding and processor tags (excluding the Astra 10b review).
- **Found:**
  - the core §7.4 versus evidence T111/F1-man tension (SC-I10B-04);
  - no recorded tension on the 0.85 criterion. D2 is silent on it, so it is a D4 value.
- **Could not reach:** remote issues, private review records, and D1 1.22, which I did not open because no judgment here relied on it.
