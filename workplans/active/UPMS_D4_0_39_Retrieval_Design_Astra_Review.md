# UPMS D4 0.39 Retrieval Design and Post-PASS Changes Review (Astra)

**Reviewer:** OpenAI family, GPT-6 Astra, through the Codex read-only tool harness; requested invocation: `codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only`.  
**Date:** 9 November 2026, America/Chicago.  
**Governing method:** SSDP 7.2.1.  
**Independence:** Outside the Claude/Anthropic author family. This review is not blind: I read the request, change histories and previous OpenAI review. Those earlier reviews are same-family evidence, not independent-family corroboration. No subagents were used.

## 1. Inputs, identities and coverage

The checkout HEAD was `a4d9d735e63cfb41e8d3ca1386065daed4809781`. Subject B was reviewed specifically as:

```text
c53d2ddd1c172fbbe0f363df127c1b29f9d25c0d
..
ffb638db0fa230663a9f41bf16b7ff743e8020f0
```

All 20 changed files under `src` and `tests` matched their `ffb638d` bytes. All 28 supplied package hashes matched initially and at completion. No file was written, created, renamed or deleted. No tests, mutants, models or database processes were run. The final message is the review record for the caller to save.

Below, `W/` means `workplans/active/`, `S/` means `src/upms/`, and `T/` means `tests/`.

### Supplied package

| File | SHA-256 | Check |
| --- | --- | --- |
| `AGENTS.md` | `db8ca5c167c97b8057356786127a194fa64c17938724a665221616100adf8b63` | Match |
| `W/UPMS_Owner_Ratification_D4_0_38_Evidence_1_40_2026-11-08.md` | `38bc907d8766239f0099b80c3c9fa7a778cb627b0e7a1c54ec7ebbfca7a05831` | Match |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` | Match |
| `W/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Match |
| `W/UPMS_Owner_Decisions_Retrieval_Design_2026-11-09.md` | `cc04af7605644fb84b2f22d231a2a05c9bf1880c249603e97341d9af72d2e49f` | Match |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` | Match |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Match |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Match |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` | Match |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Checking.md` | `e507f9bb72f018e48fe0582ac8a4b22d8a5b8175d787c57a268db2a1de127e51` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_44.md` | `02176730d6c5807efdfe9063eb7901895d6314b14613ae9ff78d760cb8abb5cb` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39.md` | `346b6f033b83753449e5eb8d9f849f348662d5fbf2eb6b8db04e0739e6db7dbb` | Match |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39_Change_History.md` | `4341db41d151dd192a71139bdb5a3a90b74ce4389d9df87cec7ce716586c464f` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41.md` | `0ff28a3629314981820fb417267640ebecefe48694fc8fcbb2ca49f97100ba70` | Match |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41_Change_History.md` | `022930adc46fa15e8dea346425b96a7c1b80ee42b2b17a5f17f5aaaab708a88d` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_45.md` | `6e5b7f4561b5045642c7cab65b27031f2a9308f8a2ef0c9abbdc643fd7b64c94` | Match |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_45_Change_History.md` | `24e12a18a97707a1c70ccc31c154384c7dae36d0f031544643057a2fd7e9772d` | Match |
| `W/UPMS_Retrieval_Bench_Plan_Candidate_1_0.md` | `4b3ba3e8576e9874e3f6200aaffc0a598a5c816ad1807536b85efaf4f2d3ffad` | Match |
| `probes/gate0/results/p7_threads8.json` | `76bf0b240d5ac92833dffbb5d9424046a7054e1f9b0cfd099706a98d366963ca` | Match |
| `W/UPMS_Slice_1a_Core_Ninth_Review_Repairs_Astra_Review.md` | `02368f6d0eaf57ca6e6012d5e3151564f4c05cc0a10f86b29dc0f53479ffee2e` | Match |
| `S/README.md` | `040c89f8ea0bc5684cc5000aac11590c4a584a64fffe446b1b8330b83f7baaf1` | Match |
| `S/logged.py` | `09d1ed914f7b85a87997c6aa9dc4b2d934ed4b5e65ca4bc61049db1171bf2188` | Match |
| `T/README.md` | `cdf1ba1eb2c62a94dccda01ef2093beefc2952df2e82c3c2fc041be57edf498e` | Match |
| `T/test_logged.py` | `4c1577ef6a6ee365ad3cc7416e4a12d6a5a81c9fad9406a4c7f7ebe4514e4e15` | Match |
| `T/review_mutants.py` | `b5b543a9d28f785a58865b9b4ac922c0afc1492efcab0b87ba281edbb3ad9c15` | Match |
| `T/review_mutants_result.md` | `ab112ed6b7d2d2b5da377ffd8b99709996e8992069a71e8aa1da7705c4328b6d` | Match |

