# UPMS Gate B R13 scratch scope amendment r4 · Sol delta review

## SERIOUS CHALLENGES

**SC-B1-1 · Still open · R13 and B-3 D4.** The ratified direct-root route places scratch writers in project 0 when PREPARE requires a non-inheriting mount root. The scoped layout addresses that conflict in principle. Round A records the challenge as open. Closure still needs corrected text and owner ratification. Contract 0.42 can remain in force.

**F-SCR1-01 · Still open in text · Capacity owner.** The owner's one-cap choice stands. r4 correctly conditions physical containment on the separate admission fit. The WAL qualification text still assigns conflicting outcomes to some charges. See F-SCR4-01 and F-SCR4-02.

## Verdict

**NO-PASS** under SSDP 7.2.1. The amendment and its §5 capacity erratum need repairs before joint ratification.

- Subject `UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r4_2026-12-20.md` · SHA-256 `476503a3e3b6ed4ea54ebba31ad5fe71175e5edae24c3f76f13219916d69504d`.
- W commit `66012cd9c1202e81d5680aad484c6882dbd10f32`. W source reads used committed blobs.
- Delta baseline `UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r3_2026-12-20.md` · `3e658887b631dcb8daf5d85f37fe662ff9d0d585f41d5f9a72749a3f05f7e4aa`. Prior Sol review `UPMS_Gate_B_R13_Scratch_Scope_Amendment_r3_Sol_Review_2026-12-20.md` · `9a758cabbc56b643f5d0c35f689db1980b80199601a46179a501450efdfbe85a`.
- Authority `OWNER-DECISION-Q1-2026-12-20.md` · `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3`. Capacity r6 `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` · `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b`. Gate B ratification `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` · `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`. Adopted lines 228 and 232 are in `findings-r8.md` · `392a56ae0498987b589c18c4fc5cf1e35bfe143bf104f89e09c0dd040549060c`.

## r3 blocker closure

| Finding | Status | Basis |
|---|---|---|
| F-SCR3-01 | Partial | The 300 MiB transient between 280 MiB samples now fails during admitted work. The accounting basis is shared by samples and peaks. The Q8 replacement is explicit for the anchor and leaves capacity r6 line 197 and Gate C intact. Lines 228 and 232 govern the separate physical proof. Line 234 preserves the fence, drain, charged residue, stopped-state evidence and separate recovery authority. The stop-tail sampling rule and the verifier's ledger comparison remain open. |
| F-SCR3-02 | Closed | §§7–9 reserve privileged quota reads to authorized `setup` and `open`. Teardown and enrollment use the discriminating project view with exact root-only usage under exclusion. Scope observation permits pinned enumeration and bounded verified reads. Existing history reconciliation and the policy incident route retain their authority. The enrollment v2 check precedes `validate` and enrollment publication. T4–T8 require actual-caller witnesses. The pre-v2 owner replay conflict is separate. |
| F-SCR3-03 | Partial | §§10.1–10.2 require pins only for existing targets used by the operation. Diagnostic destinations stay regular files. §11.2a distinguishes directory steps from file leaves. The parser split works for the listed anchor and verifier rows. The source probe still has conflicting operands and the file mount check needs a lawful order. |

## Ratification blockers

### F-SCR4-01 · High · Capacity owner · §5 lines 124–136 and 148, T15

The stop rule allows 384 MiB and 512 inodes. The run-time rule says to sample at every boundary and fail qualification whenever a sample exceeds 288 MiB or 384 inodes. Consider a normal shutdown requested at 280 MiB. A sampled shutdown checkpoint at 300 MiB passes the stop-tail ceiling and fails the unqualified sample rule. Line 189 and the Q8 replacement settle the phase ceilings. The sampler rule still needs to apply them.

**Repair.** Apply the 288 MiB and 384-inode sample rule only in the admitted phase. Classify the crossing sample which triggers a hold as an admitted-phase failure. Apply the full limit to subsequent stop-tail samples and transients. Give T15 a passing sampled shutdown above the admitted ceiling and a failing stop above the full sub-budget.

### F-SCR4-02 · High · Capacity owner · §5 line 146, T15

The author's Q8 reading is correct. Capacity r6 Q6–Q8 refer to the archive comparison database, identified as the anchor in the Gate B ratification §1 D1. The image verifier follows capacity r6 lines 179–183. It has no three-quarter ceiling. Line 183's metadata ledger bounds the residual restore and read WAL term, with separately bounded fixed launch and stop charges. Line 181 adds the pre-existing pool, initialization and other fixed WAL, segment edges and namespace charges. It supplies the full 512 MiB and 2,048-inode guard.

The phrase “every WAL charge … at most the ledger's bound” compares the whole on-disk occupancy with an undefined ledger total. A 128 MiB pool plus 192 MiB of retained residual WAL already totals 320 MiB before edge charges. Both terms fit line 181. Comparing that occupancy with line 183's 256 MiB residual ceiling would fail it.

**Repair.** Require each ledger term to fit its own bound. Compare every sampled or transient total with the verified occupancy envelope made from those terms under line 181, capped at 512 MiB and 2,048 inodes. Include any initializer's pre-postmaster peak and count surviving pool files once, as line 181 requires. Keep the closed schedule, per-operation proof and fixed stop charges. Have the verifier successor derive its sampling and stop threshold from that envelope.

