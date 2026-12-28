# UPMS increment 16c · P97 with P98 · second review by Claude

27 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6); Codex wrote the pieces · Probes: `scratch/rp98-probes`

**Verdict: NO-PASS.** Both musts of my first review are closed. P98 brings two new ones, the second through a wrong finding of mine.

## Must

**F-RP98-01 · A large Chinese file falls into batches of one span.** `_e1_batch` takes a whole note of up to 10 MiB, but a batch has one key lease of 60 s. D4 §8.2 admits such files. The builder timed only ASCII files of five spans.
- A generated 10 MiB file, Chinese paragraphs with English lines, has 24,509 spans. It ran out of time twice. Then `_apart` built one span per batch, about 1 s each. Extrapolated, that takes over six hours; until then most of the file is unindexed.
- With P97's batch bounds: 96 batches, 204 s, no failure.
- On this shared host 5.0 MB took 41 s and passed.
- **Repair:** after such a failure take normal batches. Result: one failure, then 98 batches in all, 396 s, nothing due. The note then has no border entry, as before P98.

**F-RP98-02 · `get_context` shows an untrue notice.** It joins the words of the objective with `OR`. The notice says that a note can "hold all the words and be missed". In the probe that very note was found, beside the notice. W-107: "No other answer has the sentence." **My F-RP97-05 was wrong.** **Repair:** take the lines out again; the P98 test must expect no notice.

Both: `scratch/rp98-probes/repair.diff`, not applied. In a private copy the tests of P97, P98 (one expectation changed) and `test_increment16c_db` pass, one skipped. The first needs a test and a fault.

## Answers

1. **F-RP97-01 and -02 are closed.** My old probes give "exact", also for the hidden pair. New: 51 random steps with retries, small and normal limits, rebuild, rotation, merge, and purge of the first, middle or last note, also during a build. After each step every whole run had one entry and no E1 work was left.
2. **True.** My diff could drop a fresh span that stood before other fresh notes; the seek point then passed it.
3. **Memory:** I found no limit in force for the worker. My Chinese file raised the test process from 1.7 to 3.6 GiB. **Time:** F-RP98-01. Too little memory ends the same way (simulated).
4. **-03** is closed for `#` and `@`; **-04**, **-07** and **-08** are closed; **-05** see above. By reading: compiler 6 refuses old continuations, and a reissue looks names up again. An old name key is not used until it is renewed.
5. The logs show all nine faults killed as intended; I did not rerun them. `p98_context_notice_omitted` protects the wrong behavior. No test has a large file with natural spans.

## Limits

- **F-RP98-03** Other signs still fall away: `A*` is `A`, `_init` is `init`, `--force` is `force`.
- **F-RP98-04** A slower host can finish a large note in two parts. It then has no entry until a rebuild.

SC-P97-01 stays with D4's owner.

## Record

- **Realized results:** produced and examined as above. **Not examined:** P96, whole other modules, restored stores, a real upgrade, the full run of single spans.
- **Variants:** one repair, its first draft corrected after an error; two Chinese texts (same result), four sizes, two seeds; no selection.
- **Tensions:** D1 1.22 F-46 and D2 1.18 §§3–4, searched in the first review; nothing new. Hosted issues not reached.
- My model family wrote the amendments.