### Additional sources

These hashes were calculated here. Historical review hashes agree with the governing records where those records bind them; no supplied expected hash existed for the request or semantic-history file.

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Review_Request_D4_0_39_Retrieval_Design.md` | `69057b5c14b44ef3fb230a0ef4c51c9f95879941d0f308aaac73477e67e22d90` |
| `W/UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `W/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `W/UPMS_Candidate_6_21_Independent_Review.md` | `8f2b567b177e38da3938ac95d6dc443293d606de60012616b595b63d7f888c23` |
| `W/UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| `history/SEMANTIC_EVOLUTION.md` | `5a1cf5a46aee6068b2d5ebcb51e43201057ce8794839735c353765d88bd78109` |

The other changed source modules were inspected through their complete diffs. Their working-tree bytes matched `ffb638d`:

| File | SHA-256 |
| --- | --- |
| `S/__init__.py` | `82beda7dd0c9a08eff5adf8635bf8f3d65432e72668c9c5e6a4d62ac36c48a7f` |
| `S/authz.py` | `8ef00e0327120d699789dde5f047055145d76dde81fdd51f1d9ae45998698302` |
| `S/canonical.py` | `c5324b29d2479acf384538fd295133217172b49a89641aef6ae26320296f0a0a` |
| `S/capture.py` | `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598` |
| `S/committer.py` | `260d353be6e81bdb30ba1760bfa19b9e67925e014b78f7e1b0405ba2af08cfd6` |
| `S/crypto.py` | `207c3c19fede2b61dde2fd566bcee5ceaedcb87706eca7a3017f626f562224d4` |
| `S/errors.py` | `2f9b51757a8aa622e1f89f6c55b0102032d8a719de2ccd387d05ec5b6e1b8d29` |
| `S/ids.py` | `8a33a3228898177e2d9aa98b526bdf2eb368f1e507a24457a937b6f3959c82fe` |
| `S/lang.py` | `ba9ba4b8e905ae61b9b4b3238e0338ad0fe216cb38a48630578b790319d4a810` |
| `S/objectstore.py` | `74d2c96ba4923ef13c035b3f56534a009d9c841439b09195741433d0e8c5b7dd` |
| `S/outbox.py` | `a60cd08c25075b6f17e486e37c1225c2fdd0af5730f2169ec6febb7e2ef519ea` |
| `S/recovery_log.py` | `3c671a83182e6ba4b48a426699baef864b06c49094db6214fc56aa47f87d6339` |
| `S/release.py` | `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b` |
| `S/sessions.py` | `e1045834a2ba3a587565668fb1d90e47849bf5db24c052b2e3f3885ba2592132` |

**Reading coverage.** I inspected the substantive successor changes, all nine new evidence cases, revised T165 and X27, the affected inventory rows, the bench plan, profile changes, and their predecessor passages. Parent reading concentrated on D1 §7.2 and §16; D2 §§4–10 and relevant resource constraints; core §§8.4, 9.13, 10.1–10.4 and 14.2; retrieval-annex contracts; and checking-annex §9.8. I traced the changed recovery paths through `logged.py`, the relevant committer implementation and `test_logged.py`.

