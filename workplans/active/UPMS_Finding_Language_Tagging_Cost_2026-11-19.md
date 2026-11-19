# UPMS Finding: the Cost of Language Tagging at Capture, 19 November 2026

19 November 2026 · observed and written by Claude (AI, Opus 5.5) while preparing probe P-13 stage 1 · **finding record, not authority**: it changes no text and decides nothing

**Subject:**
- **Code:** `src/upms/lang.py` (`tag`, `_segments`, `_language_runs`, `_distinct`), called by `capture.spans_for` from `capture_direct`. File SHA-256 at the time: `capture.py` `89ee6cbe535c66427192bfd53d897e37180a92e67a6ed2b86fd10dbe37e5c598`.
- **Authority it bears on:** D4 0.48 §8.2 and §8.3 (capture and language tags); the latency targets of core 6.29 §14.2, checked in qualification (evidence 1.50 W-27).

## 1. Observation

These are wall-clock times of `lang.tag` on this host, one call each, on seeded synthetic text of random lower-case "words" (`.dev/env`, Python 3.12):

| Text | 1 KB | 2 KB | 4 KB | 8 KB | 16 KB | 64 KB |
| --- | --- | --- | --- | --- | --- | --- |
| No sentence punctuation (one sentence) | 0.13 s | 0.25 s | 0.70 s | 2.1 s | 7.6 s | — |
| Sentences of 6 to 18 words, ending in `.` | — | — | 0.49 s | — | 1.9 s | 7.7 s |

A 100 KB unpunctuated text did not finish in 110 s. With the identifier unbound, a 107 KB capture took about 64 ms in all, so the identifier dominates the cost of a capture.

## 2. Interpretation (the author's, not verified)

- **Within one sentence, the cost grows about quadratically.** Each boundary lingua proposes is checked by `_distinct` on both whole halves of the sentence. The number of proposals grows with the sentence's length, and so does each check.
- **Sentence-shaped text is linear,** at about 8 KB/s. That may be slower than real prose, since random words are unlikely n-grams.
- **Extrapolation:** a single capture of 1 MiB without punctuation, inside the capture limit (`MAX_INLINE_BYTES`), would take hours.

## 3. Significance

- **Availability.** One unpunctuated paste, such as a log, a minified file or a base64 blob that passes the never-store patterns, can hold the capture path for minutes to hours. No bound on the identifier's time or input exists in the code.
- **Scale.** F-ENV (100,000 events, 10 GiB) cannot be captured through the identifier in practical time. P-13 stage 1 therefore captures its bulk corpus with the identifier unbound, and says so.
- **Not shown:** the cost on real prose and on non-Latin scripts.

## 4. Next question

**For D4 and its implementation:** should the identifier run on bounded windows, cap the length of a sentence it examines, or have a time budget after which spans are tagged `und` and marked degraded, as for an ineligible scope? Any of these changes the tags that capture records, so it goes through the D4 owner, not a silent fix.

## 5. Status

- **Open.** Revisit at the next capture or language-tagging revision, or before Gate 1a-core qualification of capture latency.
- **Evidence strength:** single timings on one host, synthetic text.
