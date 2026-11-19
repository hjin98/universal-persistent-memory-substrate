# UPMS Gate 0 Probe P-15 Script Repairs Review (Astra)

**Reviewer:** OpenAI family; GPT-6 Astra as specified by the supplied invocation, not independently attested here.  
**Harness:** Codex, read-only.  
**Date:** 19 November 2026.  
**Governing method:** SSDP 7.2.1; no overriding `protocol_version` was assigned.

This is a cross-family review of Claude’s implementation and tests. It is not blind: the repair explanation, reported results and previous OpenAI reviews were available. Prior-review anchoring and shared-source errors remain possible. No subagents were used.

I executed no probe, test, mutant or rclone command, accessed no credentials, and created, changed or deleted no files. This response is the review record for the caller to save.

## 1. Files and hashes

All eight supplied hashes matched at intake and completion. `active/` below means `workplans/active/`; other paths are repository-relative.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `active/UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `active/UPMS_Review_Request_Gate0_Probe_P15_Script.md` | `62f8c8c38b8c22f2f86218d1826d584b20d8ccc0e71c0d6c40e4028130d48391` |
| `active/UPMS_Gate0_Probe_P15_Script_Astra_Review.md` | `b6f4fc2b91ddc73733f364f827a11f36b9266d1de06f4b0fa2876b7a8c3d074e` |
| `probes/gate0/p15_refresh_token.py` | `d8f7e00bbf901192fc7f30137ee7500718285ed588c151a9af26db86f7538bf0` |
| `probes/gate0/test_p15_refresh_token.py` | `8d6893db9c5775afffe7be51760222ebfd0c52b4a056deaa12f983e489df299e` |

The subjects at `fec4b88` match the previous review’s bindings:

| Historical subject | SHA-256 |
| --- | --- |
| `fec4b88:probes/gate0/p15_refresh_token.py` | `3070b43c14abbcbb9bf2744768481c38d1f24c06d73093a776b2b5b6023c65c8` |
| `fec4b88:probes/gate0/test_p15_refresh_token.py` | `6e4336ed862b3f3284a9d2a0fcdc45850aceddd70bb8624d24835e86e7de99e2` |

Supplementary sources inspected in relevant passages:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `active/UPMS_Pilot_Profile_Binding_0_58_Astra_Review.md` | `ce5254a3a4c7ce58c4bbcab78577639fd78bee04ba88566865fb85a7a0d5ca46` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b` |
| `.dev/env/lib/python3.12/subprocess.py` | `85d29b2bf0249f5436838298c9a60ee93508b1102e9ac43b001f8a7e7ae8f375` |

Reading the available Python library source does not attest which interpreter a later invocation will load.

## 2. SERIOUS CHALLENGE

**None newly established against accepted D1, D2 or profile 0.58.**

The remaining defects concern D4 implementation of outcome preservation and output confinement. They do not require changing P-15’s observational meaning. L-P058-01 remains applicable.

## 3. Findings

### F-P15-R01 — Medium, blocking: failure during final observation can erase an already established Fail

**Location:** `probes/gate0/p15_refresh_token.py:250–277`, particularly lines 267–271; caller at lines 331–334; fallback at lines 430–435. Test gap: `test_p15_refresh_token.py:458–470`.

**Concrete counterexample:**

1. A persists replacement R1.
2. Both listing calls finish.
3. `observe()` processes A and sets `per["A"]["refresh_token_equals_r0"] = False`.
4. A single Ctrl-C occurs while processing B’s expiry at line 267.
5. That work lies outside the per-copy `try` block, which guards only reading and parsing.
6. The exception escapes `observe()` and `run()`.
7. `main()` replaces the accumulated result with `outcome: inconclusive`, reason `error_KeyboardInterrupt`, and exit status 2.

The replacement was **already observed and recorded in memory**, yet the returned outcome is Inconclusive. The fallback also loses the copy inventory and recovery instructions. The copies remain on disk; this trajectory does not establish deletion or credential disclosure.

