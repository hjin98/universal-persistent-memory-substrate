# UPMS Owner Questions, Set 10: Increments 8b and 9 (23 November 2026)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

While you were away, increment 8b passed and increment 9 was built and reviewed:
- **Increment 8b** (the walking skeleton's session path) passed Astra's third review (`UPMS_Slice_1a_Core_Increment_8b_Second_Repairs_Astra_Review.md`). Its one nonblocking finding was repaired in increment 9.
- **Increment 9** (the analyzer and the lexical tiers) was written by Sol (GPT-6.2, OpenAI family), as you asked, to put Codex's weekly usage first. Claude integrated it.
  - **The reviews:** three rounds from two reviewers. Both passed the third round, conditional on the mutant runs. The record is in §6.
  - **The rounds:** round one found real defects: wrong matches across token streams, digits dropped in Chinese text, a false prune left uncontained, and key holding during a stall. All were repaired.

Five questions follow. Each has a recommendation. Questions 1 and 2 need amendments to accepted authority, which only you can ratify.

## 1. The delta's definition (SC-I9-01, SC-I9C-01)

**The conflict.** Accepted texts define the delta, the newest spans not yet in a published segment, two ways:
- **"Newest":** D4 0.51 §2, D2 1.11 §2 and annex 6.28 R6 item 3 start it after the **newest** published watermark.
- **"Lowest":** D4 §9.3 and evidence C-9.3-2 start it above the **lowest** watermark of the published set a plan uses.

Both reviewers sustain this.

**Where it stands.**
- **Correctness is unaffected.** The implementation follows the more conservative §9.3 and never misses a span.
- **Cost is affected.** Under "lowest", publishing an append segment never shrinks the delta. Only a full-scope rebuild does, so keeping the delta within its bound needs a full rebuild about every minute as the scope grows.

**Recommendation:** amend D4 §2, §9.3 and evidence C-9.3-2 to one definition. The delta would be the population's spans that no used, published, own-version segment covers, with any gap reported unevaluated. That is "newest" with gaps caught. I would draft it as D4 0.52 and evidence 1.54, for outside review and then your ratification.

## 2. The cadence bound (SC-I9-02, SC-I9C-02)

**The bound and why it fails.** D4 §9.3 and annex R15 say the indexer publishes before the delta exceeds 10,000 spans or 60 s, unconditionally. Three things defeat that:
- one commit can carry more than 10,000 spans;
- a KMS outage stops publication;
- a full rebuild grows with the scope.

Exactness never depends on the bound, since every plan scans the delta exactly. The bound governs cost and latency.

**What the implementation does now.** It reports a miss (the delta's count, its age and `cadence_target_missed`) and claims nothing more.

**Recommendation:** amend R15's row, D4 §9.3 and evidence C-9.3-3 to annex T168's two-branch shape:
- within the stated workload and with the KMS available, meet the bound;
- under overload or outage, report the delta's size and age, with exactness unaffected.

The annex change is D3 (a core annex revision); the rest is D4. I would draft them with question 1.

## 3. Who reviews an increment Sol wrote

**The reading.** The workplan's frozen decision 2 names "Astra's review" as the outside-family review, because it assumed Claude would write the code. For increment 9, which Sol wrote, I read it as requiring a review from outside the author's family:
- **The independent review:** a fresh Claude reviewer.
- **An extra, same-family review:** Astra, as additional scrutiny.

Claude's own small integration fixes were covered by Astra, which is outside Claude's family.

**Recommendation:** confirm this reading for increments Sol writes. Otherwise I return to Claude writing and Astra reviewing, which uses more of Claude's weekly allowance.

## 4. Two downloads

Each is the file the accepted profile pins. Neither is on this machine now.

**(a) The `o200k_base` tokenizer file**, `o200k_base.tiktoken`, SHA-256 `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`, from OpenAI's public tiktoken location. About 3.6 MB; I would confirm the size before fetching it.
- **Without it:** every size is a labelled stand-in's, and `upmsd` releases no agent-facing result outside development.

**(b) The embedding model** `intfloat/multilingual-e5-small`, revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`, from Hugging Face. The files are `onnx/model.onnx` (SHA-256 `ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665`) and `onnx/tokenizer.json`. The size is roughly 0.5 GB; I would confirm it before fetching.
- **Its history:** D-130 approved it for P-7, but that copy is gone.
- **Who needs it:** increment 10 (embeddings) can be developed against a labelled stand-in embedder, but its checks against the real model cannot.

**Recommendation:** permit both downloads, into `.dev/`, each checked against its hash.

## 5. Optional: a Google Drive retention bound (F-I7-02)

Unchanged from the workplan: whether to establish an applicable retention bound (profile §3.5) before increment 14. Both exits from `provider_held` are built either way.

**Recommendation:** no change needed now.

## 6. The record, for reference

| Round | Claude (independent) | Astra (same family) |
| --- | --- | --- |
| 1 | NO-PASS: F-I9C-01, F-I9C-02 | NO-PASS: F-I9-01, F-I9-02, SC-I9-02 |
| 2 | PASS (conditional) | NO-PASS: F-I9R-01 |
| 3 | PASS (conditional) | PASS (conditional) |

**Stated limits carried forward:**
- **F-I9CR-01:** increment 11 must tag query runs before any absence reaches an agent.
- **L-1 to L-4:** KMS cost per span, event spans only, lease scope, and no re-enable after a pruning incident.
- **I-97:** thread scheduling and no zeroing in Python.
- **From 8b:** recovering a right left `sending` after a takeover.

**The mutant runs** killed all 76 mutants by their intended tests, which meets both reviews' condition: 75 over TCP in `tests/review_mutants_result_increment_9_repair2.md`, and the socket-only `c9_worker_core_connection` with Unix-domain sockets in `…_repair2_unix.md`.
