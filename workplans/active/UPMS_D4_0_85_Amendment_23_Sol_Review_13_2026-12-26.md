# Amendment 23 draft 13 · Sol review 13 · 26 December 2026

1. **F-A23-79 is repaired in the right place.** BK-6 “Clock” contains the requested wording verbatim, before “Bad results.” With the wall clock stepped forward, a still-current pre-reboot listing must keep its dates and credit across a restart of the service alone. It counts through five minutes on the first-start basis and expires just after. Separate runs for Read and Listed require C before and after the service restart when the first-start wall time was missing, even after wall time becomes available.
2. **Yes, the rest matches draft 12.** The full comparison found only the BK-6 insertion, the title number and the change-map note. The owner page is byte-for-byte identical. It discloses that a missing file can still count after an interrupted listing and that a wrong clock at reboot can shift expiry either way. The owner has the information needed for this decision.

**PASS for owner ratification under SSDP 7.2.1.**

## SERIOUS CHALLENGE · D3 and D4

**F-RP51-01 · carried limit against Amendment 19.** D-230 requires proof for each protection statement. The P51 review reports 1.25–1.31 s and an empty start page in all three calls with a tiny archive on a local-backed remote fixture. D4 §§11.1 and 11.3 allow 200 ms for the whole start page. Draft 13 puts dated checks to the owner for decision. The challenge stays open until that decision, and the eventual implementation still needs timing evidence.

## Findings

**Musts.** None. The file comparison and source reads yielded the findings reported here. No agents ran.

**F-A23-80 · limit · BK-6, “Clock.”** The missing-clock case needs the untested fact to be usable. If both facts are from before reboot, a missing first-start wall time makes both unusable and C alone cannot show which fact failed. The existing requirement to keep the other fact usable rules that setup out. A tester can record that fact in the new boot before sampling. To make the setup explicit, replace the last three sentences of “Clock” with:

> In separate runs for Read and Listed, enter the tested look before reboot and withhold the wall time at the first service start. Make wall time available while the tested fact would otherwise count. Record a good look of the other kind in this boot and keep it usable. With no further looks, require C before and after restarting only the service.

**F-A23-77 · carried limit.** The trial in `src/upms/archive_looks.py` still uses a two-minute listing limit and rejects checks from earlier boots. Draft 13’s “Code” bullet carries the test and implementation work forward.

**F-A23-78 · carried limit.** An enabled but ineffective replica can still suppress both archive warnings (F-A23-20, core §12.7). Unseen target repointing remains open (D-172, profile §3.5). A stale list can miss a replacement of the same size, the age limits lack production measurements, and retention still needs its own A19 checks.

## Scope and evidence

I read the whole owner page, the proposed BK-6 and the reached D4 and evidence passages. The five input hashes match the draft’s table. D-230 binds Amendment 19 draft 8, and Amendment 14’s separate BK-6 disable edit survives. I did not reopen the unchanged rules or review the open Amendments 11, 21 and 22 anew. The new clock cases leave their text untouched.

This report is evidence for the owner’s text decision. I reviewed the reported P51 start-page times, reached P51T findings and trial source for age and restart, and the changed BK-6 cases. I ran no product tests and produced no product results. The review excludes raw-run replay, production timing and cost, live providers, real sleep or reboot, and upgrade, restore, retention and replica qualification.

I compared two text variants, draft 12 (`a7ec53f4d3e2c25bec3b259be6947b4208626f4a03ca45cc68bbb191a53da676`) and its direct successor draft 13. I judged the successor on whether the repair matches review 12, whether the new cases exercise the D4 clock rule and whether the rest matches. Amendment 19 draft 8 supplied the accepted baseline. F100 with P51T was the single code snapshot consulted. I made no variant edits and used no new product measurements.

No consequential judgment relies on D1 or D2 authority. The findings rest on the D3 and D4 protection rules and BK-6, so I did not search D1 or D2 for tensions.

**Subject** `UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md`  
**SHA-256** `bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763`