### F-SCR4-03 · High · B-0d and B-3 D4 · §§9.4, 11.1, 11.2a and T11

The `source-config` row still requires `hba_file` while the new probe rule forbids it and permits the probe before sockets exist. `gateb_b3_helper.py` lines 49–52 and 239–243 send `source-config` through the same `-C data_directory` branch as the other probes. `gateb_b3_workload.py` lines 365–380 separates their argv. Its final `recheck` at lines 414–420 currently calls `_socket()` for any `postgres` invocation. The successor must preserve the parser split through that recheck too.

The leaf rule also puts mount ID verification before the open. The listed `fstatat` provides device and inode. §9.4 obtains mount ID from the opened descriptor's `fdinfo`.

**Repair.** Give `source-config` its own parser row using `live` and the parser-only operands. Rebind the final checks to distinguish the parser from the postmaster. Test each probe without socket or HBA dependencies. For each regular leaf, do the no-follow type and metadata check, open with the specified flags, then compare the opened identity and mount ID before birth. Make this use of the file-open flags explicit in §9.4.

### F-SCR4-04 · High · Owner tool and R13 D4 · §§6.2, 9.3 and 18

This is a carried defect in F-SCR2-01. The r3 review closed it too early. The S4 and S5 replay rows refer to §9.3 for scope verification. Section 9.3 holds scope pins when v2 is absent. S6 is the step that first publishes v2. At a clean cut after durable S4, a literal reader holds forever on the missing record that replay is meant to publish. The alternative reading permits replay from private rows. Ratification must choose the latter explicitly.

**Repair.** At S4 and S5, bind authorized `setup` and `open` to held descriptors, exact private rows, §9.5 identity checks and the §7.1 privileged empty-scope proof. Apply v2 equality at S6 and the v2 reader gate to readiness-bound consumers. Exercise a positive S4 and S5 replay with no v2 and require `status` to leave both prefixes unpublished. In §18 limit the crash consequence to a present generation lacking verified durable S4 rows. Preserve the close-first rule, current-boot `abandoned-open` on verified absence and later-boot `restart` on verified absence.

## Delta and bindings

The diff confines normative edits to the three repair areas and the Q4 disclosure. It also refreshes input rows, source locators, the change map and author provenance. The fixed scope map, root deduction, special-inode adoption hold, archive descriptor join and closed line 115 path are carried. F-SCR4-04 is present in r3 and r4.

All 25 r1, 12 r2, 14 r3 and 18 explicit r4 digest entries match their originals. Exactly three carried committed files change at `66012cd`. The new hashes for `ops-draft/upms-luks.sh`, `src/upms/gateb_storage.py` and `workplans/README.md` all match. So does the new `gateb_b3_capacity.py` row. The two-line shift holds for the cited post-preflight locations. The preflight is 981–1012. History reconciliation is still 579–580 and 691–722. Readiness and enrollment references land on the stated effects. The checker citation starts at 1978. Its full body ends at 2057, beyond the cited 2021. Both call sites are correct at 1876 and 2077. The teardown removal list is at 2103.

## Owner readiness

- **Q1 and Q2.** Carry the owner's single anchor cap and the closed residue route. Keep line 115 in the physical budget. Ratify the amendment and erratum together after repair.
- **Q3.** Ready as an owner choice. Recommend the scratch-only hold on unplaced writers, including lines 112–113. Keep those budgets charged.
- **Q4.** Ready as a budget and writer choice. Recommend 60 MiB and 1,000 inodes for sockets and 4 MiB and 24 inodes for the sink. The sink admits no temp writer. Binding Q4 in the amendment still needs the corrected launch rule.
- **Fail-closed consequences.** A surviving socket or other special inode blocks adoption until a lawful exit. A present incomplete provisioning prefix without verified durable S4 rows holds. Later-boot restart requires verified absence. The other authorized classification paths remain as stated in F-SCR4-04.

## D4 implementation and qualification

The committed sampler at `gateb_b3_capacity.py` lines 93–127 reads directly under the scratch mount and counts allocated blocks of named segments and temporaries. The successor must use the scoped pin and full charge basis, including directories, inodes and still-charged unlinked WAL. D4 owes the transient observer, through-stop evidence, physical and project fit, scoped caller and manifest rebindings, and the existing fixture, kernel and durability witnesses. Keep installed setup/open, SC-R5-INIT, verifier restore and positive READER held under their respective conditions.

## Review envelope

Material findings are the carried challenges and F-SCR4-01 through F-SCR4-04. Workspace tools checked hashes, the delta, committed caller paths and authority. No agents were launched. A changed qualification outcome, contradictory admission rule or unreachable recovery path counted as material.

This is evidence for the owner's text decision. The review examined the pinned texts, their arithmetic, committed code and the provenance of prior fixture and formatting claims. It produced and ran no realized product results. It did not inspect raw fixture runs, retest B1 or round A, inspect installed state, measure PostgreSQL or ext4, execute crash cuts or qualify Gate C. No operational gate evidence was prepared.

Two text snapshots were compared in the Claude r3 → r4 lineage. r4 was the sole review subject. r3 and its review supplied the closure baseline. Earlier drafts supplied inherited rows. The criteria were authority, realizability and invariant preservation. No replacement text or analysis, code, workload or parameter variant was selected from observed results.
