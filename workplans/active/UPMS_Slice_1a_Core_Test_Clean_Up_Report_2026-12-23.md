# UPMS Slice 1a-core test clean-up F2

23 December 2026 · SSDP 7.2.1 · Codex (review requested as GPT-6.2 Sol). D-209 binds D4 0.85 and evidence 1.89. D-210 binds Amendment 1. The review covers Claude’s supplied changes `faf359f` and `e57700dd` and the local test evidence. The owner retains acceptance.

## Review of Claude's fixes

**F-CTF-03 · SERIOUS CHALLENGE to D4. Fix 2 is NO-PASS.** D4 §10.8 assigns 25% to hub and checkpoint, 75% to retrieval, and allows reuse of unused room. Evidence 1.89 X21 and C-10.8-1 test that split. Section 10.8 requires a continuation for omitted content. Section 11.1 requires checkpoint projection. The priority of an oversized checkpoint is unclear when both shares have work. At a 1,400-token excerpt bound, the fixture had 902 row tokens. Three hits cost 650, within retrieval’s nominal 676. The first checkpoint used 308, leaving 594, so only two hits totaling 433 served. The old assertion would reject that page and the revised one accepts it. Doubling the hub quota still failed X21 at both layers. The owner needs to resolve the allocation before treating the revised test as contract evidence. See `ctf2-share-boundary.txt` and `ctf2-share.txt`.

**F-CTF-01 · PASS for fix 1.** The old T04 wait exited while the restored purge was still `serving_blocked`. That run happened to pass. Once it moves to `purging`, index builds refuse with `purge_priority`. The revised bounded wait covers the scheduler's four unfinished states and follows §12.7 priority. The fixed test passed. Omitting redaction replacements from exact-tier rebuild selection failed its retained-span assertion. See `ctf1-control.txt`, `ctf1-old-wait.txt`, and `ctf1-omit-rebuild-input.txt`.

**F-CTF-02 · PASS for CM-6 in fix 2.** The expiry branch packs its partial hub page at `index`. Freezing the scan clock isolates the §10.8 layer checks from §11.3's scan timeout. The fixed test passed. Forcing successful context and overview reads to `index` failed six layer assertions. See `ctf2-control.txt` and `ctf2-layer.txt`.

## Clean-up

- **F-CHF1-02.** Two PostgreSQL tests cover a skipped rendering staged with an empty A catalog and a skipped span present only in a published earlier identity of the same version number (D4 §§9.3 and 10.5). They use separate fixtures because cases in a class share data. Both controls passed. Removing the catalog guard raised `IndexError`, and checking only the version number changed the waiting count from 1 to 0. See `fchf1-catalog.txt`, `fchf1-identity.txt` and their named control logs.
- **F-CHF1-01.** In the forced-length fixture, search reported 1, status 3, and discover 3 with status `exact`, after build, merge and rebuild. I-193 and I-211 record that a skip can make either count too high and cannot make it too low. Version 2 cuts bodies and rendering windows at 256 tokens, caps its header at 48, and adds the short prefix and two special tokens. The resulting roughly 310 positions are below 512. The count must change before a larger-limit version serves. See `fchf1-summaries.txt` and `passage-limits.txt`.
- **F-CHF1-03 and stale entries.** The stated 38 invalid anchors covered 36 entries. The command-line entry point was above 274 definitions, including 16 more invalid anchors. It now runs after registration. Eight entries were retired and 44 were re-anchored. The command reports 2,071 definitions and zero invalid anchors. `anchors-before.txt`, `anchors-import-before.txt`, `anchors-after.txt` and `mutant-outcomes.txt` record the preflight and each named test with its control. The old warm-key edit covered two paths that now live in separate files. The re-anchored edit checks data-key eviction. `c16c7_skip_scope_key_barrier` and `c16c7_skip_segment_key_barrier` check derived-key eviction.

