# UPMS Gate 0 Probe P-15 Script Second Repairs Review (Astra)

**Reviewer:** OpenAI family; GPT-6 Astra as named by the supplied invocation, not independently attested here.  
**Harness:** Codex, read-only.  
**Date:** 19 November 2026.  
**Governing method:** SSDP 7.2.1; no overriding `protocol_version` is assigned.

This is a cross-family review of Claude’s implementation and tests. It is not blind: the author’s explanation and previous OpenAI reviews were available. Prior-review anchoring and shared-source errors remain possible. No subagents were used.

I ran no script, test, mutant or rclone command, accessed no credentials, and wrote no files. This response is the review record for the caller to save.

## 1. Files and hashes

All seven supplied hashes matched at intake and completion. `active/` below means `workplans/active/`; other paths are repository-relative.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `active/UPMS_Review_Request_Gate0_Probe_P15_Script_Repairs.md` | `707ab91a3d14adabd52d6cdc2b1d02db675daf842da0bd72f9f4181922a86843` |
| `active/UPMS_Gate0_Probe_P15_Script_Repairs_Astra_Review.md` | `293e0238de0169f4c32259798aa84841cc506a7c22d1b3286deaa58c0ba8e5ff` |
| `probes/gate0/p15_refresh_token.py` | `7e5f65f6efe21eaf68af1cfbc3f18cf7f1f21ae460907d84c49ecc0f3a76b1ad` |
| `probes/gate0/test_p15_refresh_token.py` | `a56d04a4959040e2eed7c780a16ea3c000791201ab6513f4c7aad8751321e73c` |

The comparison baseline is commit `c65f7654fe358b4b4116270782eff3637ae1e735`. Its subject hashes match the previous review:

| Historical subject | SHA-256 |
| --- | --- |
| `c65f765:probes/gate0/p15_refresh_token.py` | `d8f7e00bbf901192fc7f30137ee7500718285ed588c151a9af26db86f7538bf0` |
| `c65f765:probes/gate0/test_p15_refresh_token.py` | `8d6893db9c5775afffe7be51760222ebfd0c52b4a056deaa12f983e489df299e` |

Supplementary sources inspected in relevant passages:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `active/UPMS_Pilot_Profile_Binding_0_58_Astra_Review.md` | `ce5254a3a4c7ce58c4bbcab78577639fd78bee04ba88566865fb85a7a0d5ca46` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `.dev/env/lib/python3.12/subprocess.py` | `85d29b2bf0249f5436838298c9a60ee93508b1102e9ac43b001f8a7e7ae8f375` |

Reading the available Python source does not attest which interpreter a later invocation will load.

## 2. SERIOUS CHALLENGE

**None newly established.**

The remaining findings concern D4 exception coverage and diagnostic claims. They do not establish a contradiction in accepted D1, D2 or profile 0.58. L-P058-01 remains applicable.

## 3. Findings

### F-P15-S01 — Low, nonblocking: the stated JSON boundary still exceeds the implemented boundary

**Location:** `probes/gate0/p15_refresh_token.py`, lines 31–37, 458–470 and 472–487.

**Concrete counterexample:** Invoke the script with valid arguments and writable stdout. A single `KeyboardInterrupt` during `ap.parse_args(argv)` at line 466 escapes: `main()` has started, but its guard begins at line 470. The result is a traceback rather than JSON. Excluding *invalid arguments* does not exclude interruption while parsing valid ones.

Likewise, `json.dumps(...)` executes outside the guard, before `print` writes the document. An interruption during serialization can escape before printing begins. A further interruption inside the last exception handler also escapes.

