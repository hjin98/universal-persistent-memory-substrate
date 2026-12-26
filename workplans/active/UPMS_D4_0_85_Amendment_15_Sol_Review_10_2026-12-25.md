# Amendment 15 of D4 0.85 and evidence 1.89 · Sol review 10

1. **Six repairs in place. One remaining conflict.** F-A15-80 is in T180 and U8. F-A15-81 is in §15 and U9. F-A15-82 is in T180 and U10. F-A15-83 is in U3 and U5. F-A15-84 is in standalone and joined KMS-1, including the live-clock control for the joined outage run. F-A15-85 is on the owner page. The requested wording matches, with the stated KMS-1 connective and placement edits. The whole-text check exposes a conflict between U5 and U9.
2. **Hold the vote for one evidence repair.** U9 can fail a conforming archive path. I found no separate blocker in the clock rule, the owner page or the Amendment 21 join.

**Owner ratification verdict · NO-PASS.** SSDP 7.2.1, authority through D-225. D-223 question 4 still requires its companion texts and checks before use.

## SERIOUS CHALLENGE

**F-A15-88 · must · D4 evidence. U9 requires a clock state an exempt archive act may never reach.** U9 requires expiry for every authorized archive-key act and an ordinary protected use in the same operation. Core §14.2 starts the timer only at the first covered act. D4 §14.5 can package sealed rows and payloads without opening them, and §§14.4–14.5 permit archive validation before the owner proceeds with a restore. An exempt act can therefore run before any covered attempt exists, or on a path with no ordinary protected use. U5 correctly credits such a maintenance path. Satisfying U9 as written could require adding an artificial timer or an unnecessary opening to a valid path. This is a fault in the proposed evidence, including wording supplied by review 9.

In Text 4, U9, replace **What is done** with:

> Exercise each authorized archive-key act with the clock unreadable. Exercise it also with an expired attempt or input deadline wherever that state can reach the act. Where it cannot, show why and show that the act needs no live protected-content attempt. Where the same operation has a reachable ordinary protected use, exercise it separately with expired time, with the clock unreadable, and in time. Otherwise exercise those ordinary-use controls on a maintenance path that has one, using U5. For each archive key, attempt any reachable use outside its authorized archive job, or show that the service exposes no such path.

Replace **Required** with:

> The authorized archive-key act passes the time gate in every applicable case. The ordinary act is refused at its time gate when time has expired or the clock is unreadable, and passes the in-time control. No use outside the key's authorized job is allowed.

## Limits

**F-A15-89 · limit.** F-B33-01 remains open under accepted D4 §§6.2 and 15 and base KMS-1. Draft 10 preserves the new-barrier duty during outage and leaves its separate evidence pending. The conditional Amendment 14 join keeps W-66 and isolates the sealing outage from a clock refusal. The F-A12-04 and F-D3-14 mappings and execution also remain due for qualification.

**F-A15-90 · limit.** The diff and quote check confirmed the repairs. The tool verified 17 of 25 lineage hashes. This copy lacks Amendment 15 drafts 7 and 8 and their reviews, and the listed drafts of 16, 17, 19 and 20. The overlap claim for those absent files is unverified. Much of the repair text came from the prior Sol review, which limits independence on the wording itself.

## What I examined and did not examine

- I read the whole owner page, the resulting §15 against its retained clauses, T180 and every included U row. U4 and U6 are outside this ballot. I traced the Amendment 21 draft 2 join only. The §2.3 markers, ENC-1(c) and the common §15 item match. Joined KMS-1 keeps both runs and the corresponding C-15-10 claim. I traced Amendment 14 draft 11 only for the named outage cells and W-66. The findings above include the diff, text and hash checks. No agents were launched.
- **Realized results and evidence.** I checked the reported P2 71 s and 232 s worker passes only for what the page can claim about timing. Those passes supply no time from first covered use to admission. I also read the reported search witnesses below for the D1 coverage question. I ran no product tests, produced no product results and prepared no implementation gate evidence. I did not audit raw timing or search runs, code conformance, attended suspend, fault execution, complete boundary coverage, physical erasure or production qualification.
- **Variants.** One ballot candidate, Claude's draft 10 from draft 9 and Sol review 9. I compared the two document revisions for repair fidelity and traced four text readings for consistency: 15 alone, with 21, with 14, and with both. I checked that the named shared edits have the same reading in either order. I evaluated no edited candidate or new runtime variant and selected no run from the earlier reports.
- **D1/D2 tensions.** For the page's search promise I verified D1 1.22 F-45 and F-46 and D-209's F-46.3 reading against their owner hashes. I searched semantic history, W22, local review and ratification records, the P34/P34R records and Amendment 12 by clause, predecessor and finding ID. W22 records SC-16C8C-01 and Sol's F-080-01 on waiting spans as settled in the text by D-209, recorded by Claude. Sol's P34 F-B21-02 and Claude's P34R F-P34R-1 record distinct coverage defects for mixed and one-Han fragments. D-224 Text 1 and W-56 bind the coverage repair, with implementation closure outside this review. I found no recorded tension requiring a change to this page. Native issues and other branch histories were out of reach in this copy. The judgment uses no D2 result.

**Subject SHA-256** · `UPMS_D4_0_85_Amendment_15_Draft_10_2026-12-25.md` · `014e9637a2a9c4786caebf1e88ea9cd4dd9680d7ccaa824e5e33da11d9284187`
