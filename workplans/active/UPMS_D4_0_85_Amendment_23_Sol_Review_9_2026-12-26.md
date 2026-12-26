# Amendment 23 draft 9 · Review 9 · 26 December 2026

1. **Partly repaired.** F-A23-63 and -64 are repaired. BK-6 now has the serial-check controls, separate copy and place assertions, and a proved publication with missing digest evidence. One recovery assertion still conflicts with the read scheduler (-65). The owner page now dates both starts and correctly describes the findings that still apply and the replica's warning switch (-67). Its short eligibility test and description of passing checks can still give the owner the wrong answer.
2. **Yes, within the archive estimate and its two warnings.** A19 and core §12.7 allow a sync-client folder to be shown as declared, never as verified off-machine protection. D4 §14.5 also requires local verification and shows the target's past success and latest attempt. Narrow the page's wording to the off-machine claim.
3. **Yes, outside the identified edits.** The diff is confined to the title, owner page, last sentence of “Doubt”, retry wording in “Work”, six BK-6 passages, the change map and the restart limit. The rest of the replacement text is identical to draft 8. The retry edit makes the rule explicit for repeated bad reads as well as failed reads.

**NO-PASS for owner ratification under SSDP 7.2.1.**

## SERIOUS CHALLENGE · D3 and D4

**F-RP51-01 still applies under A19.** A19 requires presence and identity evidence for each protection statement. P51R reports 1.25–1.31 s for the check on a local-backed remote fixture. The whole L0 assembly has 200 ms under D4 §§11.1, 11.3 and core §14.2. Dated background checks address this conflict in the proposed text. That answer still needs implementation and evidence.

## Musts

**F-A23-70 · must · State which copies enter the warning decision.** “It is at a place you still use” can mean the file is known to be there. An unreachable file with a proved off-machine publication, no recorded exit and the same configured target is still eligible. If it is the only eligible copy and the replica is disabled, expiry gives “Protection could not be checked” unless a bad finding still applies. A declared sync folder can still have a locally verified backup and recorded attempts.

On “For you”, replace “A backup counts only if” and its three bullets with:

> The estimate and the two archive warnings consider backups the program can prove it saved away from this computer. The original storage place must still be configured, and there must be no record that the copy was retired. These are the eligible backups.

In the warning bullets, replace “at least one backup that counts” with “at least one eligible backup”, and “no backup counts” with “there is no eligible backup”. Replace the synced-folder sentence with:

> For off-machine protection, a folder you say is synced appears as a copy you declared.

**F-A23-71 · must · Say when earlier passes stop counting.** The page says it uses the newest backup that passed two checks. Both passes can still be within their age limits when a later omission puts the copy in doubt. One fresh listing then leaves it in doubt. The price paragraph says repeat checks “can be needed”, which leaves the selection rule unclear. The file-list bullet also omits that the listing must be complete. A partial answer containing the right name and size does not earn credit.

On “For you”, replace the paragraph starting “Of these” and the two check bullets with:

> The archive estimate uses the newest eligible backup with two usable checks and shows when each began. When the program records a reason to doubt that backup, both checks must start again after that record before the backup can supply the estimate.
> - **Contents:** started at most 30 days before the status is shown. When a backup is saved, a matching fingerprint from the storage service for the saved file can supply this check.
> - **File list:** started at most two minutes before the status is shown. The complete list must show the expected name and size. Any fingerprint it supplies for comparison must agree.

**F-A23-72 · must · Keep BK-6's recovery assertion consistent with the work rule.** The revised common instruction requires a still-eligible copy in doubt to regain credit. In the first “Several archives” run, the older copy is bad and the newest copy on the same target keeps protecting. “Work” withholds a full read of the older copy in that state. The required last sample can therefore wait forever on a correct scheduler.

In BK-6, replace the three sentences from “In each doubt test” through “credit at the last” with:

> In the first “Several archives” run, stop after the separate assertions for the two copies while the newest still protects. In every other doubt test with a copy still eligible, arrange that no newer archive on its target protects now before retrying. Enter the new checks after the latest doubt. Sample before retry, after only one new good check, and after both new good checks are recorded and usable. Require no credit at the first two samples and credit at the last.

## Limits

**F-A23-73 · limit · Existing boundaries.** The restart limit now correctly requires repeating each check whose age cannot be established. F-A19-63 (core §13 and D4 R-22), F-B33-01 (sealed results), F-A23-09 (manifest), D-172 in profile §3.5 (unseen repointing), and F-A23-20 (archive warnings suppressed by an ineffective enabled replica) remain open. Stale provider answers and the unmeasured ages, sizes and costs remain disclosed. The F98 source still shares a target observation and can treat a missing-folder-shaped error as an empty listing (`src/upms/backup.py`). The draft discloses that the code is provisional.

## What I examined and what I did not

I checked both draft hashes, the diff, review 8, the whole owner page, D4 §14.5 and BK-6, and the reached clauses in D4, evidence, core and profile. All five input hashes match. I checked D-230 against A19, the related edits in A14, A15, A17 and A20, and the passages reached in open A11, A21 and A22. I used the local source copy of the SSDP software-design skill. All material findings from the reads, hash checks and diff appear above. No agents ran. Codex performed the review. The exact runtime model variant was unavailable for verification.

This report is owner gate evidence. I reviewed P51R's reported synthetic timing for the conflict and read the relevant F98 listing and status paths. I produced and ran no product results or tests. I did not examine raw timing logs, production providers, real replicas, restore runs, power-loss recovery, actual costs, or unrelated parts of the amendment and F98.

I compared two A23 text variants: draft 8 (`d2b5e1ff3e90adfeae49c231f20b86b7136b71103d66be4cc022dccf6698b684`) and its successor draft 9 after review 8. I judged draft 9 against the ratified baseline for truthful owner statements, safe protection credit and runnable evidence. I read one source snapshot. I changed no subject and selected no variant or setting using measured results.

No consequential judgment relies on D1 or D2. I screened D1 1.22 and D2 1.18 for backup, restore and timing terms and checked the D-65 restore lineage in `history/SEMANTIC_EVOLUTION.md`. D1's disclosure of restore gaps and D2's retrieval timing scope present no applicable tension. Live pilot records and external issue records were outside reach.

**Subject SHA-256** `9232023dae9913369c6f88151b7e837f6aef1a66fbed712a367bfa806c2ffa83`