Python permits a signal-generated exception during ordinary Python execution, including the unguarded processing identified here. [Python signal exception semantics](https://docs.python.org/3/library/signal.html#note-on-signal-handlers-and-exceptions).

The new test interrupts the second **listing**, before final observation begins. It therefore discriminates the original trajectory but not this one.

**Bounded repair:** Guard the complete per-copy observation, preserve observations already obtained, and derive the outcome from that retained state after observation failure. Compare a readable refresh token independently of access-token/expiry checks, so failure in those checks cannot suppress its comparison. Ensure later result-finalization failures do not replace an established Fail with an empty Inconclusive result.

Add a focused discriminator that interrupts B’s final observation after A’s replacement comparison is recorded. Require Fail, retained copies and recovery guidance.

### F-P15-R02 — Medium, blocking for the stated output contract: the writer import still escapes on interruption

**Location:** `probes/gate0/p15_refresh_token.py:53–57`; operational boundary at lines 430–435. Test setup: `test_p15_refresh_token.py:19–21`; interruption tests at lines 472–484.

**Concrete counterexample:**

1. Start the script with its intended arguments and writable stdout/stderr.
2. Press Ctrl-C while `from upms.backup import _snapshot_config` is executing.
3. The import handler catches `Exception`, but `KeyboardInterrupt` derives directly from `BaseException`.
4. `main()` has not started, so its last boundary cannot help.
5. The process emits an uncaught traceback containing source paths instead of the promised sanitized JSON.

The exception hierarchy is explicit in the [Python exception documentation](https://docs.python.org/3/library/exceptions.html#KeyboardInterrupt).

This is a startup path-disclosure/result-format defect. No credential read is needed for the counterexample, and it does not establish token disclosure.

**Bounded repair:** Move the writer import into the guarded operational path, or handle its interruption explicitly and carry a fixed failure reason into reporting. Add a test that interrupts the import itself; patching `rclone_version` after successful module loading cannot cover it.

The broader output claim also needs an explicit boundary: argument parsing at lines 420–429 and JSON emission at line 436 remain outside the operational `try`. Ordinary argument errors use argparse’s textual diagnostics, and interruption during reporting is not covered. Either cover the intended supported cases or state those startup/reporting exclusions precisely. SIGKILL, power loss and unwritable stdout are not the only exclusions in the present implementation.

### F-P15-R03 — Medium, open lifecycle/evidence gap: `subprocess.run` does not guarantee the claimed reap on interruption

**Location:** `probes/gate0/p15_refresh_token.py:221–229`. Available runtime source: `.dev/env/lib/python3.12/subprocess.py:548–568, 1092–1118, 1210–1223`. Test gap: `test_p15_refresh_token.py:458–470`.

**Concrete counterexample to the stated guarantee:**

1. The parent receives `KeyboardInterrupt` while a launched child has not exited.
2. `communicate()` permits a brief wait and sets `_sigint_wait_secs` to zero.
3. That wait expires.
4. `run()` requests a kill and re-raises.
5. `Popen.__exit__`, seeing `KeyboardInterrupt` and the zero wait allowance, returns without the normal final `wait()`.

The probe can consequently enter observation without having synchronously confirmed termination and reaped the child. A nonblocking destructor poll is not that guarantee. The available local source and tagged [CPython 3.12 subprocess source](https://raw.githubusercontent.com/python/cpython/v3.12.0/Lib/subprocess.py) contain this control flow.

**Bounded repair:** If final observation requires confirmed child termination, retain the `Popen` handle and explicitly terminate and wait before observing. If termination cannot be confirmed, report that limitation, retain the copies and preserve any already established Fail.

The existing test raises before B’s real `listing()` implementation launches a process. It checks orchestration after an exception, not actual child termination.

This finding disproves the “kills and reaps” assurance. **I did not demonstrate a late credential write or credential loss, and this finding does not independently determine the NO-PASS.** Those stronger outcomes remain untested.

## 4. Disposition of the original findings

| Finding | Disposition |
| --- | --- |
| **F-P15-01** | **Closed for the original counterexample, by source inspection.** Cleanup requires explicit reconnection confirmation, a changed original digest and a successful original listing before removing exchange-bearing copies. The new test explicitly demonstrates cached access and checks both refusal gates. This relies on a truthful confirmation of completed reconnection against the exact configuration and remote; digest inequality alone is not proof of reconnection. |
| **F-P15-02** | **Partially repaired; remains open.** Failure during the exchanges now leads to final observation, and the original interrupted-B trajectory is addressed. F-P15-R01 shows that observation failure can still discard a known replacement. F-P15-R03 limits the claimed child-lifecycle assurance. |
| **F-P15-03** | **Closed within the stated private-directory, single-invocation scope.** Selection checks configuration real path and remote. Other and unidentified directories are retained and prevent `done: true`. Enumeration failure is unknown for both commands. The corresponding source tests discriminate the original wrong-target cases. |
| **F-P15-04** | **Partially repaired; remains open.** Version discovery and operational cleanup now have sanitized handlers. Import interruption still escapes, and the claim exceeds the actual startup/reporting boundary; see F-P15-R02. |

These are review dispositions, not independently executed test results.

## 5. Measurement path, tests and remaining limits

I found no new ordinary-path false Pass in the inspected changes:

- Both copies still use the archive writer’s actual `_snapshot_config`.
- Both are checked against the starting digest before the expiry rewrite.
- The exchanges remain A then B, using separate configurations and the writer’s PATH-only environment.
- Pass still requires both successful listings, affirmative write-backs, unchanged refresh tokens and an unchanged original.
- The exchange-start flag is written for both copies before either listing begins. A failure between those writes precedes all exchanges.
- Cleanup does not refresh A or B.
- Failed removal after Pass is now accompanied by a manual-removal instruction.
- The shared private writer attempts to unlink its temporary file when writing or replacement fails.

The source contains **37 tests**. The reported “37 tests, OK” and five mutant outcomes remain **author-reported evidence**, not reproduced results. The surviving version-discovery mutant is consistent with the outer fallback handling that particular pre-exchange interruption. It does not establish equivalent handling after observations exist or before `main()` begins.

The tests provide useful coverage of the repaired cleanup gates and original interruption trajectory. They do not establish actual signal delivery, child termination, import interruption or failures during final observation. The fake remains a controlled model, not evidence of Google or rclone behavior.

The disclosed measurement limits remain valid: final persisted tokens rather than response bodies; no proof of exactly two token requests; conservative access-token comparison; final-only original-digest comparison; an unpinned version string; isolated invocation; and L-P058-01. Private stderr and run records must remain outside published evidence.

I did not independently repeat the previous review’s rclone-source analysis. This revision assessment checks the unchanged measurement path against the bound predecessor and profile; it does not newly qualify the installed binary, provider account or live recovery.

## 6. Decision

**NO-PASS for running this script revision once against the owner’s `upms-gdrive:` remote.**

The decision rests on two concrete remaining counterexamples:

1. A replacement already recorded by final observation can be returned as Inconclusive after a subsequent interruption.
2. Interruption during the supposedly guarded writer import can still emit a traceback and machine paths.

The destructive-cleanup defects have been materially repaired. The remaining work is bounded to preserving accumulated observations and accurately implementing or limiting the exception boundary. No upstream scientific or numerical redesign is required.

This is not a P-15 provider result, Gate 0 judgment, rejection of profile 0.58 or deployment decision.

## 7. Reviewer disclosures and fresh tension search

**Material findings:** F-P15-R01 and F-P15-R02 are blocking implementation findings. F-P15-R03 is an open lifecycle/evidence gap with the narrower significance stated above. No new material scientific or numerical finding was established.

**Realized results:** I produced read-only file-hash and source-comparison results and prepared this execution-review record. I reviewed the author’s summarized test and mutation outcomes as attributed reports. I produced or ran no probe, test, mutant, provider or recovery result.

The examined envelope covers the two subject revisions, tests, relevant backup helpers, profile procedure, selected authority records, Python interruption semantics and recorded tensions. Materially unexamined areas include live credentials, actual provider responses, installed-binary behavior, real signal/fault injection, complete raw test/mutation evidence and archive/restore qualification. Materiality was assessed against credential preservation, output confinement and truthful outcome classification.

**Variants:** Yes, at documentary level: two script revisions and two corresponding test revisions were compared, plus alternative logical failure trajectories. I created and executed zero variants. The author reports five mutants; I did not inspect their concrete artifacts or independently verify their outcomes. Earlier author trial and selection history is unknown. There was no reviewer empirical selection or held-out-data reuse.

### Search beyond the previous reviews

I freshly searched local `workplans/`, `history/` and `src/upms/README.md` for current and predecessor D1/D2 revision identities—D1 1.20–1.22 and D2 1.3/1.7–1.11—and identifiers including F-31, V4-20c, F-D122-01, F625-01, SC-P6-01, TE-R11, TE-R17, V4-12, V4-15 and F621-01. Discovery matched 556 files; that is not a claim to have read all of them.

I inspected relevant current-owner passages, ratifications, the core 6.25 findings ledger, core 6.26 review, D1 1.22 review and semantic history.

| Authority binding / tension | Recorded entries and asserters |
| --- | --- |
| **D1 1.22 §0.1 — F-D122-01** | Astra records nonblocking historical-predecessor labeling debt. The owner ratification, recorded by Claude, carries it to the next D1 revision. |
| **D2 1.11 §2 — F625-01** | Astra’s ledger records the omitted model-token unit. Owner D-135, recorded by Claude, retains editorial debt while the defining equation governs. |
| **D1 propagation and terminal warrants — TE-R11, TE-R17, V4-12** | Astra’s ledger and core 6.26 review retain open scope. Owner D-148, recorded by Claude, defers the capabilities and requires D1 reopening before reliance. Deferral is not technical closure. |
| **SSDS exchange — V4-15** | Astra’s ledger retains the mapping obligation. Owner D-149, recorded by Claude, defers it to the integrating slice. |
| **Retrieval oracle — F621-01** | Astra’s ledger records the T148 defect; the core 6.26 review records candidate-text closure, followed by owner ratification. This does not establish runtime qualification. |
| **D2/D3 context allocation — SC-P6-01** | The ledger and core 6.25/D2 1.11 ratification record an owner-decided design response while retaining operational evidence obligations. |

D1 F-31’s restore-incompleteness disclosure, D1 §15’s open scientific questions and D2 §14’s evaluation obligations remain applicable. This probe review supplies no closure for them. No additional unraised D1/D2 tension changing this bounded decision was found in the inspected material.

No initialized PEM root or separate local issue home was found; `.github/` was absent. Tool discovery found no suitable connected issue-search capability. External issue trackers, original owner conversations and complete historical evidence chains were not accessed. Asserter identities above are attributed from record contents, not inferred from writing accounts.

Memory supplied review-discipline guidance only. Current findings and authority bindings were checked against the repository.