Python explicitly permits signal-generated exceptions during ordinary execution; a surrounding operation is not automatically atomic. [Python signal exception semantics](https://docs.python.org/3/library/signal.html#note-on-signal-handlers-and-exceptions).

**Bounded treatment:** Narrow the claim to exceptions reaching the guarded operational call, provided its recovery handler and subsequent serialization/output complete. Explicitly exclude initialization, argument processing, serialization and interruption of the final handler. No additional exception machinery is necessary for this one-run review.

**Consequence:** The broad F-P15-04 output claim is not fully closed. These residuals do not demonstrate credential disclosure, a false Pass or deletion of an observed replacement. Unexpected traceback output must remain private rather than being published as sanitized probe evidence.

### F-P15-S02 — Medium, nonblocking lifecycle residual: interruption during launch can bypass `end()`

**Location:** `probes/gate0/p15_refresh_token.py`, lines 248–263; reporting at lines 365–372. Test coverage: `test_p15_refresh_token.py`, lines 534–551.

**Concrete counterexample:**

1. `Popen` launches A and returns its handle at lines 252–253.
2. A parent-only `KeyboardInterrupt` arrives while leaving the stderr-file context, before execution enters the second `try` at line 256.
3. The launch block catches only `OSError`; `end()` is never called.
4. `run()` catches the interruption and proceeds to observation with `UNCONFIRMED` empty.
5. A may still be running, and the JSON lacks `rclone_end_unconfirmed`.

The inspected `Popen.__del__` source, lines 1120–1133, polls and retains a running child for later handling; it does not supply the missing kill-and-wait.

The new timer test exercises interruption during the wait. It does not cover this launch-to-wait handoff.

**Bounded treatment:** State that confirmed termination handling covers interruption/timeout in the guarded wait, not every point during process creation and handoff. After an abnormal interruption, absence of `rclone_end_unconfirmed` must not be treated as proof that no child survives. Confirm outstanding probe children have ended before recovery, cleanup or another invocation.

If stronger coverage is wanted later, extend ownership of the returned handle across the launch/context-exit path, while retaining an explicit limit for interruption before handle ownership is established.

**Consequence:** This trajectory produces Inconclusive and retains the copies; it does not produce Pass. It can make final observations premature. I established the lifecycle gap by source inspection, not a realized late credential write or loss.

### F-P15-S03 — Low, nonblocking: cleanup omits an unconfirmed-termination diagnostic

**Location:** `probes/gate0/p15_refresh_token.py`, lines 235–242, 439–455; compare run-only propagation at lines 365–367.

**Concrete counterexample:** During cleanup’s listing, the initial wait is interrupted. `end()` requests a kill, but its subsequent wait is also interrupted while `poll()` still returns `None`. `end()` appends `"listing"` to `UNCONFIRMED`. Cleanup returns `done: false` with `error_KeyboardInterrupt`, but never copies that termination uncertainty into its result.

**Bounded treatment:** Either propagate the existing diagnostic into cleanup results, or explicitly scope the diagnostic promise to `run` and state that an interrupted cleanup does not establish child termination. No new registry is needed.

**Consequence:** Cleanup retains the copies and reports failure. The missing diagnostic does not authorize deletion. The supplied tests do not discriminate this branch.

## 4. Dispositions

“Closed” below means closed by documentary inspection for the specified counterexample, not independently executed validation.

| Finding | Disposition |
| --- | --- |
| **F-P15-01** | **Remains closed within its prior scope.** Exchange-bearing copies still require truthful reconnection confirmation, a changed original digest and a successful original listing before removal. A cached-access-token listing alone remains insufficient. |
| **F-P15-02** | **Original counterexamples closed; universal wording remains limited.** Exchange failures reach final observation, and recorded replacement comparisons survive the repaired observation/finalization failures. An interrupted read/comparison can remain unknown; S02 limits quiescence of observations after abnormal launch. |
| **F-P15-03** | **Remains closed within private-directory, isolated-invocation scope.** Cleanup selects by configuration real path and remote; unidentified and other-run directories remain protected. |
| **F-P15-04** | **Operational counterexamples closed; broad claim not fully closed.** Writer import, version discovery and operational cleanup are guarded. S01 identifies the remaining output-boundary overstatement. |
| **F-P15-R01** | **Closed for the reported counterexamples.** Refresh comparison precedes expiry/access-token processing; per-copy handling preserves accumulated state; the shared result lets `main()` preserve Fail when `decide()` raises. Successful emission still has S01’s limits. |
| **F-P15-R02** | **Writer-import defect closed.** The import executes inside guarded `run()`. Ordinary import failures become `archive_writer_unavailable`; interruption reaches the sanitized operational handler. The accompanying broader output claim retains S01. |
| **F-P15-R03** | **Original wait-interruption trajectory repaired; broader lifecycle assurance only partially closed.** The retained handle is explicitly killed and waited for. S02 and S03 remain as bounded residuals. |

## 5. Measurement, cleanup and evidence assessment

I found no blocking regression in profile 0.58 §6’s measurement or outcome rules.

The inspected source preserves:

- The archive writer’s actual `_snapshot_config`, with both copies checked against the starting digest before expiry modification.
- Expiry changes confined to the copies, and separate A-then-B listings using explicit configurations and the PATH-only environment.
- Fail precedence when either recorded refresh-token comparison is false.
- Pass requiring both listings, affirmative refresh write-backs, unchanged refresh tokens, an unchanged original and no accumulated failure reason.
- Private retained copies after Fail or Inconclusive, the no-rerun guard, and reconnection/identity gates before cleanup.
- A visible residual and manual-removal instruction when deletion after Pass fails.

The diff also adds `stdin=DEVNULL` to listings. This does not change the intended noninteractive measurement and prevents interactive input from satisfying a listing unexpectedly.

The source contains **43 test methods**. The six additions target the three observation/finalization interruptions, import interruption, missing writer and an actual fake-child interruption. The child test has a materially stronger oracle than the predecessor: it checks disappearance of the recorded PID and that B did not run.

The reported **43 tests, OK** and **three killed mutants** remain author-reported results. I did not inspect raw execution records or mutant artifacts. The reported survival of the comparison-order mutant before adding the A-observation discriminator is consistent with the test logic and explains why the additional test matters.

The disclosed accidental overwrite does not itself invalidate this candidate: the baseline hashes bind the predecessor, and the current diff shows the repairs and test additions. This review does not independently reconstruct the restoration process.

The evidence record must retain these limits:

1. It observes final persisted configuration tokens, not provider response bodies or every intermediate token.
2. Two listings do not prove exactly two token requests; access-token inequality is a conservative write-back discriminator.
3. Original integrity is checked by a final digest comparison, not continuous monitoring.
4. The version string is not an executable pin; the fake does not qualify Google, the installed rclone binary or live recovery.
5. Execution assumes one invocation and the owner’s private configuration directory.
6. S01–S03 limit interruption reporting and termination assurance. Missing/incomplete output is not Pass; absence of an unconfirmed-termination field is not universal proof of termination.
7. **L-P058-01:** Pass means no replacement was observed in the sampled exchanges and R0 was reused after a refresh, for that build/account/date. It does not establish subsequent refresh-token validity or generally validate I-38.
8. Retained configurations, private stderr and run records are not publishable evidence.

## 6. Decision

**PASS for the author to run this pinned script once against the owner’s `upms-gdrive:` remote, within the stated isolated execution and recovery scope.**

I checked the pinned identities, baseline diff, repaired counterexample trajectories, complete subject source and tests, actual snapshot helper, outcome precedence, credential-output paths, retained-copy behavior and cleanup gates.

The previous blockers are removed. S01–S03 remain open, nonblocking findings: they defeat stronger universal interruption claims, but the concrete trajectories identified here do not create a false Pass or authorize deletion of potentially needed copies. For this bounded run, stating those limits is preferable to pursuing unrestricted asynchronous-exception safety. No code change is required by this execution-review decision.

After an abnormal interruption, retain the copies and establish child termination before recovery or cleanup. Publish only a complete sanitized result with the limitations above.

This PASS is an execution-review decision. It is not a P-15 provider result, Gate 0 passage, implementation acceptance or deployment qualification.

## 7. Reviewer disclosures and fresh tension search

**Material findings:** S01–S03 are the remaining implementation/claim findings, with significance stated above. No new material scientific or numerical finding was established.

**Realized results:** I produced read-only hash and source-comparison results and prepared this review evidence. I reviewed the author’s summarized test and mutation outcomes as attributed reports. I produced or ran no probe, test, mutant, provider or recovery result.

The examined envelope covers the two subject revisions, test oracles, snapshot/transport helpers, profile procedure, selected authority records and exception/lifecycle semantics. Materially unexamined areas include live credentials, provider responses, installed-binary behavior, actual fault injection, raw author test/mutation records and archive/restore qualification. Materiality was assessed against credential preservation, faithful outcome classification and evidence confidentiality.

**Variants:** Yes, documentarily: two script revisions and their two corresponding test revisions were compared. I created and executed zero variants. The author reports three second-repair mutants, including an earlier surviving trial of the comparison-order mutant before strengthening its test. Complete author trial counts and selection history are unavailable. No empirical selection or held-out-data reuse occurred in my work.

**Fresh search beyond the previous reviews:** I searched local `workplans/`, `history/` and `src/upms/README.md` using current and predecessor D1/D2 identities—D1 1.20–1.22 and D2 1.3/1.7–1.11—and identifiers F-31, V4-20c, F-D122-01, F625-01, SC-P6-01, TE-R11, TE-R17, V4-12, V4-15 and F621-01. Discovery matched 552 files; this is not a claim to have read all matches.

I freshly inspected the relevant ratifications, current-owner passages, core 6.25 findings ledger, core 6.26 review, D1 1.22 review and semantic-history entries.

| Binding / tension | Recorded status and asserter |
| --- | --- |
| **D1 1.22 §0.1 — F-D122-01** | Astra records historical-predecessor labeling debt. The owner ratification, recorded by Claude, carries it to the next D1 revision. |
| **D2 1.11 §2 — F625-01** | Astra’s ledger records the missing model-token unit; owner D-135, recorded by Claude, retains editorial debt while the defining equation governs. |
| **D1 propagation/terminal warrants — TE-R11, TE-R17, V4-12** | Astra’s ledger and core 6.26 review retain open scope. Owner D-148, recorded by Claude, defers the capabilities and requires D1 reopening before reliance. Deferral is not technical closure. |
| **SSDS exchange — V4-15** | Astra’s ledger retains the mapping obligation. Owner D-149, recorded by Claude, defers it to the integrating slice. |
| **Retrieval oracle — F621-01** | Astra’s ledger records an open T148 defect; the core 6.26 review records candidate-text closure, followed by owner ratification. This does not establish runtime qualification. |
| **D2/D3 context allocation — SC-P6-01** | The ledger and ratification record an owner-decided design response, retaining operational evidence obligations. |

D1 F-31’s restore-incompleteness requirement, D1 §15’s open scientific questions and D2 §14’s evaluation obligations remain applicable. This review closes none of them. The bounded execution decision does not rely on assuming those obligations resolved.

No additional unraised D1/D2 tension changing this decision was found in the inspected material. No initialized PEM root or separate local issue home was identified, and tool discovery exposed no suitable connected issue-search capability. External trackers, original owner conversations and complete historical evidence chains were not accessed. Asserters above are attributed from record contents, not inferred from writing accounts.