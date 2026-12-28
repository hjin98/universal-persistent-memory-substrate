# UPMS increment 16c · P98 implementation report

27 December 2026 · SSDP 7.2.1 · Codex (AI) · For independent review

Eleven texts matched D-208 and D-242–D-248, including the bound amendment drafts. The `src` delta is
**126 added, 26 removed**. The D4 and D2 contracts stand. Stores that already hold split P97 runs need an
E1 rebuild.

## Repairs and material findings

- **F-RP97-01, 02.** On frozen P97 the batch cut changed an exact lexical zero to unknown, and one versus
  two hidden spans changed the visible total from exact to unknown. Purge erased all ten unrelated
  entries and left no work due. P98 ends E1 batches between notes and rebinds authenticated entries for
  complete surviving runs in the replacement segment. It retires the original body. The two-segment
  witness went from entry counts 1 and 2 to 1 and 1. The served absence sentence also held before and
  after purge with A evaluated. A retry can interleave with fresh work. Dropping all occurrences of the
  trailing note, as in the review diff, can advance the seek point past a fresh span. P98 keeps the
  ordered prefix and tests that trajectory.
- **F-RP97-03, 05, 07, 08.** Names keep `#` and `@` alongside F-CH-03 normalization. Compiler 6 refuses
  earlier continuations. Backfill recomputes old lookup keys from sealed declarations. Context carries the
  passage notice in data and text for a multiword objective with admitted multispan text. Q4-7(d)
  publishes its E1 fixture, then compares exact one with exact one. The review overstated F-RP97-08. The
  idle lookup could scan current rows, but P97 opened zero current declarations in the probe. P98 drains
  legacy pages and waits 60 seconds after exhaustion, while hub work continues.
- **F-RP97-06.** A lone E1 note may use the 10 MiB file bound within the existing lease and retry rules.
  A default-batch witness published a 1.14 MB run beside two smaller notes. The default scheduler sealed
  five-span files of 1.10 MB and 10 MiB in 1.61, 13.26 and 29.82 s across three ASCII trials. Peak
  fixture RSS was 1,735, 1,877 and 2,763 MiB with a 2 GiB additional virtual-memory limit. All runs
  published entries with no retry. Legacy nested redactions whose offsets cannot prove inherited gaps
  still withhold exact absence.

## Measured evidence

**F-RP97-04.** Border checks take one index-key lease per segment and recheck it for use. Paired E1
evaluations compared the original and new check on the same synthetic three-span notes, using both real
statistics layouts in turn. Two warmups and 16 timings per treatment, alternating P97/P98 order. No other
P98 test ran during this stretch. Medians are wall milliseconds. Total evaluation key lookups fell from
103/306/610 to 5/11/19.

| Notes | Segments | With entries P97 → P98 | Without entries P97 → P98 |
| --- | --- | --- | --- |
| 100 | 2 | 29.0 → 11.5 | 28.3 → 13.7 |
| 300 | 5 | 73.0 → 23.1 | 76.9 → 28.9 |
| 600 | 9 | 154.0 → 42.1 | 150.6 → 53.3 |

The generated oracle (seed 981227) created 77 notes, ran 14 redactions, eight purges and a compaction,
and left five notes in the delta. It found no missed crossing in 841 query–span pairs for 334 queries and
checked 48 polarity evaluations. Both hidden-world projections ended with exact zero. The inherited P97
Unicode oracle found zero misses in 47,311 crossings.

## Regression and limits

Whole modules ran for P98 (8), P97 (28), index (50), deletion (99), restore (63), long-text index (41),
waiting (72), and increment 16c (24). Corrected controls passed on rerun. The long-text opt-in and
real-socket cases passed. Logs include `append-final.log`, `p98-control.log`, `large-final.log`,
`served-final.log` and `faults-final.log`. Nine single-fault variants, `p98_*`, were killed at the named
assertions. The global check found 4,872 valid definitions. Final logs are in `scratch/logs/`. The
fixture sentinel reported zero real-host probes.

**Open.** SC-P97-01 remains with the D4 owner under §§8.3 and 14.6. F-RP97-06 retains the legacy-gap
case. C-9.1-15, F-CH-01 and F-LEAD-E2-01 remain for border reading. The deliberate P91 failure and
reference chunker files were outside the run. No test was skipped for Unix sockets.

**Variants and null envelope.** One P98 implementation lineage from P97, nine isolated fault descendants,
and two code variants across two statistics layouts. The P98 generator used one seed. The file trials
used three size/density cases. Evidence covers marked borders, synthetic lifecycle paths and component
timings. Pilot-sized throughput, timing non-disclosure, and legacy-gap recovery remain unqualified.
Fixture binaries and models were one directory above the supplied relative paths.

**Tensions.** Searched D1 F-43–46, D2 §§3–4, 7 and 11, D-208/D-209, D-246/D-248, and the W-110/T167
reviews. Found F-A6d-07–12, F621-01’s equal-resource residual and D-208’s editorial F-D207-R3-01. The
primary F-LEAD-E2-01 and hosted history were outside reach. No agent work was delegated.
