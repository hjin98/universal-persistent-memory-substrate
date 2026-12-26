# Amendment 23 draft 11 · Sol review 11 · 26 December 2026

1. **Needs repair.** Giving up a listing without a result can safely leave the previous dates in place. A listing that already returned a definite fault needs a clear rule when recording fails while the service is still running. Entry order still decides which recorded checks count. After restart, recorded doubt and its order survive, open reads are settled, and deliveries from the previous start are discarded. BK-6 needs to exercise the changed boundary. See F-A23-74 and F-A23-76.
2. **Text agrees on five minutes.** The owner page and D4 agree. BK-6 checks the limit by reference. The P51T code and one boundary test still use 120 seconds. See F-A23-77.
3. **Needs repair.** The rule must specify how the wall-clock estimate carries through the new boot, including later service restarts. BK-6 needs expiry controls, and the owner page needs to name the price of the new clock rule. See F-A23-75 and F-A23-76.
4. **The other operative rules match draft 10.** The owner page still needs the two disclosures in F-A23-76. The checks required for publication, retention, upgrade, restore and deletion are preserved.

**NO-PASS for owner ratification under SSDP 7.2.1.**

## SERIOUS CHALLENGE · D3 and D4

**F-RP51-01 · limit for this review, open against Amendment 19 in force.** D-230 requires presence and identity proof for each protection statement. P51 reported 1.25–1.31 s for a tiny archive on a local-backed remote fixture. D4 §11.1 allows 200 ms for the whole L0 assembly. Amendment 23 separates storage checks from status assembly and gives the owner a choice about the resulting loss of freshness. F-A23-74 to -76 must be resolved before that choice can close the challenge. The timing of the eventual implementation needs its own evidence.

## Musts

**F-A23-74 · must · D4 and evidence · A known listing fault can be lost during ordinary service.** Both dates are current. A complete listing omits the file. The first database write fails. The service stays up and closes the listing as given up when the database recovers. The next listing is good. “Listings” and “Doubt” allow reading “given up” as a second way to close this look, while “Results” classifies the omission as bad. Draft 10 would raise doubt on abandonment. Draft 11 lets the old dates keep credit under one reading, even without a stop. P51T's failed-close run used a sound file and shows where that decision would be made.

Replace the last sentence of D4 §14.5 “Listings and several archives” with:

> A listing given up before it yields a good or bad result is a failed look and raises no doubt. Once it yields a good or bad result, keep the result for recording while the service runs, including after a failed attempt to record it, subject to the discard rules under “Doubt.”

In “Doubt,” replace “A listing that a stop cut off needs no record” with:

> A listing cut off by a stop before its result was recorded raises no doubt and needs no closure record.

Add to BK-6 “Open looks” after the listing assertion:

> Run the stop once with no answer and once after a complete omission arrives but before it is recorded. After each restart, submit a late result from the old start, once matching and once omitting the file. Dates, doubt and credit stay as they were before the listing while their ages are usable. With the service kept running in a separate run, fail the first recording of a complete omission and then let recording succeed. Require doubt and N from that omission before releasing another listing.

**F-A23-75 · must · D4 and evidence · A pre-reboot check needs one age basis during the new boot.** The new rule gives the old check wall-clock age across a computer restart and bars rejuvenation while the computer runs. It leaves open when the wall age is taken and what a later service restart may reset. For example, a pre-reboot listing has aged six minutes during the new boot. The wall clock is then set back two minutes, still later than the entry date. A recalculation on service restart can give it credit at four minutes, although the computer has kept running. The future-date rule does not catch that. The new BK-6 case would also pass if every pre-reboot check with a non-future date got a fresh lifetime at boot.

Replace “Time asleep or stopped counts” through the first “within its age limit” in D4 §14.5 “Limits” with:

> Time asleep or stopped counts. In the same computer boot as entry, use elapsed time since entry. For a look from a previous boot, take its age from the wall clock at the first service start in this boot and add elapsed time since that start. Use that same basis after any service restart in this boot. If the wall time at that first start was unavailable or earlier than entry, the old look is unusable in this boot. A fact is also unusable whenever its date is ahead of the current wall clock or its age cannot be established within its limit.

Replace the added restart sentence in BK-6 “Clock” with:

> With no open look, no doubt and no refresh, restart the computer with a correct wall clock. In separate runs for Read and Listed, keep the other fact usable and require credit at the tested fact’s limit and C just after it. Separately put the tested fact’s date ahead of the wall clock at the first start and require it to be unusable even after the clock is corrected in that boot. In the correct-clock listing run, after expiry step the wall clock back so the listing would appear within five minutes and its date would still be in the past. Require C before and after a service restart in the same boot.

**F-A23-76 · must · Owner page and change map · Name when old credit can survive.** If a file remains absent after a stop, prior credit can survive the restart until a later check records the fault or a date expires. The change map says draft 10 only helped when the next listing misses the fault. Draft 10 also took credit away during that interval for a persistent fault. A cutoff with no answer can likewise leave credit. If doubt already stands, a good read after that doubt, an abandoned listing and then a good listing can end doubt in draft 11. Draft 10 required a new read after the abandonment. That follows the proposed rule. The owner page also gives the age limits without saying a wrong clock at reboot can make expired checks count.

