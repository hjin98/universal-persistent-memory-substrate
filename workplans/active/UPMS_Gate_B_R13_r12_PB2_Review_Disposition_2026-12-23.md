# UPMS Gate B R13 r12 · PB2 · disposition of the Claude review

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `df227a7`. **Review:** `UPMS_Gate_B_R13_r12_PB2_Claude_Review_2026-12-23.md`, NO-PASS, F-PB2-01 to -08. All eight are accepted. F-PB1R1-01 is closed for its reported case and F-PB1R1-02 is closed.

The integrator checked F-PB2-01, -03 and -05 against the code by reading, and did not repeat the reviewer's runs.

| Finding | Disposition |
|---|---|
| F-PB2-01, data charged twice | **Repair.** The physical proof credits what each scope's own project view says is in use, blocks and inodes. Capacity r6 line 228: the demand is incremental, and only verified residents in their own line are credited. Other entries at the mount root get no credit. |
| F-PB2-02, writers without a fit | **Repair, after -01.** At each §B5 boundary and before each writer, for the data scope too. The demand is the scope's hard limits less its verified use. That is the bound r12 §5 names for a tree that writes directly. |
| F-PB2-03, holds outside the restore stream | **Repair.** One stop handler covers the whole anchor restore, from the first use of the running anchor to the end of the checks of the loaded cut. |
| F-PB2-04, four fault classes | **Repair.** Four distinct records as r2 §11 lists them, with r12 §5's attribution. No new incident type. |
| F-PB2-05, inventory of a running database | **Repair, by the reading below.** |
| F-PB2-06, guards without a test | **Repair.** All 21. |
| F-PB2-07, small exit window | **Repair in the same change.** |
| F-PB2-08, mounted size compared with itself | **Recorded limit** until the installed B-3 caller is written (O-8). It goes into the binding request by name. |

## Reading: how deep the inventory looks

The review offers two repairs for F-PB2-05: do not look below the first level, or count a vanished name as absent. Only the second fits the ratified text. r2's T8 row, which r12 carries, asks that a copy form "nested deeper" gives the wrong-root reason. So the walk stays complete.

- In the folders that a running cluster writes, an entry that is gone when it is looked up counts as absent, if its name is no copy form and no socket form. The name is checked first.
- An entry replaced between the look and the open is looked at again, a small fixed number of times. After that the inventory holds.
- Every other failure holds, as now. In the copy folders a vanished name still holds.

## Acceptance table

The review's classes are taken over: T6 and T14 lack behaviour; A5, A6, A9, A10, T5, T8 and T11 lack test evidence; T15 and the installed parts are held by r12 or by owner records. The fixture parts of T4, T10 and T13 are met.

All the missing test evidence is assigned to the next round, A9 and A10 included. So no row is put to the owner as open evidence only to save work.

## Next

Round 3 of part B does the above. After its review come one full run on the merged code and one request to the owner. That request names the recorded limits: T15, the installed parts, and F-PB2-08. Part B stays unbound until then, and every hold stays in force.
