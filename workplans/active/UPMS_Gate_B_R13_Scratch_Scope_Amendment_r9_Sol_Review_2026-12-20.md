# UPMS Gate B R13 scratch scope amendment r9 · Sol delta review

## SERIOUS CHALLENGES

**SC-B1-1 remains open · R13 and B-3 D4.** The scope layout addresses the allocation-root conflict on paper. The amendment still lacks a complete admission boundary and an exact readiness retry rule. D2 r2 §B7.4 and D3 contract 0.42 can remain in force.

## Verdict

**NO-PASS under SSDP 7.2.1.** Keep the forward S5 journal. Repair the consumer boundary, the S6–S7 classifier and the acceptance cases before joint ratification.

| Input | Verified binding |
|---|---|
| Scratch draft r9 | `917be0630364f0cdcc7b666a19b06c792bba1691a97359cad480815b7f3c4e31` |
| Scratch draft r8 | `297bfa3974212de15de88124bd2b50f141ff8504e95a594d84e723749efa79af` |
| Sol r8 review | `98efa744697143c405ebc5e91980ab80702628d695e7564b422d7f4e666b6ab3` |
| Owner Q1 decision | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| D2 r2 | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| Owner-tool r4 | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| Capacity r6 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| W, committed bytes | `66012cd9c1202e81d5680aad484c6882dbd10f32` |

## Closure table

| Finding | Status | Basis |
|---|---|---|
| F-SCR6-01 | Journal conflict closed. Consumer condition open. | `status` can finish S5 through `load`. The same prefix follows an uninterrupted S5 and a crash before S6. Sections 6.2 and 9.4 now agree about this effect. Equivalence of the two prefixes establishes the same exposure in both cases. F-SCR9-01 disproves the claimed admission coverage. |
| F-SCR7-01 | Closed for the S5 exit. | On verified same-boot absence after S5, the current row holds. After real reboot and verified absence, it can retire as `restart`. The already-published current row is outside the interrupted-intent condition for `abandoned-open`. See D2 r2 §B7.4 and `upms-luks.sh` 1553–1562, 1837–1838. |
| F-SCR8-01 | Closed for the reported snapshot defect. | `load` reconciles the ordinary journal before the policy snapshot verifies public equality. The pre-effect policy and physical gates still apply. See `upms-luks.sh` 440–484, 579–605, 1030–1041 and 1572–1582. |
| F-SCR8-02 | Closed by removal. | There is no superseding journal and no retry that depends on replaced journal bytes. |
| F-SCR8-03 | Closed by removal. | Forward recovery verifies the operation, successor projection, serial document and contiguous history before replacing the manifest. See `upms-luks.sh` 583–605, 659–665 and 691–722. |
| F-SCR5-02 | Predicate retained at S6 and S7. | Root names, private identity, active accounting and enforcement, both hard limits, zero soft limits and exact empty-scope usage remain required. The S6–S7 retry must reach the predicate on every permitted publication path. |

## Ratification blockers

### F-SCR9-01 · High · R13 D4 · §§6.4, 10.4, 13 and T1d

The consumer table omits legacy direct admission. On a never-enrolled setup prefix, `route` reads owner metadata but runs `_classify` only when enrolled. `admit_direct` then permits the legacy operation without calling `ordinary`. The public initializer reaches directory creation through this path. A scratch mount already owned by the service account can therefore receive an unplaced write before readiness or v2. See `gateb_entry.py` 204–213, 721–746 and 758–776, `cli.py` 59–85 and `upms-luks.sh` 1353–1368. This is a static call path. The installed owner route remains held.

**Repair.** Bind §13 at the common scratch target admission boundary, including before enrollment. Classify a scratch target before returning to legacy admission. Refuse an unproved or unplaced scratch writer before its first effect and preserve ordinary admission outside scratch. Add an actual-entry refusal and an outside-scratch control. R-2 is correctly placed for B-3 `authorize` under the launch acquisition. Its scope is B-3.

### F-SCR9-02 · High · Owner-tool D4 · §§6.1–6.4, T1a–T1e and T2

Cut after `boot-settled` commits and before the marker is created. The same-boot public and private rows say `ready` and S6 exists. Section 6.2 promises replay and S7. The cited `open_all` branch instead requires an already-current marker and holds `held: readiness is unavailable`. The boot loop is unreachable in that phase. A journal left after the manifest commit can also recover to the settled row. See `upms-luks.sh` 44–48, 705–722, 1751–1768 and 1784–1804. The committed test source already specifies the hold at `tests/test_gateb_owner.py` 1855–1866. This is also a counterexample to the boot-row claim in §6.4.

**Repair.** Split the S6-only booting prefix from the committed `boot-settled` prefix with a missing marker. State the latter's fail-closed hold if keeping W. If the owner wants same-boot resumption there, bind an exact permitted prefix and distinguish it from readiness withdrawal before permitting a marker write. Cover both sides of the `boot-settled` commit and an absent marker after it. Keep replay and v2 equality before every permitted S7 write.

### F-SCR9-03 · High · Owner-tool D4 · §§6.2, 9.1–9.3 and T1d–T2

