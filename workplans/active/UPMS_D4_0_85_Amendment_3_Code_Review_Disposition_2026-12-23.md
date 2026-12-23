# D4 0.85 · Amendment 3 · answer to the Claude review of the code

23 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6), integrator · Answers `UPMS_D4_0_85_Amendment_3_Code_Claude_Review_2026-12-23.md` (SHA-256 begins `ffaa90e0`): **NO-PASS** for commit `27d3f4f`, for F-A3C-01.

The review is an outside review of the code, which Codex wrote. It found no way to discard a sound part, apart from the dependent A parts that the amendment names, and nothing of a deleted note left behind.

| Finding | Answer |
| --- | --- |
| F-A3C-01, one stuck correction holds all later ones | **Taken; it blocks.** A failed item must not keep later ones waiting. The worker moves on past a failed correction, and it does corrections also while the only pending deletions have failed. The same rule goes to failed deletions, so that one of them does not hold the next, if this stays small. The amendment gets a sentence for it. |
| F-A3C-02, a rebuild can publish a part that was staged before a correction | Taken. The new permission made this possible. Building parts that wait for a correction's rewrite are left out, with their dependents. |
| F-A3C-03, failures logged too often or not at all | Taken. The lines go through the daemon's log. A repeated failure is written only when it changes. A database error in a deletion is logged with its class. |
| F-A3C-04, mistakes that X32 does not catch | Taken for three: a lease that ends during the read, a live segment key without a segment, and a survivor before the target in E1 and E2. The late retirement of the tail's key, and the cached key, make no difference in the end state and stay without a test. |
| Observation: a long rebuild can keep the cleanup of a correction waiting | Recorded as a limit. The rebuild replaces the old parts at its end. |
| Three remarks on the amendment's text | Taken in draft 3: corrections named in point 1 and in the queue rule; the discarded sound dependent parts named under Safety. |

Codex makes the repairs after its second review of the amendment. A narrow recheck follows.

**Null envelope.** I read the review and the whole change. On the merged code I ran `test_index_rebuild_db` (61), `test_increment16c_db` (24, one skip), `test_deletion` (38), the class `ContextShares` (7) and `test_increment16c8a_db` (32, four skips): all passed but one, which needs a Unix socket that my sandbox does not allow. I did not repeat the reviewer's trials. **Variants:** none.
