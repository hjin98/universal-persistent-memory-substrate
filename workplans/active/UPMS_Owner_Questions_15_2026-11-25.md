# UPMS Owner Questions, Set 15: Increment 10b (25 November 2026)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

This set follows set 14 (`UPMS_Owner_Questions_14_2026-11-25.md`). Its questions stand. Increment 10b (chunks, embeddings and the A tier) was built after your download permission (D-185).

**Status.**
- **The review.** Increment 10b passed Astra's independent review in round nine, at `e7a5020` on branch `upms-increment-10b10`. The PASS was conditional; the review is recorded in `4515419`.
- **Who did what.** Sol (Codex) built it. Claude repaired rounds two to nine, and Astra reviewed each round.
- **The conditions are met** (evidence committed in `07af29c`):
  - **The whole suite** ran alone at `24211c4`, whose source is identical to `e7a5020`: 885 tests, OK, 1 skipped.
  - **All 63 `c10b` mutants** are killed by their intended tests.
- **What passing means.** No contract case closes before increment 16 (workplan §4.1). The pass covers the implementation and the branches it exercises.

Most repair rounds turned on one D4 rule: a similar-key offer must reveal nothing about records the caller can no longer read. That covers its records, its counts and its diagnostics. Each round's witness was narrower than the last. The questions below are the ones the repairs could not settle.

## 1. The 0.85 label-similarity default with this model

**The observation.** D4 §12.1 offers an existing key, and cues a possible duplicate, when two labels' embeddings have cosine similarity of at least 0.85. With the pinned `multilingual-e5-small`:
- the intended pair `db-choice` / `database` scores **0.886**;
- the unrelated pair `dog` / `database` scores **0.860**, which also passes;
- `apple` / `pear` falls below.

E5's similarities are compressed toward high values, so an absolute cutoff discriminates weakly.

**The consequence.** The harm is precision only: noisy key offers, and false "possible duplicate" cues on both records. Cues are never conflicts, so there is no safety or correctness harm.

**The reviewers:** both call it a D4 value question, not an implementation defect and not a D2 matter (D2 1.11 does not own key similarity).

**Recommendation:** treat 0.85 as provisional. Recalibrate it at the development calibration (increment 17), on a labeled set of related and unrelated label pairs in the pilot languages, with fresh confirmation data and no tuning to these pairs. The options are a recalibrated threshold for this model and prefix, or a model-relative rule (top-k with a margin). Adopt the result at increment 18.

## 2. Rendered chunks longer than the model's input (SC-I10B-01)

**The gap.** D4 §9.4 requires the rendered text (the original with every insertion in place) to be embedded. Nothing bounds an author's insertions, but the model takes at most 512 positions. A legal rendering of 600 inserted words exceeds it.

**What the implementation does now:** it skips that one rendering vector, records `embedding_input_too_long` in coverage, and publishes the rest.

**Both reviewers sustain it** as a gap in D4.

**The options:**
- window the rendered text as the chunker windows original text;
- bound insertions per chunk at `add_rendering`;
- declare the vector unavailable and report it.

**Recommendation:** window it, in D4 0.52, as part of embedding version 2's definition. Version 2 is not served, so this is not urgent.

## 3. Foreground model calls on request content (SC-I10B-02)

**The gap.** Core §8.4 and D4 §9.2 require a committed processing manifest before a processor receives input. The first key offer must compare the caller's new label, which is request content not yet committed. Increment 11 raises the same question for every query vector.

**What the implementation does now (reading I-196):**
- **Stored labels** of existing records are embedded by background jobs with committed manifests.
- **The caller's own label** is embedded before commit, under processing admission and a 1 s deadline, and is revalidated at commit. It is treated like query text.

**Recommendation:** in D4 0.52, state that request content (a caller's label, a query) may be embedded transiently for that request without a manifest, provided it is not retained and its result is withheld or released under the usual rules. One ruling covers 10b and 11.

## 4. The exact 32-token overlap (SC-I10B-03)

**The gap.** With the pinned tokenizer, some characters map to several tokens. A repeated `㌕` is 3 tokens each, so an overlap of exactly 32 tokens can be impossible without splitting a character.

**What the implementation does:** "at least 32 tokens, rounded outward to whole characters", keeping the 256-token maximum.

**Recommendation:** record that wording in D4 0.52 and bench plan 1.3. One reviewer calls it a precision limit, the other a specification gap; both accept the realized rule.

## 5. Embargo-tagged records and the model (SC-I10B-04)

**The gap.** Core §7.4 says every processor must satisfy a record's restriction tags. No document defines how a processor satisfies a tag, so every tag denies the model. Evidence T111 ("an `embargo`-tagged event feeds an embedding") and F1-man's positive tag branch therefore cannot be realized.

**What the implementation does:** it excludes tagged revisions from embedding, reports them as unprocessed, and indexes the rest. An earlier version refused the whole scope, which both reviewers rejected.

**Recommendation:** decide whether any tag may be satisfied by the local model. If none, revise T111 and F1-man's positive branch in evidence 1.54. If some, state the rule in D4 0.52.

## 6. Limits recorded in 10b (no decision needed unless you disagree)

These limits are recorded in the reviews and the README; they need no decision unless you disagree:
- **The tests' staging.** The tests make a candidate unreadable by withdrawing it or patching a payload failure, not by revoking a scope; the code path is the same.
- **A failing candidate.** A readable candidate whose registry payload fails refuses the offer (`payload_unavailable`). Its release fails the same way. No offer is answered with its matches erased.
- **Continuations.** A continuation of a key offer is refused (`offer_projection_changed`) when vector availability changes between pages; the caller restarts.
- **Stale comparisons.** Clearing a "stored vector unavailable" flag does not rerun the stored offer's semantic comparisons.
- **Cost.** Every label request is embedded, even when no candidate has a vector: one bounded foreground inference.
- **Owed by 16c:** Unicode and reference-chunker conformance, bounded multi-segment replacement, and X6's timed share.
- **Owed later:** production tag authorization (SC-I10B-04), and qualification at increment 20.
