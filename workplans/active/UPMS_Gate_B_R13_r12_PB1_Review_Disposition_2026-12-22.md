# UPMS Gate B R13 r12 · PB1 · disposition of the Claude review

22 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `a7e889b`. **Review:** `UPMS_Gate_B_R13_r12_PB1_Claude_Review_2026-12-22.md`, NO-PASS, F-PB1-01 to -06. All six are accepted.

| Finding | Disposition |
|---|---|
| F-PB1-01, socket and lock length | **Repair.** r12 §11.3 and T12 give 107 encoded bytes as the bound of the full socket name, and only say that the lock name "is checked". The 107-byte cap on the lock name was an error in the integrator's brief. The lock name is an ordinary file name. D4 bounds it at 1,023 encoded bytes, PostgreSQL 16's `MAXPGPATH` less the terminator. The Serious Challenge in the PB1 report is withdrawn, and nothing goes to the owner. |
| F-PB1-02, deleted WAL still open | **Repair in this round.** r12 §5: such files are found through the cluster processes' open descriptors, each inode counted once, and a sample that cannot read them holds. |
| F-PB1-03, initializers in the fixture | **Repair.** See the reading below. |
| F-PB1-04, guards without a witness | **Repair.** Each group in the review's table gets a case that fails when the guard is removed. |
| F-PB1-05, T6 | **T6 is partly met.** The per-scope fit before each writer (r12 §9.4) belongs to the writer admission of PB2 and is assigned to it by name. |
| F-PB1-06, query cancel | **Repair.** The peer is checked before the cancel connection; a failed check skips the cancel and keeps the hold. |

## Reading: what the initializer hold covers

r12 §§11.1 and 20 say that `anchor-init` and `verify-init` *stay* held under SC-R5-INIT. They carry a hold and make no new one.

- The hold's text (`UPMS_Gate_B_B3_Glue_Amendment_Draft_r8_2026-12-20.md`, SC-R5-INIT) describes the fixture running both initializers, with their refusals and the stopped readback.
- The owner's package ratification says "D2's installed initializer path stays held until installed qualification".
- r12 §11.1 asks for proof of the first file access of the programs that `initdb` starts. Only a run can give that proof.

So the installed path stays held, and the test fixture may run both initializers, as it did at `2858618`. A fixture run is no installed qualification and lifts no hold. The integrator's brief listed the two names among the holds without this distinction.