The public storage file survives reboot. `begin_boot` publishes a new boot intent without removing it. The file is replaced at S6 and removed at teardown. The fixture reboot removes the marker and mapping observations and leaves storage in place. See `upms-luks.sh` 336, 1693–1702, 1790–1794 and 2103, and `tests/test_gateb_owner.py` 409–419. With v2 installed, a later boot therefore reaches T1d with an earlier-boot v2 file. Its presence fails T1d's asserted inventory. Treating its expected mismatch as a failed current S6 also strands a lawful rebooted prefix.

**Repair.** Define S6 by exact current-boot generation-set binding. Specify when a proved predecessor record can remain until replay permits replacement. Keep the hold for an ambiguous record or a differing current-prefix S6. Test both a first setup with no file and a reboot with the earlier record retained through S5. Assert that neither authorizes a consumer and that only the latter's lawful S6 replaces the old bytes.

### F-SCR9-04 · High · R13 D4 · §§6.4, 9.3, 10.1, 14 and T1d

The mounted restricted observers use `_observed`, which calls recovery inventory. Section 14 carries enumeration of every scratch scope root. Sections 9.3 and 10.1 forbid scope pins on these observers while §6.4 promises their existing ledger behavior. R-1 constrains cached bind reuse and leaves this observation conflict unresolved. See `gateb_entry.py` 580–610 and 675–689 and `gateb_recovery.py` 235–255, 264–299. The mounted disposition `_target` call is at 686. Lines 680–682 bind and select the unmapped branch.

**Repair.** Specify the restricted observation for each ledger operation, including what copy evidence it needs and what holds without that evidence. Preserve lawful policy accounting through a bounded producer that grants no scratch admission. Keep R-1 on reuse of the bind and the common target boundary. Prove both restricted paths through their real entry points and show that later ordinary admission on either entry refuses.

### F-SCR9-05 · High · D4 witness specification · §§6.2–6.4 and T1c–T2

One T1d state cannot exercise every listed path. After the first scratch S5, the restricted bind lacks the complete `current` allocation set. First setup also lacks the installed state required for `open`. Never-enrolled teardown and active-enrollment restricted consumers require different controls. Missing-marker observation returns before either verifier or storage bind. See `gateb_entry.py` 345–361, `upms-luks.sh` 966–968 and 1745–1749, and `gateb_lock.py` 231–252. The table also says policy projection has no scratch effect. With a valid witness it persists generation taint. Teardown can close and delete a verified disposable setup. These are independent effects of owner authority. See `upms-luks.sh` 1054–1064, 1075–1114 and 2074–2094.

**Repair.** Keep journal completion and the malformed-journal negatives at every S5 cut. Use separate valid controls for first setup, installed fixture boot, active enrollment with all allocations current, and disposable teardown. Assert non-entry into readiness-dependent callees when the marker is absent. Specify the exact permitted incident, disposal and history effects, with no writer admission, and retain their existing gates. In T1e observe `restart` before any lawful successor reservation advances the serial. T1c and T5 can keep the scope-observation trace and the separately authorized journal trace. T2's independent limit and root-name negatives are realizable once its publication controls distinguish the prefixes above.

## Delta and owner readiness

The diff is confined to the journal simplification, readiness boundary, consumer rules, affected tests and revision bindings. Section 5 is byte-identical to r8. The restore phase and WAL thresholds, scope allocation, read allowlist and no-retrofit rule carry. Section 6.2 misstates the F-RB1-01 status. The exposure predicate repair is present in W at `upms-luks.sh` 1002–1012. Its independent binding and the separate installed authority are still owed. Keep T3a.

Q3 and Q4 are ready to answer. Q3 holds every unplaced scratch writer with its budget retained. Q4 splits line 114 into 60 MiB and 1,000 socket inodes and 4 MiB and 24 sink inodes. The sink admits no temp writer. Hold joint ratification of the amendment and §5. Q1(a) directs one hard cluster cap. Anchor WAL can consume data or temp headroom between samples. The admitted ceiling is 288 MiB and 384 inodes. The stop tail has 384 MiB and 512 inodes. Keep the fence, drain and charged residue through any failed stop.

The §6.3 same-boot absence hold after S5 is an acceptable fail-closed consequence under D2 r2. Keep close priority. Restart accounting needs verified absence after real reboot. Earlier-boot presence or ambiguity holds. A present generation without proved S4 rows and a ready generation with unattributed special inodes also hold. The owner should accept these consequences with the revised text.

## Assigned D4 work

Implement the fixed scope table, private rows, quota replay, v2 reader and writer, observer and caller bindings, and the §5 sampler and transient-peak observer. Run the prescribed fixture and separately authorized kernel witnesses after the contract is settled. The installed setup and open, initializer, verifier restore and positive READER holds remain in force.

## Review envelope

Material findings are SC-B1-1 and F-SCR9-01 through F-SCR9-05. Read-only tools checked text, hashes and committed call paths. No agents were launched. Changed admission, owner effects, recovery or required acceptance outcomes counted as material.

This static review supports a text decision. It examined the exact drafts, prior finding texts, owner records, committed source and test assertions. Prior run reports supplied provenance only. No realized results were produced, run or adjudicated. No operational gate evidence was prepared. Live quota behavior, physical crash durability, PostgreSQL behavior, installed state and Gate C remain outside this envelope.

Two text variants were compared in the Claude r8 → r9 lineage. The brief fixed r9 as the sole verdict subject. The comparison tested whether removing supersession preserved D2 exits and D4 admission. Earlier reviews supplied finding definitions. No executable, analysis or parameter variants ran. No results informed selection and no post-result changes were made.
