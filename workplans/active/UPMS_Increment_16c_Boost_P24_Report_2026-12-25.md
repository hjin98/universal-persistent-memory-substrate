# P24 · Deletion preview, whole-scope delay, affected parts · 25 December 2026

SSDP 7.2.1. Author: Claude (Opus 5.6), who also reviewed P14 and found these faults. The review by another model family is still to come. Input: `UPMS_Increment_16c_Boost_P14_Claude_Review_2026-12-25.md` (F-RP14-01 to 05). Texts: D4 0.85 §§7.1, 12.6, 12.7, 13.2, 16; evidence 1.89 X5, T84, T168, BULK-1; D1 1.22 F-46; core 6.34 §§12.3, 14.2. No text and no schema changes.

## What was wrong and what changed

All product changes are in `src/upms/deletion.py`.

**1. The preview lost readable effects without a sign (F-RP14-01).** Copies the caller cannot read used up the 1,000 places. The search for dependents began only from the first 1,000 units, so a target behind many copies was not searched.
- Only entries that the caller may read take a place now.
- The search starts from every affected record.
- The flag "truncated" is set when all places are taken, as before. All places now hold readable entries, so the flag depends on nothing hidden. When the entries fill the limit exactly, it says "truncated" although nothing is missing. That was so before.

**Why hidden records have no limit of their own.** A limit would have to be reported when it is reached (§16), and the report would show that hidden records exist (F-46.2). So the work on them is made cheap instead:
- A new function `_readable` asks the database for 100 records at once. It drops those that a tag, the scope's rights, containment or a deletion withholds, and the renderings whose source or link is withheld in this way.
- `authz.readable` still decides on every record that remains. The set query can therefore only withhold, never admit.
- The time still grows with the number of copies, as it already does for the purge set, which must be complete.

**2. Emptying a scope did not wait (F-RP14-02, F-B5-01).** The check for a readable remainder now leaves out everything that goes with the targets. The deciding sentence is in D4 §12.6: a deletion is bulk "when it names more than 100 units (**initial default**), or when it deletes a whole scope". The first measure counts what is named, the second what is deleted. The same section says that a rendering of the target "is purged with it". "More than 100" still counts named units only. The clearer wording that P14 proposed stays with the owner.

**3. Affected index parts (F-RP14-03).** The statement is now the simpler one: each hit carries its tier, and links are looked up instead of compared in pairs.

**A new finding on the way, F-P24-01.** My review measured the simpler statement on its first runs only. The committer keeps one connection. There PostgreSQL turns a repeated statement into one plan for any number of targets, and that plan compares every pair again. The simpler statement then took 18 s for 10,000 targets, three times as long as P14's. So the figures 1.3 to 2.0 s in my review did not hold for a running service. The statements for the parts, the purge set and the dependents now run with `prepare=False`, so each is planned for its own targets.

**4. The T84 test (F-RP14-04)** no longer accepts a flag that gives hidden copies away. It is no longer an expected failure.

## What is checked now

- `test_T84_hidden_copies_change_nothing_that_the_preview_shows`: two targets, their notes, a readable copy, then 2,000 hidden copies, half by a tag and half by a link to a hidden record. They stand before and after the targets in the order of the search. Entries, flag, delay and the number of single rights checks must be the same with and without them, at four sizes of the limit. At two sizes readable effects are cut, and the flag must say so. Two named targets with 2,001 copies do not wait the hour.
- `test_T84_the_batched_check_agrees_with_the_right_to_each_record`: `_readable` against `authz.readable` for every record of the fixture, among them corrected, redacted, deleted and hidden ones and renderings that depend on them, for direct entry, a known session and an unknown one.
- `test_BULK1_no_readable_survivor_after_the_exact_purge`: the skip is gone.
- `test_T168_segment_lookup_reads_only_candidate_records`: also that the three statements stay unprepared on a lasting connection.

## Measurements

Synthetic stores, shared host at load 17 to 29, wall time. Processor time was not taken.

**One preview with hidden copies**, seconds, two runs per cell. "Base" is the tree before P24. It checks at most 1,000 copies and loses the note in every row that has copies.

| Hidden by | Copies | Base, fresh | P24, fresh | Base, analyzed | P24, analyzed |
| --- | ---: | ---: | ---: | ---: | ---: |
| tag | 1,000 | 0.63–0.64 | 0.03 | 0.34–0.35 | 0.04–0.05 |
| tag | 10,000 | 3.4–3.5 | 0.20–0.23 | 0.37–0.38 | 0.23–0.24 |
| tag | 100,000 | 0.8–0.9 | 2.0–2.2 | 0.8 and 33 | 2.2 |
| link | 1,000 | 2.0–2.1 | 0.06–0.07 | 3.4–3.5 | 0.04–0.05 |
| link | 10,000 | 2.1 | 0.29–0.30 | 18 | 0.27 |

**Statements on a lasting connection**, 100,000 records, 300 parts, planner statistics present, 15 earlier runs, one run per cell, seconds.

