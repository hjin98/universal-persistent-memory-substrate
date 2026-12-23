# Review of D4 0.85 Amendment 2

23 December 2026 · SSDP 7.2.1 · Codex, GPT-6.2 Sol. Claude authored the proposal. D-209 and D-210 govern the accepted text. **NO-PASS for Amendment 2.**

## 1. Text

- **F-A2-01 · SERIOUS CHALLENGE to D4.** The amendment settles F-CTF-03 when the checkpoint exceeds its quarter but fits on page one. At either layer, it takes priority over retrieval and stays whole. Its unconditional first-page promise fails when the checkpoint and required page fields exceed the effective bound, even with no hits. A small `max_content` can cause this at `index` too. Explicitly apply §10.10 recovery, including an allowed smaller projection, a larger bound within class limits, escalation or `page_over_limits` as applicable. Say what counts as a whole projection when checkpoint text is unavailable. CM-6 supplies the forms at `index` and `excerpt` and the `full` fallback. §11.1 governs which checkpoints belong in the ordinary hub. The explicitly requested task's checkpoint is the continuation item under §12.2.
- **F-A2-02 · SERIOUS CHALLENGE to D4.** The exception belongs to page one. Later pages should resume both positions and use their own effective bounds and ordinary split. If the checkpoint changes size or identity, a continuation must reproduce its eligible projection or follow §10.9 and restart. A change in allowance or `max_content` alone changes what fits, with §10.10 recovery if a pending row cannot fit. A restart can repeat earlier rows under §10.10. Qualify X21’s “each once” to one successful walk over a stable projection.
- **F-A2-03 · SERIOUS CHALLENGE to D4.** §10.8 names the response bound, and the product quarters the room after fixed fields. The F-CTF-03 checkpoint cost 308 tokens, above a quarter of 902 row tokens and below a quarter of the 1,400-token bound. State which is intended. Define “no hit left” across retrieval windows, and name the smallest permitted hit form at each layer so CM-6 can check it. With no hits left the hub can reuse the room. A hit that cannot shrink enough stays pending. If it is first and cannot coexist with the checkpoint, the checkpoint gets a solo page when it fits. If the hit cannot fit on a later otherwise empty page, §10.10 recovery applies.

I would keep checkpoint-first for task resumption. Place the whole eligible checkpoint once if it fits. Quarter the room after fixed page fields. If the checkpoint exceeds that share, let other hub lines borrow only after all evaluated hits in the current window have been placed. Carry any later windows forward, since they may contain no hits. Apply the ordinary split on later pages and cite §§10.9–10.10 for recovery. Core 6.34's split is for assembled mode. Tool-mediated mode and R-9 leave this ordering to D4, subject to response and task bounds.

## 2. Product comparison

**F-A2-04 · `overview.py` differs from the unconditional promises.** `pack` quarters the residual row room after estimating fixed content and finally measures the serialized page. It keeps the first checkpoint whole *as projected*, can use an `index` hit as the minimum on an `excerpt` page, and tries a solo checkpoint before `NothingFits`. `Projection.checkpoints` can emit a payload-unavailable line or mark an excerpt omitted at its character or source-dependency ceiling. The `index` headings are in JSON, while the text rendering names the checkpoint without listing its headings. Hub reuse checks `hit_end >= len(hits)` for the current window even when `next_cursor` signals more windows. A changed projected hub fingerprint can refuse continuation with `position_unsatisfied`. These are inspection findings. The fixed case confirms the shared behavior in a stable window. Product code and the amendment were untouched.

## 3. Fixed X21 case

Added `test_X21_oversized_checkpoint_first_and_whole` to `tests/test_increment16c8c_db.py`. One checkpoint, one hub line and two hits have fixed identities. The normal packer and pinned tokenizer run at `index` and `excerpt` with bounds of 463 and 530. The case checks that the checkpoint exceeds even a quarter of the full bound, is whole in its layer and precedes retrieval, and that pages one and two each carry the expected hit. The second page carries the deferred hub line, with no repeats or third page. The test uses the emitted continuation positions through a deterministic stand-in for the opaque token. This isolates packing from record IDs, search ranking and token length variation.

