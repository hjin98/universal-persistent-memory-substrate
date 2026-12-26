# Amendment 23 draft 1 · Sol review 1 · 26 December 2026

**NO-PASS for owner ratification** under SSDP 7.2.1.

1. **Must fix.** The two checks can support a dated estimate. The draft can count the wrong bytes and still reads as a promise of recovery.
2. **Limit.** Thirty days is a defensible starting choice. There is no basis here for a better number. Ask the owner to accept the period and the possible download explicitly.
3. **Must fix.** A restart, a stalled backup or a long suspension should leave the archive estimate unknown once the required evidence is missing or too old.
4. **Must fix.** All eleven quoted old fragments match once. The edits miss recovery and status wording and do not make the four warnings agree.
5. **Must fix.** Bounded background work is feasible. The draft leaves a path for one slow target to starve others and promises a cadence the service cannot guarantee.
6. **Must fix.** The owner page promises a full read at publication and a bound on finding damage. The rule provides neither on every target.

## SERIOUS CHALLENGE · D3 and D4 protection contract

F-RP51-01 stands. A19 ties evidence to each statement. Target I/O cannot have a reliable 200 ms bound when a store can stall. The proposed split is sound, but it also permits a listing to renew the claim about bytes that were never verified at that name. Even a correctly bound listing can conceal damage. The core then says the machine's loss is survivable to that cut. Resolve the evidence and the strength of the claim together in F-A23-01 to -04.

## Musts

**F-A23-01 · must · Bind both checks to the same published copy.** Reading all bytes without comparing them can bless a different file. A verified read followed by a listing of a replacement can give that replacement the old check's time. A cached positive can also survive a recorded removal or a target rebind. A disappeared digest or file ID cannot silently become a match.

In D4 §14.5, replace the whole A19 “Protects now” bullet, including its last sentence, with these paragraphs and F-A23-02:

> For the protection statement alone, a copy counts when it has proved publication, is still eligible at its recorded target and final name, and has both a matching listing at most two minutes old and a successful full check at most 30 days old. Show the two times and how the full check was made. This use of earlier evidence is only for the statement. Publication, retention, upgrade, restore and deletion keep their own checks.
>
> At publication the full check is step 2 and verification at the final name. Record whether it used read-back or an accepted provider digest. For a later full check, read all bytes at the final name and compare their size and digest with the expected published bytes. In either case bind the listing used for comparison to that verified copy at the final name. If the binding cannot be established, the full check earns no credit. Keep evidence separately for each target binding and published copy.
>
> A listing check uses the available name, size, digest, change time and file identity. It matches only if the name is present and all available facts agree with the full check. A missing name, a changed fact or a fact no longer supplied ends that match. A recorded exit, a changed target binding, or later evidence against the match supersedes the earlier positive. A later matching listing alone cannot reinstate a copy after such a difference. An incomplete listing or a failed attempt cannot establish absence or renew either time.
>
> “Verified off-machine archive”, here, in §14.3, in core §§12.7 and 14.2, and in Profile 0.60's Recovery row, means an off-machine copy on a remote target that counts under this rule. A sync folder remains declared. Keep past publication and the latest backup attempt separate from both check times.

**F-A23-02 · must · Age is elapsed time.** A clock set back, a machine sleeping for ten minutes or an old answer finishing late can otherwise give a stale observation a fresh life. The first listing after an instance restore cannot revive a full check brought back from the old instance.

Add to the same definition:

> At each statement, use elapsed ages that include time suspended. A clock step, delayed answer or retry cannot make an observation younger. Date a listing no later than when the request began if the observation time is unknown. An answer received after its usable interval earns no credit. On ordinary restart or replay, make a new listing. Reuse a full check only if its age and binding can still be established. After an instance restore, require a new full read of each copy before counting it. When the age cannot be established, treat the evidence as unavailable.

**F-A23-03 · must · Unknown is a missing basis, even if the listing is fresh.** A fresh name with a 31-day-old full check passes neither positive predicate, yet A23's fourth warning applies only to an old listing. The first case and its replacement overlap. A local-only configuration can also be mistaken for unknown. Classify these once and use the classification in the table, warning and tests.

Replace A23's core §12.7 table insertion and warning edits with the following. Add the row before “Online replica” and replace the first warning, keeping the age and failed-attempt warnings.