**Not read exhaustively:** unchanged specification chronology and unrelated clauses, the remainder of D1, later-slice architecture and anonymous-review machinery, unchanged implementation/test bodies, dependency internals, model/tokenizer files, historical execution tracebacks and server logs. Historical ledgers were searched selectively, not re-reviewed in full. Hashing an entire file does not imply exhaustive semantic review.

## 2. SERIOUS CHALLENGES

### SC-A39-01 — Blocking: the chunker’s indivisibility rule conflicts with its hard boundaries

**Owner:** proposed D4 §9.7, not an accepted-parent defect.

**Locations:** D4 0.39 §9.7 item 1, lines 313–317; evidence 1.41 CH-1, line 346; inventory C-9.7-1 and C-9.7-2.

**Counterexample:**

```markdown
# A
Introduction.

## B
Detail.
```

This short text is a section under the definition “up to the next heading of the same or a higher level.” The section headed `A` includes subsection `B` and fits comfortably below 256 tokens.

The contract simultaneously requires:

1. treating sections as the largest units;
2. never splitting a unit that fits the maximum; and
3. never crossing a Markdown heading line.

Keeping the section intact crosses `## B`; splitting there violates the unconditional fitting-unit rule. A short section containing a fenced code block produces the same conflict. CH-1 repeats both requirements, so an independent reference implementation cannot resolve this by choosing whichever rule its author prefers.

**Bounded repair:** define hard-boundary partitioning before packing, and restrict “never split” to units wholly inside one such partition. Specify how hierarchical sections relate to these nonoverlapping packing regions. Update fixed expected chunks and CH-1 accordingly.

Also bind every chunk-affecting tokenizer/configuration choice into the chunker identity, or state determinism over those inputs: “same text and chunker version” alone does not fix token-based boundaries when the embedding tokenizer changes.

**Disposition:** open.

### SC-A39-02 — Blocking: CH-2 rejects legitimate indexing of original heading text

**Owner:** proposed evidence specification.

**Locations:** evidence 1.41 CH-2, line 347; C-9.7-6. Compare D4 §9.1, §9.2 and §9.7 item 2.

**Counterexample:** an original document contains `# Recovery`. Its chunk header includes the heading path `Recovery`. E1 must index the original heading under the ordinary analyzer, while CH-2 requires that “no header token is in E1.”

The correct original-text posting therefore fails the stated oracle. Conversely, interpreting this as merely searching index files for raw plaintext would not discriminate header indexing because E1 uses keyed terms.

**Bounded repair:** assert that adding the header contributes **no additional postings or positions** beyond independently analyzed original/rendered text. Include a marker occurring only in a permitted header field and a heading term also occurring in the original; require absence of the former’s extra posting and preservation of the latter’s legitimate posting.

**Disposition:** open.

These are candidate-local challenges. I found no reason here to invalidate accepted D1 1.20, D2 1.11 or core 6.26.

## 3. Other findings

### F-A39-01 — Blocking: speaker identity becomes a retrieval-ranking input

**Locations:** D4 §9.7 item 2, line 319; §10.3 steps 4 and 6; reading R-18. Governing parents: D1 §7.2 F-39, core §9.13 and §10.2, D2 §6 item 2.

D1 F-39 prohibits authorship as an input to retrieval ranking. Core §9.13 explicitly requires ranking inputs to exclude author identity, from the first slice.

**Counterexample:** two otherwise identical eligible chunks have different human speaker labels. D4 requires embedding those labels with the chunks, then uses those embeddings for similarity selection and ordering. Author identity has entered the ranking computation. No measured change in a particular model’s scores is needed to establish the forbidden input.

Recording the input in a manifest, protecting it at rest and withholding the header from rendered memory do not satisfy the person guard.

**Bounded repair:** remove speaker identity from ranking embeddings while retaining attribution in protected provenance and authorized display. If speaker-conditioned ranking is intended, first seek a D1 decision and reconcile D2/D3; D-154’s request to draft a context header does not silently amend F-39.

### F-A39-02 — Blocking: the ten-proposal fallback exceeds D-154

**Locations:** D4 §10.3 step 8, line 355; evidence PG-1, line 351; C-10.3-11; owner decision D-154.