In “For you,” append to “The price”:

> If a file-list check is cut off, the status can still count the backup using earlier checks while it waits for another result. Even a missing file can still count during that time. After a computer restart, the program uses the saved dates and the computer’s clock to age earlier checks. A wrong clock can let an old check count past its limit or make a check stop counting too soon.

In the change map, replace the last sentence of the first row’s “Why” cell and, in “Limits,” replace the bullet about a fault seen before the service stops with the same wording:

> Giving up a listing leaves prior credit and any recorded doubt as they were. After a stop before recording, credit can last until a later recorded fault or an age limit, even if the file is still missing or wrong. A fault that disappears before another check can go unreported.

Replace the first clock bullet in “Limits” with:

> The wall-clock estimate across a computer restart can be too young or too old if either the recorded entry date or the clock at the new start was wrong. Credit can outlast the stated elapsed limit or end early.

## Limits

**F-A23-77 · limit · P51T still tests the earlier rule.** `src/upms/archive_looks.py` uses 120 seconds and rejects checks from a previous boot. `tests/test_backup_p51t.py`, in `test_p51t_failed_looks_keep_good_dates_through_the_boundary`, expects credit at 120 seconds and C at 121. Its open-listing settlement test also expects doubt. The other reached 120-second uses concern read retry, read age setup or the shutdown archive, whose durations are separate. Replace the draft’s final “Code” bullet with:

> P51T implements the rule shared by drafts 9 and 10. For this draft, revise its listing boundary test to require credit at 300 seconds and C just after it, and revise its interrupted-listing and computer-restart tests to match BK-6. The trial review’s failed-close, journal growth, upgrade fixture and test coverage findings remain implementation work.

**F-A23-78 · limit · Existing backup boundaries.** The reached edits leave the named limits open, including the enabled but ineffective replica suppressing archive warnings (F-A23-20, core §12.7), and unseen target repointing (D-172, profile §3.5). A stale provider list or matching size can still miss bad bytes. Retention continues to require its own checks under A19. The five-minute default has no production measurement behind it.

## What I examined and what I did not

I read the whole draft and BK-6, compared the full draft 10 to draft 11 diff, and checked the reached text in D4, evidence, the core and profile. All five base hashes in draft 11 match. D-230 binds A19 draft 8. Amendment 14’s separate BK-6 disable edit and Amendment 15’s rules for use of protected material do not set the age of a backup status fact. I checked Amendment 11’s reached restore passages. I could not locate the texts of open Amendments 21 and 22 in the available workplans, so the check beside Amendment 22 is limited to draft 11’s account. The local SSDP software-design skill governed this review. Material findings from the tools are above. No agents ran. The reviewer model designation is from the brief.

This is evidence for the owner's text decision. I reviewed reported realized P51 and P51T results, the trial’s relevant source and test assertions, and the saved failed-close and start-page runs in `scratch/rp51t`. I produced no product results and ran no product tests. The scope excludes unchanged clauses beyond the edits, a full raw-log and mutation audit, real providers, production archive sizes, actual wall-clock drift, true sleep or reboot, and live upgrade, restore or replica qualification.

I compared two Amendment 23 text variants, draft 10 (`f898fe6bf349bfcd0be3c7b9c2c05e74aafc0b6289211c0b73ae185377288821`) and draft 11, its successor after the P51T trial. I judged the successor by whether its credit, evidence and owner disclosure agree at the changed boundaries. I read one product snapshot (F100 with P51T). No variant was edited, run or selected using new measurements.

No consequential judgment relies on D1 or D2. A backup, restore and recovery term search in D1 1.22, D2 1.18 and the D-65 history found the restore-gap disclosure and degraded retrieval service boundaries, with no tension bearing on this change. External issues and live pilot records were outside reach.

Other input hashes (SHA-256) follow. The five base file names and hashes are in the subject’s input table.

- `UPMS_D4_0_85_Amendment_23_Sol_Review_10_2026-12-26.md` `4b4f5203b6db665893ea2b7899883ff5dc06ed95548924136c6f6e61e8cd430d`
- `UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md` `81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d`
- `UPMS_Increment_16c_Boost_P51_Claude_Review_2026-12-26.md` `402c6aa89330d4099b2c0a58741f4e5f9973b489030855c84f213a50339cd131`
- `UPMS_Increment_16c_Boost_P51T_Claude_Review_2026-12-26.md` `5bf30593e7da8fc785d1e89d1a978c61d7ad7f08c318c265df7f0d169c6fbb94`
- `UPMS_Increment_16c_Boost_P51T_Report_2026-12-26.md` `08064d2e9facb78400ba79ce958da5337c4011c7d0c793d8d7aa72fefdc860a4`

**Subject SHA-256** `e4809c919b09d5ffa560d90399db4825edced7917314c17b663aaf7af7baa524`