> | No off-machine archive counts and archive protection could not be checked under D4 §14.5 | Process failure and restart | Loss if this machine is lost could not be checked. Show any last successful publication as history and any sync folder as declared. |
>
> Use the online replica row when the replica counts. For the archive estimate, use the newest counting off-machine copy even if other copies could not be checked. Use the unchecked row only when no off-machine copy counts and an eligible one remains undecided. Keep any declaration visible as a declaration.
>
> With no online replica enabled and no verified off-machine archive counting, warn “protection could not be checked” if an otherwise eligible off-machine copy cannot be decided under D4 §14.5. Use “no verified off-machine archive” if there is no eligible publication or current evidence rules out every eligible copy. An expired or missing check, or a changed listing awaiting a full check, leaves that copy undecided. A complete current listing that shows the name absent rules it out for that observation. These two warnings exclude each other. The other warnings retain their conditions.

In D4 §14.5 “Protection statement”, replace “from the backup configuration and the inventory” with “from the backup configuration, inventory and check evidence”. Keep the one L0 line and its existing budget. Add after the line's template:

> Use the same conditions in status and L0. If several warnings apply, render them on that single L0 line. In the detailed statement label the matching listing and the last successful full check separately. For an unsuccessful check show “last tried” if a time is shown. Show no check time for a conclusion drawn from configuration alone.

**F-A23-04 · must · Qualify the recovery rows once, and fix the remaining closed list.** Core §12.7's “Survives” and “Lost” cells read as facts even when the underlying evidence can be stale. Core §14.2, D4 §14.3 and Profile 0.60 §2 still assert recovery to the named cut. A19's common definition identifies the copy but does not qualify those promises. D4 R-10 lists only archive and none.

- In core §12.7 replace the amended introduction to the table with “The instance states its protection from its enabled methods. Archive rows are estimates under D4 §14.5. Show the last successful publication separately. If an off-machine archive counts, the estimate gives its cut. Restore still verifies the chosen file.” In “Triggers”, replace the sentence beginning “The schedule is an attempt cadence” with “The schedule is an attempt cadence. The protection statement below gives the estimate for machine loss.”
- In the Recovery rows of core §14.2 and Profile 0.60 §2 replace the archives-only sentence with “With archives only, report the machine-loss estimate, absence of a verified off-machine archive, or uncertainty under §12.7.” In D4 §14.3's archives-only row use “Machine-loss estimate, absence of a verified off-machine archive, or uncertainty under §14.5” in the durability column and replace “A restore from that archive (§14.4)” with “A restore from a file that passes §14.4”.
- In the D4 glossary replace the protection statement's definition with “What the instance knows about loss of this machine, including the dated archive estimate (§14.5)”. In D4 R-10 replace “the archive or `none` row instead (core 6.29 §12.7)” with “the applicable non-replica row instead (core §12.7, D4 §14.5)”.
- In core T178 replace the whole warning list with “It gives the four warnings of §12.7 under their stated conditions, without blocking work.” Keep the existing controls. In C-14.5-17 use “Protection statement under D4 §14.5, including both check times and ages, the kind of full check, the four warnings, and the single L0 warning line within budget.”

**F-A23-05 · must · Make the evidence choose the intended result.** BK-6 needs a valid timed starting state and one fault per branch. At 30 days the statement expires even if the reread has not happened. A retention check may accept a provider digest, so the current blanket corruption oracle can fail with the required retention implementation. BK-2 and C-14.5-23 still have to check publication separately.

Replace A23's BK-6 splice with:

> Use a controlled clock and separate branches from a proved publication with both checks current, no replica and no other off-machine copy. Remove the name and complete a listing that omits it. Require “no verified off-machine archive”. Separately withhold the listing response past two minutes and require “protection could not be checked”. Keep past success in both. Verify both times on a positive result and one matching L0 warning within budget in each warned branch. With a recent listing but an expired full check, and before the first usable listing after restart, require unknown. Cover suspension past expiry and a restore that preserves publication proof but has only pre-restore checks. On separate runs change the listing, and corrupt bytes without changing the listing. For the latter, observe that only the listing time advances, the copy ceases to count at expiry, and a completed full read rejects it. Replace the name between verification and its binding listing and require no new full-check credit. Try an older corrupt copy beside a sound newer one, and an independently checked copy beside a stalled target. Require the sound checked copy to count. For the retention control use a target that requires reading the bytes, with the corrupt copy required as a successor. Require the predecessor to stay. Mutants: a listing renews the full check, an expired or failed answer counts as absence, or a full read of different bytes renews protection.