| Statement | Targets | P14 | P24 before `prepare=False` | P24 |
| --- | ---: | ---: | ---: | ---: |
| Parts | 1 | 0.01 | 0.03 | 0.03 |
| Parts | 1,000 | 0.72–0.74 | 2.3 | 0.13 |
| Parts | 10,000 | 6.1–6.2 | 18.1 | 1.1 |
| Dependents | 10,000 | 5.9–6.3 | 13.8 | 0.09 |
| Purge set | 10,000 | 0.08–0.10 | 4.2 | 0.07 |

The text of the purge-set statement did not change, so its 4.2 s can also occur in the old code once the plan for any number is chosen. For one target the new parts statement is about 15 ms slower than P14's.

The pairs of part and scope agree with the statement before P14 in 1,008 of 1,008 random comparisons (3,689 pairs), run again on the final code.

## Runs

TCP database, no Unix sockets in the sandbox.

- `test_deletion` on the final code: 47 passed, no skip and no expected failure.
- 17 other modules that delete records and use renderings or archives, complete: 612 tests. 608 passed or were skipped (69 skips).
  - Three errors are Unix sockets that the sandbox refuses: `test_increment16c6c_db.RoundTwoMirror` (`test_S6_T112_authenticated_secondary_log_has_no_removed_text_or_plain_hash`, `test_V29_capture_waits_for_the_real_mirror_stage`) and `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`. Please run them outside.
  - One failure is older than this piece: `test_contained_restore_db.ArchiveRoundTrip.test_TE_02_every_mark_survives_an_archive_and_its_restore_at_two_bounds` counts 64 where 59 is expected. The base tree fails in the same way.
- `test_bulk_delay_db`: 5 passed in 29 minutes. That process began before `prepare=False` was added. The four short cases passed again on the final code. The case with 1,000 events did not run again.
- `test_archive_ops...test_BK5_failed_publication_attestation_releases_deletion_and_key_holds` fails when it runs without the tests before it, in the base tree too: its record is then the only one in the scope, and the deletion waits. The complete module passes.
- Mutants: the nine `p24_` ones fail at the intended assertion on the final code. Ten older ones (four `p4_`, three `p14_`, `c16c5_hidden_dependent_refuses`, `c16c8b_whole_readable_scope_immediate`, `c10b_r1_deletion_ignores_A_dependencies`) were also killed, eight of them only before `prepare=False`. Nine of the ten have new anchors, with the same fault. `c16c5_hidden_dependent_refuses` is killed by a refused release and not by the assertion on the confirmation. `--check-anchors`: 2,683 definitions, none invalid.

## Weak points and open matters

- With 100,000 hidden copies of the targets a preview takes about 2 s, and the same work runs again at confirmation while other commits wait. The time itself grows with hidden copies. Someone who can measure it closely could guess at them. This was so before through the purge set.
- Some hidden renderings still cost a single check each: those hidden only through a link of a link. The set query looks one step deep.
- A shorter way exists: let `authz.readable_revisions` answer for the inspection route as well. It would remove the set query from `deletion.py`. I left it because `authz.py` is outside this piece.
- Previews issued before this change can get `preview_changed` at confirmation where the entries or the delay now differ. A scheduled deletion of that kind is cancelled with a fresh preview. Nothing is deleted without a new confirmation.
- `basis_records ?|` in the search for dependents still compares pairs. The column can hold a JSON null, which the other form refuses. It matters only with many decisions and many targets.
- The barrier as a whole was not timed, nor a full hour of 1,000 deletions.

## The four questions

- **Findings:** F-P24-01 above, repaired here. No agents were launched.
- **Realized results:** yes, synthetic PostgreSQL results only. Examined: the tests, comparisons, mutants and times named here. Not examined: real data, concurrency, restore, replica, contained scopes in `_readable`, the hour of T168, Unix-socket runs, D2 1.18.
- **Variants:** four of the parts statement (before P14, P14, simpler, simpler and unprepared), three of the preview (base, a trial in the P14 review, this one), and the mutants. The unprepared form was chosen after its slow predecessor was seen, by the same pairs and the lower time on one synthetic store. That store was also used to find the fault; there is no separate one.
- **D1 authority:** F-46 (hidden records are not counted, limits are stated). Searched for tensions: the D1 1.22 review and ratification, the reading of F-46.3 under D-209 and the D-207 package. The reading, accepted by the owner, covers unprocessed spans and leaves F-46.1 and F-46.2 as they are. No recorded conflict found. Other decision records were not searched.

## Changed files · SHA-256

- `src/upms/deletion.py` `d61659165eadf44defef5ab8655e05a46bf0ef9f45fe8b2410f3c18042c28131`
- `tests/test_deletion.py` `818205956ed6c27d114b3d168af4a51f81da8c28b30c98f00fc5143c51ad9989`
- `tests/review_mutants.py` `0a18a7a69e08dfd0d99cfce6f5a61b8ebe8fc8e79957207f7c95f54e9ed2fb4d`
