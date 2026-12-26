# Amendment 19 draft 7 · Sol review 6 · SSDP 7.2.1

**NO-PASS for owner ratification.**

1. **Repairs and departures.** The review 5 wording is present at all named replacement sites. Both paired-oracle edits and the Discovery pair match. “Published” is the right addition for Single, but the Dated rule still needs an explicit count. Naming mode `replica` is correct. The scope wording, split exception and §18 pointer are right. The removed crash, fifth-run, mixed-target and deletion-page wording is covered by its replacements. The copied §18 wording needs one correction. F-A19-59–60.
2. **Joined rules.** The publication decision, live protection, Discovery and upgrade selection can coexist. Step 3 still cleans a failed direct upload. Step 4 and R-22 keep earlier final names until publication and retain the new success when cleanup fails. The Dated count and §18 reason conflict with their governing rules. F-A19-59–60.
3. **Changed test rows.** T175 and the BK-2 healthy fifth, failed fifth, seeded crashes, interrupted decision, restore, A/B/C and mixed-target cases are reachable. T177 and BK-5 can show both successful and blocked removal. BK-6 can lose current protection while retaining its last success. U5 can exercise each refusal, the authorized exit and the unproved newer file on separate branches. C-14.5-23/-26 can use BK-2 for those cuts. The rows leave the new final-name check and the Dated shortfall untested. F-A19-59, -61 and -64.
4. **Owner vote.** Wait for the fixes below. The page explains the cost and the chance that deletion waits. It needs to say what an outage means for the update and what the present upgrade rule does. F-A19-62.

## SERIOUS CHALLENGE

**D3 copy policy, then D4 and evidence.** A target set to keep three can read the new rule as allowing removal of all three older usable files after the first proved publication. The shortlist can contain one copy and every member can pass its check. D-164 and core §12.7 promise the chosen number. State the minimum required before every removal. F-A19-59.

## Must

**F-A19-59 · must · Require the policy's full number of newer copies.** Suppose A, B and C were recorded current under earlier rules and each is still readable. Only the new D has publication proof. “All newer published copies required” can mean all available members of a list capped at three. That permits a correct-looking check of D alone followed by deletion of A, B and C. The existing fifth-run and retry checks start with enough publications and cannot distinguish this reading.

> In D4 §14.5 Copy policy, replace the first sentence with “For Single retain one copy after successful retention. For Dated retain the newest `keep_latest` copies after successful retention.” Replace the sentence starting “Before each removal” with “Before each removal under retention, take the newest proved publications for distinct final names on that target with no recorded exit, up to one for Single or `keep_latest` for Dated. Require the full number, require that each is newer than the copy to be removed, and re-establish the presence and verified identity of each. An unexpectedly missing, changed or unreachable name stays in this set until its authorized exit is recorded.” Keep the legacy-copy sentence and the retry and exit rules.
>
> In core §12.7 Copy policy, replace “the target keeps the latest N” with “after successful retention the target keeps the latest N. Under either policy, removal requires the full number of newer published names to be verified present under D4 §14.5.”
>
> In BK-2 after the Dated fifth-run case add “On a Dated target with `keep_latest` 3, seed three usable final copies previously recorded as current without publication proof. Publish one newer copy and require all three older names to stay. Publish two more newer copies and complete retention. Require the three proved newer copies to remain and each of the three older names to leave by its own recorded exit.”

**F-A19-60 · must · Preserve disk-reserve refusal at a named target.** The new §18 assigns `disk_reserve` only to the build. D-168 and Profile 0.60 §3.5 bind disk admission under I-31, which also checks individual copies before the target writes to local storage. The build can fit and A can publish, yet publication to B on the shared volume can fail the reserve check. That is a target refusal. BK-2's staging refusal is a different case.

