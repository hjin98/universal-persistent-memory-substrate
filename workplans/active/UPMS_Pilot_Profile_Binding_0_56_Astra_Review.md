# UPMS Pilot Profile Candidate 0.56 Review (Astra)

**Reviewer:** OpenAI family; Codex AI reviewer. GPT-6 Astra is the model named by the supplied invocation; this review does not independently attest the runtime model identifier.  
**Harness:** Codex, read-only shell inspection, in-memory Python comparisons and read-only upstream source inspection. No subagents.  
**Date:** 18 November 2026.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-design skill applied.

The candidate’s author is identified as Claude, Anthropic family. This is cross-family review, but not blind: earlier OpenAI-family reviews and the author’s change map were available. Those shared inputs retain anchoring and common-mode risks.

No files were written, created, renamed or deleted. No tests, probes or rclone commands were run. No credential or owner configuration was accessed.

## 1. Files and hashes

All **13 supplied hashes match**.

In these tables, `active/` means `workplans/active/`. Other paths are repository-relative.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `active/UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` |
| `active/UPMS_Owner_Decision_Recovery_Kit_2026-11-15.md` | `1a3f2db0a322fb7650a2401fb4edd4e48a6ae0c463e1b1261c271d5a01a2c5e5` |
| `active/UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md` | `db637a9ee2cc34838b2c8d1edef2da00577b44c9e9fa79e7d20382f250c78dac` |
| `active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` |
| `active/UPMS_Slice_1a_Core_Increment_5_Ninth_Repairs_Astra_Closure_Check.md` | `c5c102509a6674a0155c23bcad33b1485f9fb7213eddb88a447c12afd4a68097` |
| `src/upms/README.md` | `bf9043623dfd7c4517de4c6c3ee33bfbda276a7c7640bd94015e49ea4f19b8f4` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_55.md` | `12c63d0552414f9696de402f61573b26fc67fd25effc2b544f36c9032301d30f` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_56.md` | `1c0d08bbe7af3b4e897ff7faed26e607b15090b085b00c2efc381f6c1ca01e60` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_56_Change_History.md` | `e8016f2c23d9c9efcae61b7517444af0c47abb2d61f0002bd8a9ee7135eee3d5` |

Additional files inspected, in relevant sections:

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `active/UPMS_Slice_1a_Core_Increment_5_Seventh_Repairs_Astra_Review.md` | `6081a9e5b72e8246fda2f5c45c5f9a02f5838768c5f91730eed0533baa81793b` |
| `active/UPMS_Slice_1a_Core_Increment_5_Eighth_Repairs_Astra_Review.md` | `6a516337cb2bae59c766cfce8bc22426828b7922910a7827deeb67b202672aff` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `history/SEMANTIC_EVOLUTION.md` | `abebd0179c2c99795e0a38de49700101854f5ae1860ff1573058712a7164e474` |

The current `src/upms/README.md` is byte-identical to that file at commit `3d74ec5`, which the decision record and Appendix A cite.

Upstream rclone source was inspected at tag **v1.76.0**, the version P-14 records. It supports the source-level counterexample below; it does not attest the installed binary or Google Drive’s actual token behavior.

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE to accepted D1, D2 or D3 authority is established.**

F-P056-01 is a blocking defect in the proposed qualification procedure. Its repair requires strengthening P-15’s oracle, without changing the accepted backup architecture or reversing D-172.

D-168 and D-169 explicitly accept limited pilot behavior. They do not establish a continuously protected reserve or interruption of a blocking build step at two hours.

## 3. Findings

### F-P056-01 — High, blocking: P-15 can report PASS after losing a rotated refresh token

**Location:** Candidate 0.56 §6, P-15, line 137, particularly the comparison procedure and the pass condition “The refresh token is unchanged and the original still works.” Change-map edit 0.56.7.

**Concrete counterexample:**

1. The original configuration contains refresh token `R0` and an access token that is still valid.
2. The probe copies it, expires the copy’s access token and successfully refreshes. Suppose the provider returns replacement refresh token `R1` and invalidates `R0`—the behavior P-15 is meant to detect.
3. Saving the refreshed configuration fails, leaving `R0` in the copy on disk. The listing can nevertheless use the newly obtained access token.
4. The script compares the two files and reports **equal**. The final listing with the original succeeds using its still-valid access token.
5. P-15’s stated pass condition is satisfied, although a later run cannot refresh using the original’s `R0`.

This is a source-supported failure trajectory, not an observed Google Drive result. In rclone v1.76.0, `TokenSource.Token()` returns a cached valid token without refreshing; refreshed tokens are passed to `PutToken`. `SaveConfig()` logs exhausted save failures, while `SetValueAndSave()` returns `nil`. Thus file equality alone is not proof that the provider returned no replacement. [OAuth token source](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/lib/oauthutil/oauthutil.go), [configuration saving](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/fs/config/config.go).

**Consequence:** The proposed deployment prerequisite can produce false evidence for I-38. Merely obtaining successful listings or comparing refresh-token strings does not close it.

**Bounded repair:**

- Require affirmative evidence that the intended refresh occurred and that its resulting token state was successfully persisted. Reject refresh, save, parse and comparison failures as **failed or inconclusive**.
- After the first exchange, force a fresh exchange using the **original retained refresh token**, preferably from a second private copy whose access token is expired. Do not let the original’s cached access token satisfy this check.
- Use the writer’s explicit configuration and restricted environment; prevent concurrent configuration changes from changing the comparison baseline.
- Emit only credential-free outcomes. Preserve the owner’s ability to recover if rotation is detected; do not discard the only usable replacement before resolving that outcome.
- Bind the result to the tested rclone build, provider/account configuration and time. State an observed compatibility result within that coverage, rather than an unconditional future provider guarantee.

The owner-run route can perform these operations without exposing credentials to the author. An author-run script can also keep credentials outside model-visible output, but its error handling, subprocess output and cleanup need review before execution. The present prose establishes that intention, not an implemented confidentiality check.

### F-P056-02 — Low, nonblocking: the repoint limitation loses its on-machine/off-machine distinction

**Location:** Candidate 0.56 §3.5, “Backup claim limits,” line 86: “a remote repointed between runs to another provider account, folder or local directory, which is not detected.” Compare README I-37, line 105, and `backup.py` lines 1330–1333.

**Concrete counterexample:** A target has a copy recorded as off-machine. Between runs, its rclone name is changed to resolve to a local directory. The implementation detects the changed on/off-machine classification and refuses the target as `target_rebound`. The profile’s compressed sentence can instead be read as saying this repoint is undetected.

I-37’s actual limitation is narrower: it cannot identify provider-account/folder changes within the off-machine classification, or local-directory changes within the on-machine classification.

**Bounded repair:** Say “provider-to-provider account/folder repoints and local-to-local directory repoints are not detected; a changed on/off-machine classification is rejected when a copy that may exist supplies the earlier classification.” This preserves D-172 and the implementation’s existing limit.

### F-P056-03 — Low, nonblocking: inherited metadata misstates current authority and decision dates

**Location:** Candidate 0.56 opening metadata, lines 4–8: **Date**, **Status**, and **Parents (accepted-current)**.

**Concrete counterexample:** A reader following the parent line obtains D1 1.20 and core 6.25 as current, and reads core 6.29 as “not yet ratified.” The supplied ratifications instead bind D1 1.22 and core 6.29. Likewise, the status line says all **Decided** rows carry the owner’s decision of 6 November, although the new rows carry decisions of 18 November.

The external ratification records resolve authority, so this is inherited metadata debt rather than evidence that the owner’s decisions are absent.

**Bounded repair:** In the next candidate, update current-parent identities and ratification references, label older bindings as historical, date the revision correctly, and describe **Decided** rows as carrying their individually cited decisions. Include these edits in the successor’s change map.

## 4. Fidelity, consistency and change-map assessment

| Subject | Assessment |
| --- | --- |
| **D-168 / I-31** | Faithfully records observed admission rather than reserved space. It does not remove the allocation/free-space monitoring or ingestion-stop requirements in §2, §3.4 and D4 §16. |
| **D-169 / I-20** | Faithfully records boundary checks. A blocking step may exceed two hours while holding the pin. Consequently, this is not evidence of the literal hard maximum suggested by D4 §14.5 step 2’s “at most 2 h.” The owner has expressly accepted the pilot limitation; future conformance claims must retain that qualification. |
| **D-170 / I-33** | Faithfully carries the conservative provider-type restriction. README I-33 additionally makes clear that configured targets and historical copies that may remain—including `provider_held` copies—participate. |
| **D-171 / I-21** | Correctly extends and marks the exclusive-folder binding as decided for both target classes. It preserves the distinction between detecting a visible violation and proving exclusivity, and explains why local cleanup still needs the binding despite exclusive creation. |
| **D-172 / I-36–I-38** | Carries the accepted concurrency, destination, credential-refresh, private-parent and cleanup limits. F-P056-02 concerns the precision of one compressed sentence. These limits do not qualify process-kill behavior or credential removal. |
| **D-166 / D-167** | The provider-status correction is supported. The recovery-kit row remains consistent with D-167. |
| **Owner actions** | Local-directory exclusivity follows D-171. Keeping configuration outside the data directory follows I-38 and accepted D4 §14.5; it is not an invented credential-storage requirement. |
| **Gate 0** | P-15 remains unrun and is correctly made a prerequisite before deployment qualification relies on I-38. Adding it does not replace P-8, P-13, P-14 or the existing residuals. Its oracle needs F-P056-01’s repair. |
| **Accepted evidence 1.50** | The proposal does not supply missing BK evidence. Exclusive targets, observed reserve checks and documented claim limits cannot be substituted for the specified restore, crash, authorization or confidentiality evidence. |

**The nine-edit change map is complete and exact.** I parsed its nine Was/Now pairs and applied them sequentially to the predecessor in memory. Each Was passage occurred exactly once at its application point. The reconstructed bytes equal candidate 0.56, with SHA-256:

`1c0d08bbe7af3b4e897ff7faed26e607b15090b085b00c2efc381f6c1ca01e60`

The candidate and change-map hashes were rechecked at completion. No unlisted edit was found.

## 5. Decision and remaining obligations

**NO-PASS for candidate 0.56 as a proposal for the owner’s ratification.**

The blocking basis is **F-P056-01**: P-15’s stated pass condition admits a concrete false-positive trajectory involving failed persistence of a rotated token and use of the original’s cached access token. This is a defect in the proposed procedure, independently of whether Google Drive actually rotates tokens.

The decision-record transcription and exact change map otherwise withstand the checks described above. F-P056-02 and F-P056-03 are nonblocking corrections.

The following remain open independently of this verdict:

- Execution of a repaired P-15 and the resulting I-38 compatibility determination.
- P-8 and the P-13 archive round trip at the bound envelope; P-14’s direct-upload result does not exercise the writer’s partial-name/server-side-move sequence.
- Record-for-record restore equality, completeness to the live cut, process-kill and power-loss evidence, and surviving transfer-child behavior.
- BK-8’s whole-instance scan and configuration authorization; schema-version-2 migration qualification; reconciliation for ownership-unproven remnants; and the incidental-only kill of `r5_11`.
- The earlier session, capture, context-mode, storage and purge probe residuals, calibration-dependent values, and §7’s capacity-reading question.
- Deployment satisfaction of exclusive folders, private configuration placement and recovery-kit custody. Their statement as requirements is not evidence that they hold.

D-168–D-172 do not accept increment 5, pass Gate 0 or authorize deployment. This review does none of those things either.

## 6. Reviewer disclosures

**Material findings:** F-P056-01 is the newly established material finding. F-P056-02 and F-P056-03 are nonblocking textual findings. No new scientific or numerical defect was established.

**Realized results:** I produced read-only hash and reconstruction results. I ran no product, test, mutant or provider workload. I reviewed P-14’s recorded realized observations and the ninth-repairs closure check’s reported evidence and limitations; I did not reproduce them or inspect their complete raw execution evidence.

The examined envelope covers decision fidelity, profile consistency, change-map reconstruction, the proposed token-refresh oracle, selected implementation correspondence and relevant authority/tension records. Materially unexamined areas include the installed rclone binary, actual credentials and provider exchanges, live filesystem failures, PostgreSQL execution, complete restore behavior and deployment conditions. Materiality was judged against truthful protection claims, credential confinement, recoverability and qualification evidence.

**Variants:** Yes, at documentary/source-review level: predecessor 0.55 and successor 0.56, plus counterexample trajectories for P-15. I created and ran **zero executable variants** and performed no empirical selection or held-out evaluation. Earlier implementation/probe search histories were not reconstructed; this local count is not their total trial count.

### Recorded-tension search beyond previous reviews

I freshly searched local `workplans/` and `history/` for current D1/D2 identities, predecessor references including D1 1.20–1.21 and D2 1.3/1.7–1.10, F-31/V4-20c, and the finding identifiers below. The combined discovery search matched 549 files; that is search coverage, not 549 full reviews. I also inspected rename-following Git history for the current D1/D2 files.

I read relevant authority clauses, ratifications, closure-ledger entries, the R-19/R-20 item record, the 6.26 review, the D1 1.22 review and semantic-history entries.

| Binding / tension | Recorded entries and asserters |
| --- | --- |
| **D1 1.22 §0.1 — F-D122-01** | Astra records nonblocking historical-predecessor labeling debt. The owner ratification, recorded by Claude, carries it to the next revision. |
| **D2 1.11 §2 — F625-01** | Astra records the omitted model-token unit. Owner D-135, recorded by Claude, retains editorial debt with the defining equation governing. |
| **D1 propagation and terminal warrants — TE-R11, TE-R17, V4-12** | The Astra ledger and 6.26 review retain open scope. Owner D-148, recorded by Claude, defers the capabilities and requires D1 reopening before reliance. Deferral is not technical closure. |
| **SSDS exchange — V4-15** | The Astra ledger retains the mapping obligation. Owner D-149, recorded by Claude, defers it to the integrating slice. |
| **R-19 / R-20** | The Astra ledger records closure gaps. The item-level record establishes bounded R-19 closure with D-39 preserved, while retaining R-20 residuals. The 6.26 Astra review records documentary disposition of those residuals; the subsequent owner ratification accepts that successor. |
| **Retrieval evidence — F621-01** | The Astra ledger retains the T148 defect. The 6.26 review records its candidate-text repair, subsequently ratified. This supplies no runtime qualification. |
| **D2/D3 context allocation — SC-P6-01** | The ledger and 6.25 ratification record the owner-decided design response, while retaining operational qualification obligations. |

D1 1.22 F-31’s requirement to disclose restore incompleteness remains relevant through core §12.7 and D4 §14.4. D2 1.11 remains the retrieval authority; this review neither revises nor qualifies its methods.

No additional unraised D1/D2 tension changing this bounded decision was found in the inspected material. The recorded entries retain their own scopes and dispositions.

No initialized PEM root or separate local issue home was identified. No suitable connected issue-search tool was available. External issue trackers, original owner conversations and complete historical evidence chains were not accessed. Asserter attribution follows the records’ content, not the writing account.

Memory supplied review-discipline guidance only. Current identities, authority and findings were checked against repository files and the cited upstream source.

