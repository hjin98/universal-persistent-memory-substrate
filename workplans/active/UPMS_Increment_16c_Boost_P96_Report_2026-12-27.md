# UPMS P96 implementation report

27 December 2026 · SSDP 7.2.1 · Implementation candidate for Claude review

D-242 through D-244 govern the base. D-245 binds Amendment 2 draft 5
(`19933d95f04f561c724634c5c9b34f1433747e23bbe8fed04791f70c19cce555`).
D-247 binds Amendment 4 draft 3
(`ee9b8415296acc59b58cb8ac00bb28d94adbfdc038d8abb56935a6bea301cd7b`).
The [baseline vote table](../../scratch/texts/P96-vote-table.md) records the pre-edit behavior and observations. D-246 and D-248 are P97's scope. Amendment 5 is set aside.

## Candidate

- A4.1 and A2.1c/1d. The single-human owner can delete an own tagged revision by identity or scope. Responses show restricted identity and kind. Confirmation binds the shown effects after the final preview page. Scheduled execution rechecks those effects. Tag consent binds the actor, revision and tag. Agent tag requests are refused.
- A2.2a/b, 8c and 6d/e. The existing local and remote folder selection ranks verified cuts, then creation time. The fixed confirmation warning now describes the search that was skipped. Partial rebuilds require two text-open failures from the current rebuild and a freshly readable peer in the same scope. They recheck omitted text at the switch. Pilot status shows all three totals and warns strictly above their limits.
- A2.4, 7a/7b and A4.2a. Previews name the readable key left behind. Expand states the selected turn's capture gaps. Preview and status pages count their listed entries. Deletion previews and statuses and redaction acknowledgements carry the fixed search-words notice, including retries. Status retains the exception through completion. The README describes the owner commands and answers.
- [Source delta](../../scratch/texts/P96-source.tsv) is **600 additions and 98 removals**. No production schema step. For 8c the build follows the ratified words “twice in this rebuild.” A retry recorded by an earlier binary lacks that provenance and must earn it again.

## Evidence

The baseline table records each runtime probe. The deletion, P95 and index-rebuild batch passed **209** cases. Separate probes exercised **103** local queries, contained language and recorded-plan continuation.

Final deletion and P96 passed **117** cases, including joint rotation and three tagged restore cuts. Whole modules passed for index rebuild (**105**), session capture (**55**), daemon (**37**), rotation (**22**), 16c8a (**47**), P82 and P83 (**41**) and P87 (**15**). The full 16c8c run passed **75/79** before two fixtures were updated to W-112 and X27. Both updated tests passed in isolation. [Logs](../../scratch/logs/)

The full restore run passed **68/72**. Scratch custody passed on both trees with a short fixture path. The older deletion receipt retry passed after repair. A duplicate run stopped after two alias-path failures. Both cases passed on a short physical path. The two remaining replica errors reproduced on the baseline.

All **29** planted faults failed at their intended assertions. The global anchor check found zero invalid anchors across 4,817 definitions. [Fault results](../../scratch/texts/P96-faults.tsv)

The baseline table lists each older test edit and its ratified sentence, including the payload-open fixtures for X27 and the post-admission inventory oracle for W-112.

## Findings and limits

- **SERIOUS CHALLENGE F-P96-01, D3/D4, W-111.** D4 §9.2 distinguishes bound processing from E1 exact indexing. The witness says “no processor gets the text of a tagged record.” E1 still accepts restricted inputs under per-entry eligibility. Proposed wording for the owner is “Language identification, rule extraction and model jobs receive no tagged text. The trusted exact index keeps the restriction of every entry and releases none of its tagged text.”
- **F-P96-02, D3, W-99.** The shipped principal table permits one human. Synthetic second-human admission exercises disclosure withdrawal and the purge controller. Proposed wording for the later slice is “Before inserting a second human principal, commit every required withdrawal and cancel affected schedules. Preserve established purge obligations.”
- **F-P96-03, D4, backup retry.** The whole CLI module passed 13 of 14 cases. `test_p75_backup_retry_uses_original_settings` returns `plan_invalid retry_settings` on the frozen baseline and on P96. The backup settings retry remains open.
- **F-P96-04, D4, X25.** Both `QueueOrder` cases stop their worker with `AttributeError` on the frozen baseline and on P96. The process-based X25 case passed.
- **F-P96-05, D4, BK3/W39.** `ReplicaArchiveStale` and `TerminalReplacement` both return `replica_unavailable` on the frozen baseline and on P96. Neither replica trajectory has passing evidence here.
- **Open recorded findings.** F-CG-06 and F-CG-07 remain with the D2 processing and version work. F-CI-02 remains until search-word expiry is implemented. F-A4d-01 still needs independent review of all entitlement, receipt and restore trajectories. The linked vote table records which evidence rows were only partly exercised. W-101 has no ratified trajectory in these drafts.
- **Material findings and null envelope.** Release rejected restricted metadata, status could invalidate its own paging, and a tagged survivor needed a write check. Rebuild retries needed provenance and a fresh read. Restore receipts could carry the identity under `created`. No sub-agents ran. T159 used 240 fixture records and T97 used 2,400 arrivals without a burst. T155, T168 and X6 used reduced fixtures. Full-scale trials, live providers, real owner data, production custody, the reference chunker suite and independent review did not run.
- **Variants and tensions.** The copied merged baseline precedes one P96 candidate and 29 single-rule mutant descendants. Release and rebuild probes falsified earlier development states. Searched the named conformity reports and D-205 B8, D-209, D-245 and D-247. Found the E1 wording above, the search-word retention conflict and the open processing-window and version findings. Private discussions, hosted issues and unindexed predecessors were outside the search.
