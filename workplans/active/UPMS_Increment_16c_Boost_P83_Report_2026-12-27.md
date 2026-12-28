# UPMS Increment 16c · P83 conformity repairs

27 December 2026 · SSDP 7.2.1 · D4 implementation for Claude review. D4 0.86 and evidence 1.90 are bound by D-242 at `ff42279`, with core 6.34 as amended. Round 1 source delta **+175/−119**. Round 2 **+22/−6** over that candidate. Current source SHA-256 `9e980d12333563a65e25d20f32ecd948f8c4e1f033db5bc125ae7abf26ad3a43`.

Round 1 centralized declaration validation across captures and coordination, typed wire refusals, and added targeted `min_position` with `reached`. Legacy malformed declarations replayed, indexed and restored. The audit covers authored capture and frame text, checkpoint objective, work, questions, blockers, steps and artifact strings, coordination labels, purposes, languages and tags, correction tags and session integration metadata. Reauthentication reasons are transient, stored control reasons are codes, and search-plan text and backup locators are outside capture screening.

## After the review

- **F-RP83-01.** Screen each inserted text and basis before assembly for renderings and corrections. D4 §8.2 and core §9.2 require screening the assembled payload too. Both paths already refuse a match formed only at a join. D4 §12.5 requires redaction to commit exact retained bytes with the deletion barrier, including when a match forms only after removal.
- **F-RP83-02.** Unexpected faults log `internal_error`. Indexer traffic and `begin_send`/`end_send` lose the connection, allowing callers to treat the outcome as unknown. Other admitted operations may answer `release_unavailable`. A real post-publication fault preserved the index body. Send faults left a begun right uncertain and an ended right sent.
- **F-RP83-03.** Core §8.6 calls for a nesting bound. One wire check bounds admitted arguments at 64 nested containers. The 128-level lifecycle probes received `plan_invalid` and the following ping answered. A blanket NUL check would reject valid inline text. NULs in search language/channel filters remain a limit.
- **F-RP83-04.** A real restriction committed after staging denied the referent before the capture commit. The commit refused without writing a declaration. Preflight still prevents staging when the denial is already known.
- **F-RP83-05/06.** An old malformed turn can be refused under a new request ID. An MCP input line over 8 MiB can produce two parse errors.
- **F-RP83-07.** Restored “Save a note.” Both MCP configurations fit the pinned 2,000-token cap.
- **Scope and cleanup.** D4 §6.4 says “Targeted reads (`expand`, `get_history`) read canonical state at the latest commit position.” §11.3 owns the hub projection. Overview and context still refuse `min_position`. Kept the declaration type branch for fractional-field refusals, the referent preflight above, and the overview guard to avoid minting unused tokens.

**Realized evidence.** 245 passed in round 2. This includes 27 in `test_p83`, 119 across `test_capture`, `test_daemon` and `test_session_capture`, and 99 across `test_skeleton`, `test_lifecycle` and `test_index_e2`. [P83](../../scratch/logs/p83_r2_p83.txt) · [Capture](../../scratch/logs/p83_r2_capture.txt) · [Rendering and controls](../../scratch/logs/p83_r2_rendering.txt)

**Null envelope and variants.** Harmless edits saved. Exact redaction succeeded. A shallow valid call and a reachable position served normally. One round-2 implementation descends from P83. All 11 new single-fault variants were killed at their intended assertions. All 4,532 catalogue anchors resolve. [Faults](../../scratch/logs/p83_r2_mutants.txt) · [Anchors](../../scratch/logs/p83_r2_anchors.txt)

**Open and limits.** F-CA-05/06 on deferred-language wording and pattern configuration, plus the earlier POS-1 delta concern, stay open. Searched D1 1.22, D2 1.18 and applicable owner records. Found declaration reliability, F-46.3 and D-242 C1–C3. Full upstream histories, process-exit settlement, production qualification and the excluded reference-chunker module were outside this run. No socket tests were blocked. The 990-level case was beyond the fixture’s recursive log tap, so the wire regression uses 128 levels.
