# Amendment 23 draft 12 · Sol review 12 · 26 December 2026

1. **F-A23-74 to -77.** The requested wording is in the right places. F-A23-74 is repaired in D4 and BK-6. F-A23-75 fixes the D4 age rule and adds the requested BK-6 cases. Those cases still leave a material hole in the restart check (F-A23-79). F-A23-76 is repaired on the owner page, in the change map and under “Limits.” F-A23-77 is correctly carried as trial code work.
2. **Rest of draft 11.** Yes. The full diff shows only those repairs, the draft number and the new change-map entry. The other operative text and evidence are unchanged.
3. **Owner page by itself.** Yes. It explains why earlier credit can survive a cut-off listing, even for a missing file, and how a wrong clock after reboot can shift expiry either way. It tells the owner what switching on a replica does to the warnings, keeps declarations separate and makes clear that a yes still requires a program change. I found no sentence likely to lead the owner to the wrong decision.

**NO-PASS for owner ratification under SSDP 7.2.1.** F-A23-79 is the sole must.

## SERIOUS CHALLENGE · D3 and D4

**F-RP51-01 · carried limit against accepted Amendment 19.** D-230 requires proof for each protection statement. The P51 review reports 1.25–1.31 s and an empty start page in three calls with a tiny archive on a local-backed remote fixture. D4 §§11.1 and 11.3 bind the warning to the 200 ms whole-page budget. Draft 12 gives the owner a choice to use dated checks assembled without storage calls. The challenge stays open pending the text decision. The speed of the eventual implementation needs its own evidence.

## Must

**F-A23-79 · evidence BK-6, “Clock” · Require the first-start age to survive a service restart while it still gives credit.** The new clock test restarts the service only after the listing has expired and expects C. A program that keeps previous-boot looks at the first start but drops them at the next service start in that boot passes that check. It can also pass the clean restart case in “Open looks” using checks entered in the current boot. This violates D4 §14.5 and can cause a false warning and another full read. BK-6 also tests a first-start clock behind the entry date, but can pass code that credits an old look when a missing first-start clock becomes available later.

Append to BK-6 “Clock,” before “Bad results”:

> In a separate correct-clock listing run, while the listing still counts, move the wall clock forward so it would appear expired. Restart only the service, with no new look. Require the same dates and credit before and after that restart, credit at five minutes measured on the first-start basis, and C just after it. Keep the Read usable throughout. In separate runs for Read and Listed, withhold the wall time at the first service start. Make it available later with a value at which the tested fact would otherwise count. Require C before and after a service restart in that boot, with the other fact usable and no new look.

## Limits

- **F-A23-77, carried.** P51T still uses 120 seconds for a listing and rejects dates from a previous boot. Its open-listing test expects doubt. Draft 12’s “Code” bullet correctly calls for revising those tests and leaves the trial findings open.
- **F-A23-78, carried.** An enabled but ineffective replica can still suppress the archive warnings (F-A23-20, core §12.7). An unseen target repointing remains open (D-172, profile §3.5). A stale list or matching size can still miss bad bytes, and the five-minute limit lacks production measurements. A19 retention still needs its own checks.

## Scope and evidence

I read the full owner page and proposed BK-6, compared all of drafts 11 and 12, and checked the reached D4, evidence and core passages against A19. The five hashes in draft 12’s input table match. D-230 binds A19 draft 8. Amendment 14’s separate BK-6 disable edit survives. I checked the reached restore passages of open Amendment 11. I found no text for open Amendments 21 and 22 in the available workplans or scratch files. The comparison with them is limited to the brief and draft 12’s account. The local SSDP software-design and implementation skills informed the review.

This report is evidence for the owner’s text decision. Material findings from the file comparison and source reads are above. No agents ran. I read reported P51 timing and P51T fault results, and checked the reached P51T age and restart code and test assertions. I produced no product results and ran no product tests. The review covers whether the changed rules, their evidence and the owner’s page agree. It excludes a new review of unchanged clauses, replay of raw runs and live provider, timing, sleep, reboot, upgrade, restore, retention or replica qualification.

I compared two Amendment 23 text variants, draft 11 and its direct successor draft 12. I judged the successor by whether the four repairs landed and whether the changed rules and their evidence agree. A19 draft 8 supplied the accepted baseline, and F100 with P51T was the one product snapshot inspected. I made no edits to variants and used no new measurements to select one.

No consequential judgment relies on accepted D1 or D2 authority. The findings turn on D3, D4 and BK-6, so no D1/D2 tension search was needed.

## Input identity

- Draft 11 SHA-256 `e4809c919b09d5ffa560d90399db4825edced7917314c17b663aaf7af7baa524`
- Sol review 11 SHA-256 `14cc80e319d6281792da3418d0de82b53e13822fc2b279f2d32ca1e194f84d79`
- D-226 through D-231 owner record SHA-256 `81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d`
- P51 Claude review SHA-256 `402c6aa89330d4099b2c0a58741f4e5f9973b489030855c84f213a50339cd131`
- P51T Claude review SHA-256 `5bf30593e7da8fc785d1e89d1a978c61d7ad7f08c318c265df7f0d169c6fbb94`

**Subject** `UPMS_D4_0_85_Amendment_23_Draft_12_2026-12-26.md`  
**SHA-256** `a7ec53f4d3e2c25bec3b259be6947b4208626f4a03ca45cc68bbb191a53da676`