**F-A2-05 · Existing X21 bound.** With the row-room reading, `min(75% of row room, row room minus checkpoint)` is the right allowance for the busy case. It allows the two hits in F-CTF-03 when the checkpoint leaves 594 tokens. The largest shown hit is only a proxy for the next minimum hit, and the page estimate can differ from the final size. The hub assertion also allows extra lines when it estimates another hit will not fit, which is too weak for the amended oversized case while hits wait. The fixed case checks that priority directly. The general test was left in place.

| Final control log | Run | Pass | Fail | Skip |
| --- | ---: | ---: | ---: | ---: |
| `a2-fixed-control.txt` | 1 | 1 | 0 | 0 |
| `a2-test_increment16c8c_db.txt` | 23 | 23 | 0 | 0 |
| `a2-test_increment16c8c.txt` | 5 | 5 | 0 | 0 |
| `a2-test_index_e2.txt` | 23 | 23 | 0 | 0 |

Each registry edit ran the same fixed test on a separate source copy. The unedited fixed control passed both layers. Each edit ran one test, failed its intended assertion at both layers, and had zero skips or setup errors.

| Registry entry and log stem | Observed assertion failure |
| --- | --- |
| `a2_checkpoint_omitted` | The first page carried the change instead of the checkpoint. |
| `a2_checkpoint_cut` | The last heading or last step was missing. |
| `a2_checkpoint_after_hits` | The rendering put the checkpoint after retrieval. |
| `a2_hub_reuses_while_hits_wait` | The change appeared alongside the oversized checkpoint. |

The four logs have the `.txt` suffix. `a2-anchors.txt` binds the edited copies. `a2-all-anchors.txt` reports 2,075 entries and zero bad anchors. Neither changed test file is pinned by the owner tool. No pin needed rebinding.

**Material findings and null envelope.** F-A2-01 through F-A2-05 and the recorded control and mutant outcomes are the material findings from inspection and tools. I launched no agents. This produced realized results and review evidence on synthetic PostgreSQL 16 fixtures and the packer. The fixed case covers two pages of one stable window. Recovery and projection changes were inspected in code. Actual token issuance, retrieval tier behavior, checkpoint writes and eligibility changes were outside the fixed case. Live custody, capacity and the merged full suite were outside this review. The E2 module reported a connection-cleanup warning and passed. Final runs used Unix sockets via a short alias to workspace scratch, niceness 19 and at most three concurrent test runners.

**Variants and lineage.** One amendment was reviewed. Two fixture versions ran against the supplied product. The first reached both layer checks but fell short of the literal quarter precondition. A size probe tried nine bounds at each layer with that fixture. I shortened the deterministic continuation stand-in and set fixed bounds so one hit fits, a second waits, and the checkpoint exceeds both readings of the quarter. Four separate product mutations descend from the supplied product and use the final fixture. Two earlier launcher attempts ran zero tests because of socket path length. The short path solved that setup issue.

## SHA-256

| Reviewed file | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_2_2026-12-23.md` | `f43a4a9a83fc3779fbf1f56822ee80b0009ab4d235965f2c23775e2e60dcfd60` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_D4_0_85_Amendment_1_2026-12-23.md` | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md` | `b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_1_2026-12-23.md` | `d4012fcb6326865d977d5441e66cb9e78e08919312210f8c2b9f7c338f8411da` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Slice_1a_Core_Test_Clean_Up_Report_2026-12-23.md` | `18234333adece6209e5c46f73f40897c37ccfa1e7f1a5dd9fa3cc9ce50ed78b9` |
| `src/upms/overview.py` | `b1c1e33d40722f85dda5d3429d5c52d59f782c9533d8fc57157ceabd13463374` |

| Changed file | Old SHA-256 | New SHA-256 |
| --- | --- | --- |
| `tests/test_increment16c8c_db.py` | `eb302766ed6f61eaa4f1aa8e980dc23301fdfb782d24b070222f983d3acedb9e` | `3436fdddeb1232092348a87af823fa0f03caf112c578319066a5b0b25efa79ad` |
| `tests/review_mutants.py` | `779dd33449403851ecba69c1459f69d2938e394438ee4d158baae500edf62cf6` | `bf57507671204b394d0f6f73dee09a4d86809174e41afdeee34d7d90fa0147e9` |
| This report | New file | See `a2-hashes.txt` |
