# UPMS Slice 1a-core Increment 16a Second Repairs Review (Astra)

## 1. Reviewer and boundary

**Reviewer:** OpenAI family, GPT-6-based Codex reviewer. “Astra” names the requested review slot; the exact backend variant is not independently exposed.  
**Harness:** Codex, read-only shell inspection and in-memory source analysis.  
**Date:** 24 November 2026, America/Chicago.  
**Governing protocol:** SSDP 7.2.1, explicitly assigned by implementation workplan candidate 4.

**This is additional same-family review of Sol’s implementation, not the required outside-family review.** The supplied reviews and repair brief also create anchoring risk.

- Baseline: `d24753121e6987fe98fd1eb241c36c5fef7a5563`
- Candidate: `b3fe206360543eba8dc62e886381ed564952e255`
- Subject: `d247531..b3fe206`, in `.dev/wt16r`
- Closing inspection found a clean worktree and no `src/` or `tests/` differences from the candidate.

No files were created, edited, renamed or deleted. No tests, services, migrations or write-producing product programs were run. This response is the review record.

## 2. Files and hashes checked

All **26 supplied hashes matched**. Paths are repository-relative. Hash verification establishes identity, not correctness.

### Supplied package

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
5a4c56435ebbcbdcbfe63fe6f5629535289941b4faf4d8f02bf0847497702b56  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16a.md
8fcf7d49095f64aa577cd9ea4da23d23a3557d51e5f09ddd8683f9d5884e31f7  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Claude_Review.md
48bb81b4bf455ca4144efd6e239e364f702bbc0f7324a46e7b4c0c1acd546e96  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Astra_Review.md
bfd1ee70dcef11094369cc91d898313b02c6f4810635a34d10931cc09d6dafbc  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16a_Repairs.md
4d647dbc1b3a13103a93ed5201efef654d97442713315c34cf52b79f49194566  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Repairs_Claude_Review.md
4439b51dbfc24992f52fcb33f11eabc4ef23dccb11c2005fec58719c8df8c54c  workplans/active/UPMS_Slice_1a_Core_Increment_16a_Repairs_Astra_Review.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
42a0d4f5dcc3142db7f8f28f0582b2088f1fa817131be479690593d890d563d5  .dev/runs/s16ar2/brief.md
0b2b03edbf0f5d35e144e74597d81cc2ae9182d0b9d64d0212c736b50d995da3  .dev/runs/s16ar2/report.md
ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b  .dev/wip/c14s/mutdriver.py
7532c9045527ccd5a064dc51f84dd2bdeb02373101d702e290ef4f0e54a230d6  .dev/wt16r/src/upms/README.md
3444129401cf0ae7e68ed2dc8aa5d788ad6a55496010310159c1f89247897880  .dev/wt16r/src/upms/daemon.py
12194c627db8a51aa180ffff8b842128b4da112b80b25d8deeb0df9f001e1546  .dev/wt16r/src/upms/overview.py
7d928e460e7d241a8c14abf47c59d993bc1c8179a643eb3cd47469144e597c2e  .dev/wt16r/src/upms/restore_command.py
3043fd65e5121ea0d417c527e4f88dd73c7544f19d6276f06ebd9f84dc1453a1  .dev/wt16r/src/upms/restore_coverage.py
077d3a986d55ffb7c7485556579a2950887739b2b12b335d9ef36cb90bdf9d61  .dev/wt16r/tests/README.md
1e54c0766b87bc6fd8386c56bce2ae9bf7719789eda24b75ebe5421b58970016  .dev/wt16r/tests/review_mutants.py
2d58f38d868016fde6fad627429ad1bb715ac66f8ca2a206baecdad83d2b3f40  .dev/wt16r/tests/test_overview.py
f33f51e172923b206711cd6b42fdb4a5ba8f714221ad1024fcf701f089907836  .dev/wt16r/tests/test_restore_assembly.py
494f92c56d8af9b9a61ff90ec48c753a021a6e8e75e3a5fc938f3fe3db5fcff7  .dev/wt16r/src/upms/purge.py
b21f8790f310f575ffcf4e36e29d30b3c4b0a77222432dd0beccdd20efc800c9  .dev/wt16r/src/upms/deletion.py
cc5af6a459fbe5fe80a9217cebd352387a3d7cbca90224ffc6cfba3cb0833c1a  .dev/wt16r/src/upms/restore.py
1916897c23ea585a7577a70542d25b0c26cc8cc214577fcee97f65563f03c49f  .dev/wt16r/tests/test_replica.py
```

### Additional authority and review records

```text
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f  workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md
f536b1a9d51bccdc793b2c54b62e7e76efb8e74c88664cc87aa793a1504d72f4  workplans/active/UPMS_Core_6_29_Astra_Review.md
7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28  workplans/active/UPMS_D1_1_22_Astra_Review.md
9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f  workplans/active/UPMS_Candidate_6_25_Independent_Review.md
```

### Running-log snapshots

These hashes bind the bytes inspected; the files may subsequently grow. They do not establish completed runs or independently authenticated execution provenance.

```text
ebed9773d47ae5584665c70f08787163b668d4feef600f61a516ba159f098b7d  .dev/logs/wt16r_unix4.log
39606c9e7f6a3ceca0cd8f74f2bd30a5ad0acad87351e84f287b3de10c7b53a8  .dev/logs/m16ar2_s1.log
8fc94088e5556deb378cc9de8d05382d22473c2c7e64a8d612f529eb4aeaf9ec  .dev/logs/m16ar2_s2.log
98160edc1b8520c3ab8475fd686262b27022a74b4778306392ab8797bf7181e9  .dev/logs/m16ar2_s3.log
4385a49d657930a8749da7ac82d696e2a33d9b5962c72f7e2c22e4f0568297d1  .dev/logs/m16ar2_s4.log
7313b0af00c2fa5ceb7cc270cf5a4a3fce3079434ec6477d143eaff083543915  .dev/logs/m16ar2_s5.log
ea217d0c1448933bd7d44367257929e49dbf3317d3a7e69d8674ba2b3f94397d  .dev/logs/m16ar2_s6.log
```

## 3. SERIOUS CHALLENGE

**SC-I16A-01 remains open; no new Serious Challenge is raised.**

The concrete unresolved trajectory remains: an archive predates redaction; the redaction’s logged decision survives; every newer replacement payload is lost. Replay reinstates the original’s barrier and reports the replacement missing. That preserves the safety half, but does not establish replacement recovery under X12.

The prior interpretations remain distinct:

- Astra sustained the challenge at D3/D4, including core T04.
- Claude located the immediate conflict in D4/evidence—BK-1 versus X12—with D3 consultation if T04 includes the pre-redaction cut.

This round changes neither the governing text nor that implementation. The owner must reconcile the obligation. The disposition below does **not** close SC-I16A-01 or assert complete T04/X12 conformance.

## 4. Disposition of round-two findings

“Repaired by inspection” means source-level closure, subject to the execution conditions in §6.

| Finding | Disposition |
|---|---|
| **F-I16AR2-A01 / N4 — Scratch jobs outside custody** | **Repaired by inspection.** Actual `job-*` directories enter the shared custody scan. Completion and public deletion status both consume that scan. Startup and subsequent test restores sweep under the same exclusive scratch lock; startup skips a held lock. |
| **F-I16AR2-A02 / N1 — Masked gap mutant** | **Repaired by inspection.** The mutation now nulls the final published gap after reconstruction. The production fallback remains intact. The intended test directly requires the delivered gap. |
| **N2 — Inaccurate workaround text** | **Repaired.** The README now requires moving or removing the closed instance and restoring into an empty destination. It explicitly identifies a moved instance’s decrypted keys and payloads as owner-held custody. This remains an operator procedure, not an implemented in-place retry. |
| **N3 — Coverage unread before deadline** | **Repaired by inspection.** `None` distinguishes unread coverage from an empty result. An early deadline causes a separate bounded query; cancellation, connection failure, excessive rows or insufficient output budget withhold content through `NothingFits`. |

### Scratch custody and cleanup

At `restore_command.py:516`, `restore_custody` now includes actual scratch jobs while excluding an empty root and its lock file. Errors inspecting the root produce conservative unknown custody.

The existing consumers remain effective:

- `purge.py:418` checks custody during completion assessment and again in the publishing transaction.
- `deletion.py:881` incorporates custody into the public projection and revalidates that projection before release.
- `daemon.py:1884` invokes scratch cleanup before ordinary startup proceeds.

At `restore_command.py:740`, startup’s nonblocking lock attempt leaves an active holder alone. `_test_work` holds that same lock through job creation, execution and cleanup. The cleanup at line 535 stops a detected running scratch cluster, verifies it stopped, removes the directory, checks its absence with `lstat`, and syncs the parent. A failed removal that leaves the directory present remains visible to custody accounting.

The added evidence addresses the original counterexample: the crash fixture establishes that payload and keys actually exist, removes ordinary archives with recorded verified exits, drives the real purge controller, and checks public status. The separate active-job trajectory restarts the daemon while another process holds the scratch lock. The offline test also checks a removal call that returns without removing its directory.

These are materially discriminating tests; their successful execution remains outstanding.

### Gap mutation

The changed anchor in `review_mutants.py:3205` targets `_complete`’s final argument:

```python
"gap_interval": None if proof == "proven" else interval_json(gap)
```

`RestoreRecord._write` consumes that explicit `None`; it does not reconstruct the gap again. On the intended fresh-destination affirmation trajectory, the canonical gap therefore disappears.

The intended test at `test_restore_assembly.py:1050` requires one status coverage line at line 1071, then checks cross-surface agreement and the interval around the lost capture. Source analysis predicts failure of that intended test under the mutant. **This is not an observed mutant kill.**

### Overview fallback

At `overview.py:408`, the fallback query has a connection timeout, SQL statement timeout and row limit. An over-limit result is refused rather than truncated into apparently complete coverage. Both partial-page packing attempts retain the restore lines and charge their rendered size.

The added test expires before the first coverage read, checks the actual restore line and SQL timeout, then checks that cancellation yields a content-free budget refusal. The new mutant removes precisely that fallback coverage.

## 5. New findings

**None established within this round’s review scope.**

No new concrete implementation counterexample was established in the changed daemon startup, scratch cleanup, overview fallback or coverage-query paths. Earlier liveness limits and SC-I16A-01 remain recorded; this finding does not broaden their closure.

## 6. Decision and evidence conditions

**PASS for increment 16a within its stated scope, conditional on:**

1. the whole-suite control passing at `b3fe206`; and
2. all **44 `c16a_` mutants** being killed by their intended tests at that candidate.

Neither condition was established by the inspected snapshots. The whole-suite log contained no terminal result. The shard logs reported **8 preliminary kills**, with no completed campaign summaries. Their `control passed, 0 tests` lines reflect skipped shard controls and are not whole-suite evidence.

This review checked:

- the complete nine-file repair diff;
- custody creation, locking, startup cleanup, completion and public status paths;
- final gap publication and the retargeted mutant’s intended oracle;
- normal, partial and early-deadline overview coverage handling;
- the corrected limit text;
- the relevant accepted authority and prior findings;
- the mutation driver’s class selection and intended-failure classification.

In-memory analysis found **742 mutant definitions**, including **44 `c16a_` definitions**. All 44 selected transformations had unique anchors, compiled in memory, and mapped to existing defining test classes. This establishes structural validity only.

This conditional PASS accepts no implementation, closes no contract case, supplies no physical-secondary qualification, resolves no pending owner ruling, and does not substitute for outside-family review.

## 7. Findings, null envelope, variants and tension search

**Material findings.** No new material defect was established. The two prior blockers are repaired by inspection. Final execution evidence remains pending, and SC-I16A-01 remains open. No agents were launched.

**Realized results and null envelope.** I reviewed the implementation report and partial synthetic development-run logs, and prepared this review evidence. I produced hashes and in-memory structural-analysis results; I ran no product execution.

The examined envelope covers scratch custody and cleanup, active-lock exclusion, deletion completion/status propagation, canonical gap publication, overview fallback and the associated evidence machinery. Materiality was assessed against recoverable-copy accounting, truthful loss disclosure and the stated review conditions.

Materially unexamined areas include runtime reproduction, exhaustive crash/concurrency and storage-failure schedules, completed regression and mutation outcomes, real provider transport, physical-secondary behavior, pilot-scale recovery performance and deferred retrieval planes. No retention or projection behavior was changed.

**Variants.** Yes: I compared the baseline and candidate and applied the 44 predefined mutant transformations separately to source strings for structural checks. None was executed or selected as an implementation survivor. Selection followed the request’s `c16a_` scope. No held-out data was used. The author’s reported three offline development snapshots were reviewed as reported history; the complete earlier selection history was not reconstructed.

**Recorded tensions against D1/D2.** I searched local active and archived workplans and semantic history for `F-D122-01`, `F625-01`, `R-14`, `F62-07` and `R64-04`; inspected current ratifications, D1 1.22 §6.3 and F-46/F-49, D2 1.11’s ownership boundary, the native editorial findings, and the core 6.29 review’s historical tension account.

| Record | Binding, recorded asserter and entries |
|---|---|
| **F-D122-01** | D1 1.22 §0.1 predecessor label. Codex/Astra records nonblocking editorial debt; the owner ratification carries it forward. Not closed here. |
| **F625-01** | D2 1.11 §2 grouped unit cell. Codex records editorial debt; the ratification records its nonblocking treatment. Not closed here. |
| **R-14 / F62-07 / U1–U3** | Recovery and D1 F-31. The core 6.29 review records earlier raised/partial findings, closure entries under synchronous recovery, and Claude’s later conditional treatment under optional backup. Those entries were inspected through that account, not exhaustively re-audited. |
| **R64-04** | Recovery payload erasure and copy closure. The same account records Codex’s original finding, a subsequent closure entry and renewed applicability to archive surfaces. Copy-accounting obligations remain applicable. |
| **SC-I16A-01** | Current D3/D4/evidence disagreement, retained as described in §3. No owner disposition was established. |

No new upstream contradiction was established. No numerical-method judgment depends on D2 here. Native external issues, owner conversations outside local records and exhaustive historical disposition chains were not inspected. Asserters above are attributed by their documents, not authenticated from filesystem accounts.

Historical memory was used only to orient review discipline; current authority and candidate identities were verified locally. Filesystem persistence of this review remains for the authorized integrator.