In BK-2 and C-14.5-23, replace the sentence beginning “After restart accept completion” with “After restart accept completion once all required evidence is durable. Count a copy only when it meets §14.5's protection-statement rule.” Keep A14's BK-6 disable branch. The open drafts 11, 21 and 22 have no competing replacement for these anchors.

**F-A23-06 · must · Bound the work and state what happens on expiry.** A single listing can involve an arbitrarily large directory and a local adapter can compute a hash by reading the file. A hung listing or read must leave an unknown result without holding other targets or the start page. The current code uses a six-second worker window and a two-minute evidence age. It can repeat listings, verify by provider digest or stream, and skip checks behind a long backup in the same maintenance loop.

Replace the “Only the newest” sentences under the rule with:

> Check in the background. Aim for one listing per target per minute. Use bounded work and waiting for listings and full reads. The listing uses metadata the target can supply without a full file read. An incomplete result earns no credit for facts it did not establish. A slow target or a failed copy cannot discard valid evidence for other copies or prevent other targets from being checked. On each target work from the newest eligible publication toward older candidates as needed. An older copy counts only on its own checks. The statement waits for no target operation. If checks fall behind, apply the age limits.

Replace “Read in F89 …” under “What the code does” with “Read in F90, without running it. The background worker shares a six-second transfer window across targets. The statement ages out at two minutes. Implement the separate listing and full-check evidence above.”

**F-A23-07 · must · Owner page and reason.** A local directory can show the same size, times and file ID through disk damage. Over rclone, a digest may describe the upload or a stale listing. With no digest, a same-size change may leave every visible fact unchanged. A stale answer can extend the error beyond two minutes after the actual loss. Even a read only checks the bytes the store serves. A daily attempt is neither a daily verified replacement nor a check on its predecessor.

Replace “For you”, through “The code must still change”, with:

> Shall the start page estimate what you could lose if this machine fails, using a file list obtained within two minutes and a full check within 30 days? A new backup may be checked using the storage service's fingerprint. Later full checks read the file and may require a large download. The detailed backup status gives the two times and says how the file was checked. A file can disappear or be damaged while those checks still look good, especially if a storage service keeps returning an old list. Successful daily backups usually replace the file first. Missed backups, slow storage or time asleep can leave the estimate unknown. The checks before removing old backups, updating or restoring still apply. The proposed times have not been measured. No or blank keeps the existing rule, which still needs a way to finish the start page on time.

Replace “Why” with “A19 requires evidence for each statement. A direct storage check can exceed the start-page budget (D4 §11.3 and BK-6).” Replace the first limit with “A provider may charge for a full read. A listed digest may describe what it received and need not reflect the bytes it would serve now.”

## Limits and scope

**F-A23-08 · limit · Choice of 30 days.** A shorter period reduces how long a lingering copy can count without a fresh full check, and increases download cost. The cost depends on file size, provider and whether scheduled publications actually succeed. Nothing here justifies a different number. Use the owner question in F-A23-07. Retry policy, timeouts, concurrency and where to store check records are implementation choices within the bounds above.

**F-A23-09 · limit · Existing text and code gaps.** Core §13 already separates history from current protection through A19. Its broad wording and the historic R-22 wording are F-A19-63. Restore kits, restore readiness and deletion exits have their own rules. Publication-result sealing remains F-B33-01. F90's manifest omits archive-mode unknown protection, and its status can still show that state.

## What I examined and what I did not

I checked the subject and the hashes of its four named inputs, and checked Profile 0.60 against its ratification record. I read the affected ratified text, nearby accepted edits and open drafts for overlap. Core 6.34 came from the parent checkout at the bound hash. I counted the old fragments literally. I inspected F90's worker, target verification, status, L0 and manifest paths. The material tool findings are above. No agent was launched.

This report prepares owner gate evidence. I read the reported P51R timing and fault results as prior evidence. I produced and ran no realized product result. I did not inspect the raw P51R runs, measure provider behavior, exercise restore, retention or suspend, qualify latency or egress, or review the full F90 implementation. The scope is one proposed text, draft 1, compared with the ratified A19 baseline and adjacent authority. Fault cases are paper checks. No revised text or implementation variant was tested or selected.

No consequential judgment relies on D1 or D2. I searched the applicable backup and recovery text and P51R for the recorded protection and timing tension and found F-RP51-01. I made no D1/D2 tension search or claim of coverage of their records.

Subject SHA-256 `c08f674e74c89b550693212f1e83b26211cd20c0164a27ecf675964a133cd8b4`