**Counterexample:** with three exact items and at least ten nonoverlapping similarity hits, D4 returns three exact items and ten proposals. PG-1 explicitly requires that result. D-154 says a page carries “at most five similarity proposals.”

This is not a violation of the separate 30-item ceiling; it is a change to the owner’s proposal ceiling.

**Bounded repair:** enforce five proposals per page and continue the remainder, or obtain an explicit successor decision authorizing the ten-proposal fallback. Reconcile the D4 introduction, operative rule, evidence and bench factors together.

### F-A39-03 — Blocking: the bench exempts the proposed default from D-155

**Locations:** bench §§1–2 and §5 item 3, especially lines 26–32 and 67; evidence §6.10; D-155.

**Counterexample:** suppose D4 0.38 achieves 70% first-page recall, D4 0.39’s default achieves 60%, and no candidate demonstrates the required improvement over the latter. The decision rule retains D4 0.39’s default. Its comparison against D4 0.38 is reported but has no adoption condition.

If the selected configuration is the default itself, its paired difference against that default is identically zero and cannot exceed a positive margin. Again the default stays.

Consequently, structure-aware chunking, headers, rendering vectors and the other new defaults can enter the proposed product configuration without demonstrating the improvement D-155 requires. Calling them initial defaults does not supply that missing decision.

**Bounded repair:** make the accepted predecessor configuration the incumbent for adoption. Treat every new component/configuration, including the proposed default, as a challenger requiring development selection and fresh held-out confirmation. Failure or inconclusiveness retains the accepted incumbent. Freeze the complete comparator configurations, not only selected factor labels.

### F-A39-04 — Blocking: held-out ablations select an unconfirmed final configuration

**Locations:** bench §5 item 3, line 67; evidence §6.10. Governing parents: D2 §5 item 3, §9.1 and §10.6.

The bench first confirms one frozen configuration, then drops components according to their effects on the same held-out queries.

**Counterexample:** with a two-point margin, a configuration containing components A and B achieves 64% recall against a 60% default and passes confirmation. A alone and B alone each achieve 64%. Each leave-one-out ablation loses zero, so both components can be dropped as unproven, returning to 60%.

If removal is sequential instead, the surviving configuration is still selected using held-out outcomes and is not the frozen configuration whose interval passed. Disclosing reuse does not make that selection independent.

**Bounded repair:** perform component selection and ablation-based removal on development data. Freeze the resulting whole configuration before confirmation. Held-out ablations may be descriptive; any configuration change prompted by them requires a new freeze and fresh held-out episodes. Keep subsequent rate qualification under its separate, existing D2 lineage.

### F-A39-05 — Blocking: the bench’s primary analysis is undefined for admitted queries and ignores episode dependence

**Locations:** bench §3, lines 44–48; §4 `R1`, line 54; §5 item 3, line 67; incorporated evidence §6.6.

**Counterexamples:**

- The incorporated question generator includes absence/abstention questions. For a query with no relevant span, `R1` is a share with denominator zero. The plan gives no convention or prespecified exclusion, yet requires means and a bootstrap comparison.
- Several questions can come from one episode. An episode’s missing planted fact can cause several perfectly correlated query failures. Resampling those queries as independent observations gives the shared episode failure more apparent independent support than it has.

**Bounded repair:** define the primary metric’s population and zero-relevance behavior before results. Preserve absence cases under an explicit reported measure rather than silently discarding them. Resample independent episodes/source sessions, retaining their paired queries together, or prespecify one counted query per independent unit. State handling of degenerate intervals and insufficient samples.

This is a defect in the proposed bench analysis, not evidence that D2’s existing qualification method is wrong.

### F-A39-06 — Blocking: several new “covered” obligations lack discriminating stimuli

**Locations:** evidence §4.12 and Appendix B.

