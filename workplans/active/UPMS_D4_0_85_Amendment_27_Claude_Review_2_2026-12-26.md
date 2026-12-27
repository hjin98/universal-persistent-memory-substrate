# D4 0.85 · Amendment 27, draft 2 · Claude review 2

26 December 2026 · Claude (AI, Opus 5.6). Input SHA-256 `6b4982e00063e6000e19155dec544530049ea42bde4e76a090c15cafe5d49893`.

**A: PASS**. **Leaving out B: NO-PASS** until the page says the text below. Old texts: exact, once.

- **F-A27-01, closed.** An unrelated removal leaves parts usable. A corrected note costs one rebuild of its part (at most 256 spans): the old revision then leaves the input.
- **F-A27-08 · limit.** “Restrictions” could include suppressions. Barring those notes could leave a rebuild unfinished. Add: “A suppression bars nothing (§12.4).”
- **Durable check: right.** It cost 0.3–0.5 s per tier, without referents.
- **F-A27-02 · limit, open.** With 100,000 spans the switch took 0.08 s without old bodies. Deleting half of them took 1.6 s, 16 per tier and commit at most 0.45 s. With all bodies, 2 s fails. Add: “Retired bodies may leave in later commits, before `purged_live` is reported for a deletion in their scope.”
- **F-A27-09 · limit.** U3 no longer refuses an expired sealed append; only U2 does. Write: “Except under U12, refuse a new submission for publication of the expired output.” In U12 part 2 write “delete, and separately correct, a staged input”.

**F-A27-10 · must · The page hides what B leaves.** The trace switched language detection off. At load 25, E1 alone for 10 MiB took 24–25 s in English (published) and 70 s in unknown language (build steps only). German, French and Chinese cost about as much (2 MiB samples). The limit is about 45 s. Replace B with:

> **B: Defer.** A long file in one language is indexed in one piece, within a minute. In our test an English file of 10 MB, the largest allowed, took 25 seconds. A file in another language, or with language detection off, is too slow above about 6 MB, and sooner on a slow or busy computer. Two such 10 MB files were indexed before the one-minute rule and never since. The file stays saved and readable, but its word index stays unfinished. A search has two seconds, so it will normally report the file as unchecked. A word search that includes it cannot say “nothing found”.

**Correction to review 1.** Hashing each term once helps more here: 9.4 to 6.2 CPU s for unknown language, same postings. With less reserve, 10 MB might fit without a new rule.