> In §18 use “The build failed (`disk_reserve` or `incomplete`), or a named target could not admit, write or verify its copy (`disk_reserve` where the target's disk admission applies, `target_unavailable` or `verification_failed`). Existing target admission refusals keep their reasons. A build failure reaches no target publication. A target failure leaves that target's earlier copies intact and leaves other targets' successes in force (§14.5).”
>
> In BK-2 after the mixed-target case add “Separately let the build fit and publish to A. At B, which writes to local storage subject to the reserve, deny space at target admission. Require B's recorded `disk_reserve` failure, no write of the new copy at B, B's earlier copies kept and A's publication still in force. Keep the staging-reserve case separate.”

**F-A19-61 · must · Make the evidence distinguish temporary-name verification from final-name verification.** BK-2 corrupts an upload and cuts at a move, but a writer that checks only the temporary name can pass both. C-14.5-23 still says only “verify, move to a new name” while claiming coverage. Such a writer can credit publication of bytes the move failed to preserve.

> In C-14.5-23 replace “own names, verify, move to a new name” with “own names, verify the written bytes, and after a move verify the identity and bytes at the final name”. In BK-2 and C-14.5-23 add “On a moving target whose move response does not establish the final bytes, let temporary-file verification succeed and make the final name refer to different bytes before final verification. Require no publication credit for that name and preservation of the published predecessor.”

**F-A19-62 · must · Explain the choice in the owner's words.** The Yes paragraph says what happens if the backup “cannot be checked” but does not distinguish a failed check or outage from an exit already on record. The No paragraph compares only retention, even though the accepted Amendment 8 already checks a verified backup for the update. The owner needs both sides of that comparison.

> On “For you” replace the Yes paragraph with “**Yes (recommended).** Before updating, the program chooses the most recent saved state among backups it can prove were saved successfully. It leaves out files it has recorded as removed or as destroyed on your confirmation. It stops the update if there is no eligible backup, if no eligible copy of the chosen saved state can be reached, or if the chosen backup fails any check. It does not try an older saved state. A backup that lacks proof of success can still be usable for recovery. Before removing an older backup, the program checks that the number of newer backups required by your settings were saved successfully and are still there with the same data.”
>
> In “What it costs” replace the sentence about locations it cannot check with “While the program cannot check a location, it stops counting its files as current protection and still shows any past success it can prove.” Replace the sentence about the rules for deciding when text is gone with “An older backup holding deleted text still needs its own recorded removal or another valid reason to take it off the list.”
>
> Replace “No or blank” with “**No or blank.** Today's rules stay. Before updating, the program checks the most recent saved state among the backups it has verified. Before removing an older backup, it verifies the newer one and records it as current. Today's rule calls for no fresh check of the newer file at removal time.”

## Limits

**F-A19-63 · limit · Core §13 and R-22 still use broad historical wording.** Read the core failure row per target, with the last verified archive shown as history under the new last sentence. Read R-22's source column as the historical reason. The operative §12.7 and §14.5 text governs. For a direct reading, replace the core §13 behavior cell with “Keep earlier copies on the affected target and retry. Keep other targets' successes in force. Show past success separately from current protection under D4 §14.5. Commits continue (§12.7).” In R-22 the source cell can read “Core §12.7, Copy policy (F-D442-04).”

**F-A19-64 · limit · Fixture controls belong to the tester.** Fail the first removal before unlink for T175, then restore every required successor before retry. Inspect the BK-2 decision cut while it holds and let restart finish it when evidence permits. Use a restore where the missing proof cannot be reconstructed. Keep A reachable for the mixed-target check and use distinct provider types where D-170 applies. U5's exit branch needs an actual authorized exit, for example a listed copy with a truthful destruction attestation under §12.6. An outage alone is insufficient. The rest of the U5 checks stay in force.

**F-A19-65 · limit · Existing gaps.** F-B33-01 is a code gap. SC-P36R-01 (Amendment 8 §14.2 addition and U4), F-B29-01 (§14.4 step 3), F-B11-05 (restore donor scope), D-172's claim limits and review 5's staging and deletion boundaries remain. Amendment 14 draft 11 changes BK-6's disable anchor separately and keeps archive sealing. It remains a separate vote.

## Scope and identity

Static gate evidence for the owner. I verified the four declared base hashes, draft 5 and review 5's lineage hashes, the supplied diff and 25 unique anchors. I read the assembled clauses and evidence, checked the relevant ratification bindings through D-225, and checked Amendment 14 draft 11 for overlap and selected backup and attestation code for reachability. All material findings from those checks are above. No agents contributed.

No product results were produced, run or reviewed. The review covers written rules and paper fault sequences. It leaves actual durability, erasure, provider behavior, storage and time costs, field fixtures, Amendment 17 and full Gate B qualification unexamined.

Three ballot states compared: accepted current, its draft 5 amendment and the successor draft 7. I also checked one possible composition, draft 7 with pending Amendment 14 draft 11. Only the hash-bound draft 7 was judged for ratification, against the prior findings and governing rules. There were no candidate edits or result-driven variant selections. Reused Sol wording limits the independence of those particular repairs.

No consequential judgment depends on accepted D1 or D2. I searched the local D1 1.22 formulation, review and ratification pointers and semantic history for backup, restore and deletion tensions. D1's historical-view qualification for loss after restore still applies. I found no conflict there bearing on this vote. The D-208 package, branch history and external issue records were unavailable in this review.

Subject `UPMS_D4_0_85_Amendment_19_Draft_7_2026-12-25.md` · SHA-256 `2268a053b2cf0d8c7ef9a7cced6ef2fc0e0d7b721e360340f15d8abf6ae5bf7f`