| Obligation | Concrete surviving wrong implementation | Bounded repair |
| --- | --- | --- |
| C-9.7-7, mapped to CH-1 | Embedding identity includes the chunker but omits the header rule. The prescribed chunker-version change rebuilds correctly; changing only the header later reuses incompatible vectors. CH-1 does not stimulate that change. | Change each governed embedding-version constituent independently; assert incompatible vectors cannot serve the changed plan. |
| D4 §10.1 alternative length; C-10.1-9 and Q2-2 | Accept a single 257-reference-token alternative. Q2-2 exercises nine alternatives and formula coexistence, but not the individual length limit; the inventory row omits that limit. | Add boundary-length inputs, a defined refusal and a length-check deletion mutant; restore the obligation to the inventory. |
| C-9.4-4 and CH-3 | Correct handling of rendering correction/deletion, but failure to invalidate its vector when the source is redacted or deleted. CH-3 only changes the rendering. | Exercise source and rendering lifecycle changes separately, or explicitly bind an inherited case that actually includes rendering-derived vectors. Check barrier rejection and physical purge independently. |

The general clause-deletion requirement cannot replace a missing stimulus: deleting enforcement has no observable effect when the case never exercises it.

### F-A39-07 — Blocking: top-`k` evidence has not been reconciled from vectors to chunks

**Locations:** D4 §10.3 step 4, line 351; evidence PG-1, line 351; X27; V-30, line 251; C-10.3-6.

D4 now takes the better vector per chunk **before** returning the top 50 chunks. PG-1 exercises only 20 similarity hits, while inherited V-30 still compares the production top 50 with brute-force cosine over stored embeddings.

**Counterexample:** 25 chunks each have two high-scoring vectors. Another 25 chunks each have a lower-scoring vector. Selecting 50 vectors first, then deduplicating, returns only 25 chunks; selecting the best score per chunk first returns 50.

The below-cutoff PG-1 fixture cannot distinguish these algorithms. The inherited reference wording also permits retaining the obsolete vector-level oracle.

**Bounded repair:** define the reference result as eligible vectors → maximum per chunk → deterministic top-50 chunks. Add more than 50 chunks and duplicate high-ranking vectors, asserting both membership and count. Reconcile V-30 and X27 with that unit.

### F-B39-01 — Nonblocking: the D-150 mutant changes more than the intended startup rule

**Location:** `tests/review_mutants.py`, `d150_startup_contains`, lines 233–240.

The mutant inserts its precondition check at the beginning of `_resolve`, before the canonical-row branch.

**Counterexample:** an operation already committed a permission revision but crashed before its decision. Its old precondition no longer holds. The mutant contains it despite its existing committed row; the intended D-150 mutation concerns an entry **without** a row.

This explains why the retained run lists numerous failures beyond `StartupVoid`. It does not negate that `StartupVoid` discriminates the requested no-row trajectory.

**Bounded repair:** place the containment mutation only after the canonical-row branch, preserving recorded-outcome resolution. Retain the intended-test attribution and record the narrower mutant’s result when execution is next authorized.

## 4. Evidence and contract reconciliation

### New and revised cases

| Case | Review disposition |
| --- | --- |
| CH-1 | Useful coverage, repetition and version-change checks, but blocked by SC-A39-01 and incomplete version-component stimulation in F-A39-06. |
| CH-2 | Prefix, manifest and record-layout checks are useful; its E1 oracle is contradictory under SC-A39-02. It also encodes the forbidden speaker input of F-A39-01. |
| CH-3 | Exercises rendering-vector labeling and rendering correction/deletion. The broader lifecycle claim is not fully stimulated; F-A39-06. |
| Q2-1 | Discriminates semantic text entering exact routes, fallback embedding text and the stated length refusal. No additional blocking defect established in its described scope. |
| Q2-2 | Exercises cross-language alternatives, duplicate-item handling, best-member rank, count limit and formula refusal. Individual alternative length remains uncovered. |
| PG-1 | Exercises page allocation, overlap reduction, vector-score combination, excerpts, cuts and continuation. Its ten-proposal oracle conflicts with D-154; its fixture misses the top-`k` ordering defect. |
| EXP-1 | Exercises section-fit/fallback behavior, neighbors, full revision and unreadability for proposals. It does not independently establish the corresponding span-target branch; the inherited cases must remain applicable to that branch. |
| ORD-1 | Discriminates absent ordering-version records and serving another version. No further blocking defect established in the stated case. |
| SRCH-1 | Directly checks the requested tool guidance and definition-size limit. |
| T165 | Revised scenarios distinguish exact totals from returned page composition and exclude proposals from the exact total. The arithmetic is consistent with its fixtures. |
| X27 | Retains publication, delta, rebuild and temporary-purge checks; the long-sentence window case is appropriate. Its associated top-50 reference needs F-A39-07’s reconciliation. |

