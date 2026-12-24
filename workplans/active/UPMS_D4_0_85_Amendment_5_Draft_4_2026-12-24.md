# D4 0.85 · Amendment 5, draft 4: what V-16 measures of the write-ahead-log archive

24 December 2026 · SSDP 7.2.1 · D4 · Written by Claude (AI, Opus 5.6), with most of the wording taken from Codex's third review · **PROPOSED, not ratified.** It needs the owner's ratification. It replaces drafts 1 to 3 (`UPMS_D4_0_85_Amendment_5_Draft_1_2026-12-24.md`, `…_Draft_2_…`, `…_Draft_3_…`). Their reviews are `UPMS_D4_0_85_Amendment_5_Sol_Review_2026-12-24.md`, `…_Sol_Review_2_…` and `…_Sol_Review_3_…`.

**Changes:** `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` (SHA-256 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), V-16 and C-14.3-6. It is in force by D-209, with Amendments 1 to 4 (D-210 to D-212, D-214). D4 0.85, the pilot profile and the product stay as they are. The amendment concerns only the mode with the online replica. WAL is PostgreSQL's write-ahead log.

## Why

Evidence 1.89 V-16 requires WAL file gaps of at most 60 s. At the required `archive_timeout = 60 s`, the supplied local traces show steady file gaps of 59.92–60.49 s and first-segment oldest-commit ages near 300 s in two startup probes. The switch setting provides no file-publication deadline. Keep the old failures as results under the old oracle. Core 6.34 §14.2 and D4 §14.3 set a replica-mode site-loss canonical RPO of at most 15 min, log RPO of zero and RTO of at most 4 h. D4 and profile 0.60 §3.5 specify the 60 s switch setting. This amendment proposes a 15 min deadline for a component test of secondary WAL delivery, based on the governing recovery requirement. The replacement requires owner ratification and fresh execution.

**The criterion changes after a failed test (F-S1-02, F-S1-03).** Its new value comes from the accepted recovery requirement, not from the measurements.

## Text

**1. V-16.** The change cell reads:

> New case over 8 simulated days in replica mode: exactly one base per simulated day in `backup_inventory`, payload and key-inventory snapshots at each base position, nothing older than 7 days, with the expiry verified at the seven-day boundary. Mutants: weekly base; 14-day rotation.
>
> Real-time replica branch. Bind the PostgreSQL build, WAL segment size, effective settings, secondary target, restart procedure and workload before the run. Assert `archive_mode = on`, `archive_timeout = 60 s` and the product archive command on the writable primary. Use the normal backup worker and its secondary publication path. Exercise low-volume WAL-logged commits over at least three verified timer switches, including a commit just after a switch. Exercise the first workload commit after a normal primary restart and a final isolated commit after idle. Keep the worker running and issue no further stimulus writes through the final deadline. Record intervening activity. If a fixture switch, forced checkpoint, base backup or segment fill masks a timed case, that case is inconclusive.
>
> From primary WAL, bind each stimulus transaction to its timeline and full commit-record byte range. Independently enumerate every segment from a verified contiguous starting archive position through the end of that record, including boundary crossings. On the secondary, verify that each required final segment decrypts to the complete corresponding primary segment. On one monotonic timebase, bound elapsed time from before dispatching the transaction's first command to confirmed durable secondary publication of its required chain, including file and directory sync or equivalent. Require the upper bound to be at most 900 s for every commit, including the final one. Missing, corrupt, late or indeterminate publication cannot pass. Report the count, maximum upper-bound age and outcome per case. Reject separately an acknowledged but omitted segment, a truncated file under the right name, a segment left in the spool, and a correct file visible before the deadline whose durable publication completes after it.

**2. C-14.3-6.** The row of Appendix B reads:

> | C-14.3-6 | Daily base backups, continuous WAL archiving, matching payload and key-inventory snapshots, rotation within 7 days | T13(d), T84, V-16 | covered | V-16 checks the effective archive setting, structural backup duties and durable secondary WAL continuity within 900 s in the declared workload. Revised timing evidence pending. |

X18 still measures end-to-end site-loss recovery against core §14.2 and D4 §§14.3–14.4, including canonical RPO, log RPO and RTO. V-16 supplies evidence about the WAL archive leg only.

## Choices, proposed

| Choice | Value | Why |
| --- | --- | --- |
| The bound | 15 min (900 s) | It is the accepted bound for the loss of the site |
| Where it is measured | On the secondary, not in the primary's spool | A file on the primary is lost with the site |
| Start of the clock | Before the transaction is sent | A timestamp before transaction dispatch gives a conservative elapsed-time upper bound when paired with confirmed durable publication on the same timebase |

## The strict alternative

Draft 2 with Review 2's F-A5-05–07 would add a separate 60 s durable primary-spool target. It needs a 50 s setting and corresponding configuration check, startup and live-enablement initialization, and qualification of those paths and local timing. A qualified target would bound local staging delay and expose local misses earlier, including during steady running. Its effect on secondary delivery and site-loss recovery is unmeasured. At 16 MiB per segment and one timer switch every 50 s or 60 s, seven days produce about 189 or 157.5 GiB per retained stream, respectively. Size-driven or forced switches and backlog require separate capacity evidence.

## Effect

- **Product.** None.
- **What is given up.** The accepted 60 s file-gap test is superseded on ratification. The startup probes characterize local archival age. Revised secondary timing and site-loss recovery remain to be demonstrated.
- **Upstream.** Nothing is narrowed.

## Changes from draft 3

F-A5-08 to -12 are taken in the reviewer's words, with the optional wording. The third review passed the way itself (the authority for the change, the bound of 15 min, the structural branch). The reviewer has not read draft 4.

## What would reopen it

An accepted requirement for a loss smaller than 15 minutes; a missing or late segment; a failed recovery exercise.