| Retired entry | Where its rule is checked now |
| --- | --- |
| `c7_cache_expired_hidden` | Product cache inspection was removed. The cache lifetime invariant is checked by `test_an_expired_cached_copy_is_listed_until_removed` using the test-build snapshot. |
| `c10a_e2_via_enum_extended` | D4 §10.5 superseded the interim `original` value. `c16cm2_w6_e2_via_original` covers declaration and referent provenance, and the named T142 test checks `tag`. |
| `c12_checkpoint_unobserved_A` | `c16cm2_w6_checkpoint_unobserved_A` |
| `c11a_r3_eligibility_unbounded` | `c16cm2_w6_eligibility_unbounded` |
| `c11a_r16_reached_before_read` | `c16cm2_w6_reached_before_read` |
| `c11e_position_uses_commit_head` | `c16cm2_w6_position_uses_commit_head` |
| `c16c_r2_auth_per_span` | `c16cm2_w6_auth_per_span` |
| `c16c8b_r2_x27_incomplete_rebuild_swap` | `c16c_r1_partial_swap`, with both original named tests now registered. |

## Runs, findings and limits

Python 3.12.16, PostgreSQL 16.15, pinned local tokenizers and E5. Unix sockets worked via short fixture paths. Tests ran at niceness 19 with at most five test runners at once.

| Final module log | Run | Passed | Failed | Skipped |
| --- | ---: | ---: | ---: | ---: |
| `test_increment10b_db-final.txt` | 53 | 53 | 0 | 0 |
| `test_increment11a_db-final.txt` | 90 | 90 | 0 | 0 |
| `test_increment11e_repair3_db-final.txt` | 4 | 4 | 0 | 0 |
| `test_increment16c6c_db-final.txt` | 83 | 83 | 0 | 0 |
| `test_index_e2-final.txt` | 23 | 23 | 0 | 0 |

All 253 module tests passed. The E2 run emitted an open-connection cleanup warning already seen in the earlier control.

All 44 re-anchored stale entries and eight covering entries failed at least one named test. The campaign ran 56 tests on edited copies and 48 distinct named controls with no skips. The R16 replacement needed an indentation repair. The lock-inheritance edit needed a one-element tuple before its failure was evidence. The two waiting-span mutation runs and the three decisive Claude-review mutation runs each ran one test with zero skips. The two waiting controls and the three Claude-review controls each passed.

**Material findings and null envelope.** The findings above are the material findings from my inspection and tools. I launched no agents. This round produced synthetic PostgreSQL and test execution evidence for the two search guards, summary counts, named mutant rules and the two test fixes. Material areas outside that evidence include the merged full suite, the reference chunker, other Gate B work, real instances, production restore and capacity, retrieval quality, and faults beyond the listed edits. Production qualification and the X21 contract decision remain open.

**Variants and lineage.** The export was the control. I ran 60 distinct product edits: 52 final registry edits, two search guard removals, five product probes for the Claude review, and a first lock edit rejected by process-launch type checking. A duplicate libpq anchor and an invalid R16 edit were rejected in static checks. The first T04 stale-selection probe survived and a second hit a SQL permission error. The third reached the intended assertion. I tried two layouts for the new tests, then used separate fixtures to remove shared state. Four test-only probes measured the summaries, restored the old T04 wait, measured X21 and exercised its boundary. I chose edits to reproduce the named fault with the smallest local change. Repeats reused these edits. Earlier lineage is the supplied witnesses, registry and Claude diffs.

## Changed files

| File | Old SHA-256 | New SHA-256 |
| --- | --- | --- |
| `tests/test_increment10b_db.py` | `cd67f70cc7afc6fc6a161d6af16953bf73f7a423183b7c384140f1d52f1d4dc5` | `39e52a1e5a77ab1e8bde2c3a7c3605818117ac3fb9af698a11cec0252cc1de9c` |
| `tests/review_mutants.py` | `c96fb35419732f4132bdc0e549b35ef4f580037672b0192be937dc74b0a08f88` | `779dd33449403851ecba69c1459f69d2938e394438ee4d158baae500edf62cf6` |
| `tests/README.md` | `a5440ff336d778052fe5570d174866c8c9e3f1d05d1d45942806ea72106d48fc` | `b86d52e4bf27a68ad70819ed5999a33de826e865ec78037e7fd7d818fab0ffd1` |
| `src/upms/README.md` | `8e6777e983e3b21bd8bd5d8f148c86a7a82f241ee6d33bf2159af3364ac0cc6a` | `4d687d7c58e4c5efed0dc708dd8a1c6d374cce8dd18b59258b9a7cb6bb3cf9b9` |

The two Claude test files retained their input hashes. No changed file was found among the owner tool's pins. This report is new.
