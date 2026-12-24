# D4 0.85 · Amendment 5, draft 3: what V-16 measures of the write-ahead-log archive

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces drafts 1 and 2 (`UPMS_D4_0_85_Amendment_5_Draft_1_2026-12-24.md`, `…_Draft_2_…`). Their reviews are `UPMS_D4_0_85_Amendment_5_Sol_Review_2026-12-24.md` and `…_Sol_Review_2_…`.

**Changes:** `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), V-16 and C-14.3-6. It is in force by D-209, with Amendments 1 to 4 (D-210 to D-212, D-214). D4 0.85, the pilot profile and the product stay as they are. The amendment concerns only the mode with the online replica. WAL is PostgreSQL's write-ahead log.

## Why

D4 §14.3 fixes `archive_timeout = 60 s`, and V-16 asks for "WAL gaps ≤ 60 s". With that setting the gap cannot stay within 60 s: PostgreSQL acts only after the whole timeout has passed. The first test that measures it shows gaps of 59.92 to 60.49 s in normal running, and about 300 s from the first commit after a start of the database to its archive (F-S1-02, F-S1-03).

**This draft changes the criterion after a failed test. The reason must therefore come from the accepted texts, not from the result.** They ask for the following:

- Core 6.34 (table row "Recovery") and D4 §14.3: after the loss of the primary site, at most 15 minutes of the canonical store are lost. That is what the archive is for.
- D4 §14.3 gives the timer as the setting of a tool ("tools an initial default"). It promises no interval of 60 s.
- No text above V-16 asks for a gap of 60 s. V-16 took the number of the setting as the number of the result.

Drafts 1 and 2 kept 60 s as a target of its own, with a timer of 50 s and a checkpoint at each start. The reviews showed what an honest test of that target needs: the bytes of each commit record, one time base for the insertion and the durable file, three ways of starting, and a new failure report. That is a lot of machinery for a number that no accepted requirement needs.

## Text

In V-16, "WAL gaps ≤ 60 s" is replaced. The change cell reads:

> New case over 8 simulated days in replica mode: one base per day in `backup_inventory`, payload and key-inventory snapshots at each base position, nothing older than 7 days. Mutants: weekly base; 14-day rotation. Real-time branch, with the product's archive command and backup service, the effective setting `archive_timeout = 60 s` asserted, and commits that do not fill a segment: over at least three switches by the timer in normal running, and from the first commit after a restart of the database, every commit is in a complete, encrypted segment on the secondary within 15 min of the start of its transaction. The expected segments come from the primary's WAL positions, not from the files that arrived; each decrypted segment equals the primary's. After the last commit nothing more is written, and the same bound holds for it. The largest age in each part is reported. Mutants: every second segment acknowledged but not published; a truncated segment under the right name; a segment left in the primary's spool.

In Appendix B, row C-14.3-6 reads:

> | C-14.3-6 | Daily base backups, continuous WAL archiving, matching payload and key-inventory snapshots, rotation within 7 days | T13(d), T84, V-16 | covered | V-16 covers the daily bases, the snapshots, the rotation, the effective archive setting, the unbroken sequence of segments and their arrival on the secondary within the site-loss RPO of C-14.3-4 |

X18 keeps "RPO and RTO within §14.2" for the whole restore after the loss of a site. V-16 does not replace it: a segment on the secondary is not yet a proven recovery.

## Choices, proposed

| Choice | Value | Why |
| --- | --- | --- |
| The bound | 15 min | It is the accepted bound for the loss of the site. The age of a commit on the secondary is a part of that loss |
| Where it is measured | On the secondary, not in the primary's spool | A file on the primary is lost with the site |
| Start of the clock | The start of the transaction | It is earlier than the commit record, so the measured age is never too small |

## The strict alternative

The owner may prefer 60 s as a target of its own. Draft 2, with the replacements F-A5-05 to -07 of its review, is that way. It costs a changed setting, new code at the start of the database and when the replica is enabled, a larger test, and about 189 instead of 157.5 GiB of segments in seven days of constant commits. It buys at most about four minutes less loss, right after a start of the database, if the site is lost then.

## Effect

- **Product.** None.
- **What is given up.** A tested limit of 60 s for the gap. After a start of the database, commits can take about 5 minutes to reach the archive, by the present measurements. That stays within the 15 minutes.
- **Upstream.** Nothing is narrowed.

## What would reopen it

An accepted requirement for a loss smaller than 15 minutes, or a measured age near the bound.