The nine cases do not collectively establish complete discrimination merely because their rows exist.

### Inventory and change histories

The inventory counts are correct:

| Status | Evidence 1.40 | Evidence 1.41 |
| --- | ---: | ---: |
| Covered | 596 | 611 |
| Later-slice | 2 | 3 |
| Not-testable | 22 | 22 |
| Owner-blocked | 3 | 3 |
| Structural | 30 | 30 |
| **Total** | **653** | **669** |

There are no duplicate clause identifiers. These are designed-coverage counts, not execution results; the findings above qualify the claimed coverage.

All three histories replayed in memory from the predecessor alone, with each replacement anchor occurring exactly once:

| Successor | Edits | Result |
| --- | ---: | --- |
| D4 0.39 | 29 | Byte-identical successor and matching SHA-256 |
| Evidence 1.41 | 36 | Byte-identical successor and matching SHA-256 |
| Profile 0.45 | 5 | Byte-identical successor and matching SHA-256 |

### Unchanged protections and economy

I found no new relaxation in the written encryption-at-rest, 60-second decrypted-copy lifetime, barrier, purge or final-release rules. Rendering vectors and header-derived vectors remain derived representations subject to their complete input ancestry. Chunk excerpts and enclosing-section expansion remain subject to current eligibility, content bounds and release accounting; “the section fits” cannot bypass those obligations.

Exact and similarity groups remain separate, exact totals remain independent of proposal counts, and similarity still cannot establish absence. The 30-item upper bound remains intact.

Deferring a vector database, approximate indexing, learned sparse retrieval, adapters and graph retrieval is consistent with measured-need constraints. No inspected parent requires introducing them now. Conversely, the new defaults cannot claim measurable benefit from P-7: that probe measured processors, not the proposed retrieval configuration. F-A39-03 and F-A39-04 prevent the bench from enforcing D-155 reliably.

Profile 0.45 makes no new processor binding. Its exclusion of bench-only candidate models from product processing is sound.

## 5. F-I10-01 disposition and Subject B

**F-I10-01: CLOSED for its bounded counterexample.**

At `src/upms/logged.py:234–247`, the canonical-row branch constructs the recorded result, appends a missing decision, and returns directly for internal resolution when `request_id is None`. It no longer reauthorizes execution of the completed operation.

Caller-facing replay remains authorized through `_stored` and `commit_bound`; the internal shortcut does not supply an unauthorized result to a caller.

The new test at `tests/test_logged.py:306–331` combines self-revocation with a crash before decision, requires one resolution pass to reach a later entry, and checks one decision for the first entry. Its intended mutant disables precisely the internal return and restores the reviewed interruption.

For D-150, `_resolve` now sends a no-row entry through the ordinary canonical authorization/application path. A terminal precondition failure produces a stored `void` result and a decision containing its reason class and receipt. `StartupVoid` checks the stale-revision outcome, retry result and absence of containment.

`ContainedScope` separately checks that recorded containment refuses log-first work, capture, new release holds and sending an already-committed release. It deliberately inserts containment directly. This is evidence about consuming containment, not evidence that restore correctly creates it; restore remains unimplemented.

The source changes outside `logged.py` are documentation strings or comments. I inspected their diffs and compared their parsed syntax after removing documentation strings: all 14 other changed source modules were otherwise identical.

The retained mutant report contains 47 definitions/results. Static checks found:

- every replacement anchor occurs exactly once in the current source;
- every recorded edit digest matches its definition;
- all 47 rows report kills;
- the production-source aggregate is exactly `432b82a7185028154a38abd3acbb82919888ce96b49d3600a7890f89acb57b15`, matching the report.

The report states a passing 161-test control on PostgreSQL 16.15. I did not reproduce it. The retained record lacks assertion tracebacks and does not cryptographically bind the historical test tree, so its execution claims remain author-reported with checked internal consistency.

## 6. Decisions

### Subject A

**NO-PASS for D4 0.39 with evidence 1.41, profile 0.45 and bench plan 1.0 as the proposed successors of D4 0.38 with evidence 1.40 and profile 0.44.**

The disposition rests on the concrete counterexamples in SC-A39-01, SC-A39-02 and F-A39-01 through F-A39-07. Successful replay and correct inventory arithmetic do not close them.

| Reading | Decision |
| --- | --- |
| **R-15** | **Admissible in principle.** Separate embedding chunks are compatible with D2 §4.2 when exact routes and citations retain spans. This does not validate the contradictory chunker definition. |
| **R-16** | **Admissible.** Asker-supplied query forms can be recorded inputs to a deterministic compiler. They must not become confirmed resolutions or alter mandatory filters implicitly. |
| **R-17** | **Admissible as same-item deduplication.** An exact item may carry a similarity route match without appearing again as a proposal. Chunk/span mapping must preserve the identity and cited ranges of the similarity hit; overlap is not authority to invent an exact match for other spans. |
| **R-18** | **Admissible only as a provenance statement; not admissible as authorization for the specified speaker-bearing header.** Core §8.4 requires complete manifests but does not override F-39. The concrete use remains blocked by F-A39-01. |

### Subject B

**PASS for the Slice 1a-core implementation, increments 1 to 4, as changed in `c53d2dd..ffb638d`, within their stated scope, with nonblocking F-B39-01.**

This PASS rests on static inspection of the complete requested diff; the canonical-row and no-row recovery paths; authorization-preserving caller replay; decision and receipt construction; the new tests and changed mutant mappings; documentation-only source changes; and the retained run’s identity and internal consistency.

No blocking counterexample survived in that changed implementation scope. This is not a fresh qualification of all unchanged implementation, a restore PASS, Gate 0, Gate 1a-core, deployment approval or product-owner acceptance.

## 7. Review disclosures

**Material findings:** the two candidate-local Serious Challenges and seven blocking Subject A findings above, plus nonblocking F-B39-01. F-I10-01 is closed. The counterexample outcomes are deductions from the texts and code, not observed runtime results.

**Realized results examined:** P-7’s retained JSON and the 161-test/47-mutant report. P-7 reports processor timings, throughput and within-process determinism; it does not establish retrieval quality, corpus-scale search latency, header benefit or rendering-vector benefit. I did not inspect its model files or reproduce its measurements. I produced only read-only identity, replay, inventory, syntax and report-consistency checks.

**Variants:** I compared predecessor/successor designs and the two implementation endpoints, and statically inspected 47 recorded mutant definitions. I ran zero product variants and selected no empirical survivor. The bench plans twenty variant evaluations but reports none run. Historical development/rerun counts beyond the supplied records are unknown; this review does not turn the 47 recorded mutants into a complete search history.

**Recorded tensions searched:** the supplied ratifications, relevant portions of the tenth review, the core 6.25 findings ledger, the R19/R20 closure record, 6.21/6.25 reviews, retrieval decisions and semantic history. The ledger records historical R-17 as closed under F-39; that disposition does not authorize the new speaker-ranking input. F625-01 remains owner-decided editorial debt under D-135. F621-01’s historical open entry is followed by the 6.26 ratification’s recorded repair. Deferred theory/SSDS obligations remain governed by D-148/D-149 and were not reopened here.

No external issue tracker or exhaustive historical evidence archive was consulted. Historical memory was used for review-binding discipline only; current authority and input identities were verified from repository files. All findings in this record are asserted by this OpenAI AI reviewer and remain open unless explicitly closed above. Repairs require new frozen successors and review; none was made here.

