# UPMS Slice 1a-core Increment 13b Review (Astra)

## 1. Reviewer and binding

**Reviewer:** Astra, OpenAI GPT-6 family, through the Codex harness.  
**Date:** 23 November 2026.  
**Governing protocol:** SSDP **7.2.1**, explicitly assigned by the approved workplan.

This is the **additional, same-family review**: Sol and I share the OpenAI family. It does not satisfy the outside-family review requirement. I read the implementation reports and therefore claim neither blindness nor freedom from common-mode error.

**Candidate:** `77f86d426f140d08425293c44abb4476eb5ae894`  
**Baseline:** `def7a8cb98abc50632fb2cdef2ad130b561ce237`

I inspected the 25-file change, reconstructed the relevant contracts, traced affected callers and consumers, and checked the tests and mutation definitions statically. I created, changed, renamed and deleted no files; ran no tests; and launched no agents. The candidate worktree remained clean.

**Decision: NO-PASS within the stated scope**, based on the concrete history counterexamples below. Sol’s evidence-contract challenge is also sustained.

## 2. Files and hashes checked

All **42 supplied hashes matched**, including a final recheck. The worktree’s repository instructions and four governing specification/workplan files are byte-identical to the corresponding main-checkout files.

For compactness:

- `W/` means `workplans/active/`.
- `S/` means `.dev/wt13b/src/upms/`.
- `T/` means `.dev/wt13b/tests/`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Slice_1a_Core_Increment_13a_Fourth_Repairs_Claude_Review.md` | `24def5fb6b8276c02500f985096faa42f2eed919b63aa9c839ff70f8d2273446` |
| `.dev/runs/s13b/brief.md` | `320dac8b352d5d3702ff462bcbb2f6ba932156c9d86e1f952d58e4f9f1c5f4b9` |
| `.dev/runs/s13b/report.md` | `a7c63b320e88adef58e7de4c7e7344bc9ce8db11b5ee8ca2caee9c620142f4d0` |
| `.dev/runs/s13bf/brief.md` | `2e1db2af224e94b7af5406ea66d871bf64b3ffa8caa51e9ab5c0199dedcee377` |
| `.dev/runs/s13bf/report.md` | `9eaa6da5eae080631d3d4cac79a6b1100a1fe94f4e02431e587a25e3702d0f05` |
| `.dev/runs/s13bf2/brief.md` | `8d10ef93f282f982def70b051733340d1c0d7f79337e350a022327e6416ec67b` |
| `.dev/runs/s13bf2/report.md` | `11b719181727ffa9d7bce88d594c95b2d629df5777f5123723cbb94adb11919d` |
| `S/README.md` | `3aa2a288382ea38c00ae13b04c69cf86f3ddfebf4bfac2b9b8d2ea648b9145c1` |
| `S/authz.py` | `cff04b6daa160ec73f689d6a019a740e3621d196508b811897e7c1defc6f2d33` |
| `S/cli.py` | `435fb5dfb72b905e6d6d87e3cc36a5ab1e96320d896fa4fbe236f1dc84230d90` |
| `S/coordination.py` | `a12345e8eb97145154abb1299b067fde9469540a978b100418433bfb51b7d757` |
| `S/daemon.py` | `53dc7cfe6073e92b2aa05940fc37f2c9a2672ed67598d569cd018e26fe723146` |
| `S/db/migrate.py` | `0977bbcd8ac8dd210e782b04347f71208b8220ddcbad0fc30a373646d4035cfe` |
| `S/db/migrations/0014_lifecycle.sql` | `9c0d5c4088ef594d254e6ee8eb52beb1f0e919ce64e883be3b8312b53b298780` |
| `S/delivery.py` | `9e92505a59496009b685ff5fd2f736010ddb61f83251be97b63a8af6ebaf90d7` |
| `S/history.py` | `d4f6fa14e7aedabd1e7a7e2564cae176ebb26f70de90ec72f9b9ea4f1d7cacff` |
| `S/keys.py` | `15527e3cb74ae214fdfd24f06a067c33be15f2509bb96e7d0c0c40312dba910b` |
| `S/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `S/lifecycle.py` | `efd29754607c27e096ac0e18b4faf6cdde1748978310ac8b8759464dc7963833` |
| `S/logged.py` | `5c4937df4f0a4c013ca119d545878f274a875db524b4d6e72f5726c50f08a727` |
| `S/mcp.py` | `c1c3728478817b4d3518ae114f8f92362c9d9787f2fe0150c86ad3e3598e734c` |
| `S/overview.py` | `c899d5a64d369b45967b64872b44c9573291e4c3ce8bcd89188ae42a137ab953` |
| `S/reads.py` | `e0f3c122eac7132d83f6b2bc62895a6d95b75acaccdd1d970f92d6578b7ea2e1` |
| `S/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |
| `S/restore.py` | `14fd7b382d929caa7c42af1866ead99461aab96844a0439024284e5b7c1413f1` |
| `T/README.md` | `fac94b0675894cea31ec3dba60d0a2990f0bd717d23e64016ef93924075c7988` |
| `T/review_mutants.py` | `f62f5d219d23ff27eb0e8aa7281ca70e8b72ac6c56a86c43503ffe23748694dd` |
| `T/test_index_e2.py` | `07b4dd92997cf8a86f955dfb3959b2f968363b79d2cd37cd341f2627a3080aff` |
| `T/test_lifecycle.py` | `922eec2436c6638f35e24c4953be86476ae726f42704c138a53aeb8de9bdf428` |
| `T/test_migrate.py` | `a71a312e58dfa954d9f9a43759932322e51e1cbac3980d5787654f1d11cd90e3` |
| `T/test_overview.py` | `954a5a24c01028a216a056138807073f4173fa4d1b9b1ff5b9c7aded17b05c4b` |
| `T/test_skeleton.py` | `c8c4ade5e868c6e13b3ae37aaf91b64c1e9639b4aec9096efd6a84909efe9deb` |
| `S/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` |
| `S/rendering.py` | `d33f9c389b4c01df4518b94a2c80319caeaa37633728b847bf17d87899dbc3da` |
| `S/e2.py` | `f1530ea70d53563da2b2762c26d0e70b02e4979fb4e2870755edc4fa7a04f465` |
| `S/index.py` | `5b44571a12c1e3bcfeef83e3c596a87eb540bf9281aabf58952254c958fa0804` |
| `S/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |

Additional files hashed during authority and tension checks:

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_13b.md` | `b5594e9be4ed9c049a611c8d4478d72c8b57620266c73a4d11aa8328a3d41632` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `W/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |

## 3. SERIOUS CHALLENGE

### SC-I13B-A01 — Sustained: V-12 contradicts ordinary startup recovery

**Owner:** D4 evidence specification, reconciled with D4 recovery semantics.

**Locations:** evidence 1.53, V-12, line 237; D4 0.51 §14.2; `S/README.md:366`; `T/test_lifecycle.py:344–366`.

**Concrete trajectory:**

1. A redaction’s protected replacement is staged and its operation entry becomes durable.
2. Execution fails at `commit.mid_canonical_transaction`, after replacement insertion but before the control and fence.
3. PostgreSQL rolls back the transaction: neither replacement nor barrier is canonical.
4. Ordinary startup finds the authenticated unresolved operation, intact stage and unchanged preconditions.
5. D4 §14.2 requires steps 3 and 4 of its protocol to run. The replacement and barrier consequently become canonical together.

V-12 instead says **neither is present after restart**. Both requirements cannot hold for this trajectory.

**Disposition of Sol’s challenge:** sustained. The fixture’s distinction between rollback before recovery and successful replay after recovery is consistent with §14.2, but does not satisfy V-12 literally. An implementation reading cannot amend the accepted evidence oracle.

**Bounded resolution:** revise the evidence owner to distinguish:

- rollback inspection before operation replay: neither half;
- completed ordinary recovery with surviving prerequisites: both halves, atomically;
- recovery with failed prerequisites: the applicable void outcome, without a partial replacement/barrier pair.

The revised evidence should retain a genuine split-transaction negative case. This review does not ratify that revision or close the challenge.

The inherited registry-membership challenge **SC-I13A-A01** also remains open, as the baseline review and reading I-120 state.

## 4. Findings

The following are **static counterexamples**, not reproduced runtime failures.

### F-I13B-A01 — High, blocking: history releases decision text without mandatory qualifications

**Locations:** [history.py:128](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt13b/src/upms/history.py:128), especially lines 128–138 and 195–198; `S/README.md:701`.

**Contract:** D4 §12.1 requires decision status and the applicable interpretation, withdrawn-basis and evidential-route labels in projections. D4 §21 carries the owner’s acceptance of these surfaces under D-123.

**Counterexample:**

1. Record a `reported` outcome decision citing a rendering.
2. Correct the decision’s value, producing another revision.
3. Call `get_history` on its logical identity with `detail: full`.

`_body` returns only the coordination document’s `value`. `_revisions` wraps it with generic revision metadata and lifecycle status. Neither revision receives its decision status, decider/authority/purpose presentation, interpretation label or “evidential routes: none recorded in Slice 1” qualification.

The corresponding withdrawn-basis trajectory also loses “cites a withdrawn record.” The returned lifecycle status `active` is not a substitute for decision status `reported`.

The README explicitly defers decision projection in history to increment 11. That deferral does not protect this newly implemented endpoint, which already releases decision values.

**Bounded repair:** use the existing decision-qualification owner when history releases a decision body or changed text, with the supporting revisions included in release accounting. Alternatively, explicitly restrict this increment’s history content to supported record kinds and report that limitation rather than returning unqualified decision text. Add history-specific checks for reported interpretations and withdrawn bases.

### F-I13B-A02 — Medium, blocking: unavailable historical payloads disappear without an availability statement

**Locations:** [history.py:176](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt13b/src/upms/history.py:176), especially lines 199–202; lines 129–138 and 104–108.

**Contract:** D4 §10.8 defines `full` history as whole revisions. D4 §21 requires inspection of unavailable material; D1 Definition 16.5 and F-49 require material availability limitations to remain visible.

**Counterexample:**

1. A readable, active event has a canonical revision, but its payload and recoverable staged copy are unavailable.
2. Request its history with `detail: full`.
3. `_body` catches `payload_unavailable` and returns `None`.
4. `_revisions` omits `text`, without adding an availability field.
5. If the revision list fits one page, `get` returns `status: complete`, `detail: full`, and zero remaining rows.

The caller receives no indication that a requested whole revision could not be read. An excerpt comparison similarly converts the unavailable side into `null` without explaining why.

**Bounded repair:** preserve a typed per-revision availability result, distinguish unavailable payload from deliberate redaction withholding, and expose missing comparison sides accordingly. A typed refusal is also sufficient. Add an unavailable-object or unavailable-key fixture through the history endpoint.

### F-I13B-A03 — Medium, nonblocking evidence limitation: two mutants test failpoint placement more narrowly than their labels suggest

**Locations:** [review_mutants.py:2285](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt13b/tests/review_mutants.py:2285), lines 2285–2295; `T/test_lifecycle.py:344–366`.

- `c13b_before_stage_validation` removes `redact.after_stage`. Its kill demonstrates that the fixture requires that interruption. It does not independently demonstrate validation-before-staging.
- `c13b_redaction_failpoint_after_commit` moves the interruption to `finish`. Both replacement and barrier remain in one transaction; the mutant commits both before failing. Its kill distinguishes a precommit interruption from a postcommit interruption, but does not realize V-12’s specified **two-transaction** fault.

**Concrete distinction:** a wholly atomic implementation with its test hook moved after commit is killed by the latter mutant. Thus that kill alone cannot establish discrimination against separately committed replacement and barrier transactions.

**Bounded repair:** narrow these mutation claims to what they establish and add the actual split-transaction negative case when reconciling V-12. The production code’s transaction structure remains useful static evidence; these mutant kills cannot replace the stronger negative evidence.

## 5. Readings and scope disposition

### New readings

| Reading | Disposition |
| --- | --- |
| **I-122** | Protected staging, logical identity preservation and transaction structure are supported by inspection. Its ordinary-restart interpretation is consistent with D4 §14.2, subject to SC-I13B-A01. Language-tag correction remains an explicitly open boundary. |
| **I-123** | Supported statically for the implemented routes: append-only suppression controls, proactive-only fencing, stored cutoff reuse and immediate eligibility filtering. Runtime concurrency and regression conditions remain outstanding. |
| **I-124** | **Not accepted as a sufficient account of history:** F-I13B-A01 and A02 expose missing qualifications and unavailable-body reporting. Locator-only rendering evidence and restore coverage remain stated limits. |
| **I-125** | Supported for the inspected overview/targeted coordination projection: historical interpretation labels use readable metadata dependencies, and author retractions qualify cited bases. It does not establish the same property in history; A01 applies. |
| **I-126** | A development sizing observation only. The schema compression and procedure guidance are visible in the diff. Pinned-tokenizer and real-client behavior remain unverified. |
| **I-127** | Sustained as SC-I13B-A01, not dispositioned away by the implementation fixture. |

### Implemented branches and remaining limits

| Area | Review disposition |
| --- | --- |
| **T02(a–d), X15, I-2(b), V-59** | The source uses the existing serialized fence and sender-state machinery. The scripted and Unix fixtures inspect output/right states at meaningful boundaries. I found no additional concrete barrier-acknowledgment counterexample in these paths. Unix execution and real-client qualification remain unverified. |
| **GRANT-1 correct/redact, X2, V-18** | Target authorization precedes `_current`; the fixtures distinguish own-session, direct-entry and other-session records, and widen the grant before retrying. This is bounded static support, not an executed result. |
| **SUPP-1** | Existing proactive context/overview paths, explicit expansion, history status and lifting are represented. Explicit committed rights are retained while proactive rights are fenced. Search-intent branches remain at increment 11. |
| **T04 redaction** | UTF-8 validation, retained-byte copying, offset mapping, protected staging and common canonical transaction are visible. SC-I13B-A01 and A03 limit the interruption evidence. Purge and old-backup restore are deferred. |
| **OV2 / T36** | Correction/redaction eligibility and regeneration paths are present. The repaired recent-event query excludes renderings; the grant-narrowing test now holds the page containing the target. Delete branches remain deferred. |
| **HIST-1** | The event fixture checks two corrections, redaction replacement links, readable old text and a private declaration endpoint. It does not cover A01 or A02. **This surface is not ready.** |
| **T55 / T150 correction branches** | Coordination supersession and checkpoint replacement are exercised by the written fixtures. This does not close the broader cases or decision-history obligations. |
| **CH-3 / V-11** | Real controls exercise retirement over published E1/E2 data and replacement visibility. This is not rendering-vector or physical-purge evidence; those remain deferred. |
| **Regression** | I inspected changes in authorization, delivery, release, logging, restore handlers, key guards, lexical eligibility, projections and front ends. No full regression execution was performed or inferred. |

The deferred deletion/purge, retrieval-intent and real-Codex branches remain outside this review’s pass boundary. Under workplan §4.1, **no complete case closes here**.

## 6. Tests, mutants and reported runs

I independently verified **29 `c13b_` definitions**, with exactly one occurrence of every replacement anchor in the pinned source. I did not run the mutant harness or reproduce the reported 539-definition preflight.

For the other **27 mutants**, their named tests contain assertions relevant to the local contract changes they introduce. A qualifying kill must still be the intended semantic assertion failure on a passing control run, rather than an import, setup, SQL or unrelated failure. F-I13B-A03 supplies the narrower interpretation of the remaining two.

The written tests provide useful coverage, particularly:

- byte-for-byte absence of the target after an unsent right is fenced;
- timeout followed by retry against the committed barrier;
- process-exit and control-loss distinctions;
- authorization before stale-revision disclosure;
- exact retained bytes and offsets;
- history revision pairs and private endpoints;
- real lifecycle controls over existing E1/E2 segments.

They omit the two history counterexamples found here. The T04 interruption fixture also uses an injected exception followed by restart; it is not, by itself, evidence for every physical crash or durability failure.

The **190 tests, OK, five skipped**, the **112 offline tests**, and the reported mutant outcomes remain supplied results, not results independently reproduced here. I reviewed the failure tracebacks and repair reports. The full-suite, Unix and intended-mutant-run conditions remain owed; passing them would not automatically resolve A01, A02 or the evidence challenge.

## 7. Decision and disclosures

**NO-PASS for increment 13b within its stated scope.**

The decisive counterexamples are:

1. a full-history read of a corrected reported decision loses its mandatory qualifications;
2. a full-history read silently omits an unavailable event body while reporting completion.

Both occur on the new history surface. They warrant bounded D4 repair or an explicit, enforced scope restriction. SC-I13B-A01 additionally requires evidence-owner reconciliation. This decision neither accepts implementation nor authorizes integration, deployment or case closure.

**Material findings:** SC-I13B-A01 and F-I13B-A01–A03 above. No scientific empirical finding was established.

**Realized results and null envelope:** I produced no runtime or scientific result. I reviewed supplied software-test summaries and failure traces and prepared this technical review evidence. The examined envelope was the pinned contracts, baseline-to-candidate change, selected adjacent owners, test assertions, mutation definitions and reported repair lineage. It excluded execution, raw success-run verification, live PostgreSQL behavior, actual sender timing, full regression, resource qualification, purge, old-backup redaction restore and real Codex integration.

**Variants:** yes, statically. I compared the baseline and candidate and examined 29 deliberate mutation definitions. I also reviewed reports of two repair rounds; their exact intermediate source states were not independently reconstructed. These are not 31 executed trials. I ran no parameter/model search, selected no implementation survivor and used no held-out data. Earlier development selection history remains bounded by the supplied reports.

**Recorded-tension search:** I checked the current D1 1.22 and D2 1.11 bindings and ratifications; searched local workplans and semantic history using the owner identities and terms including `F-3b`, `F-49`, history, unavailable payloads, withdrawal and recovery; and inspected relevant entries in the core 6.25 closure ledger and subsequent owner records.

The inspected entries include:

- **R64-03**, recorded **closed** by Astra’s ledger against D1 F-3b/core §6.9 through the withdrawn-basis label. A01 is a failure to carry that accepted protection into this implementation surface.
- **TE-R09 / TE-R20**, recorded **closed** in that ledger with explicit reconstruction/availability limits. A02 does not reopen their documentary disposition; it identifies missing implementation disclosure.
- **F625-01**, recorded **owner-decided/editorial debt** under D-135 and retained by D-182.
- **F-D122-01**, recorded as nonblocking editorial debt in the D1 review and carried by its ratification and D-182.
- **SC-P6-01**, recorded as owner-decided at the authority level, with runtime obligations still owed; D-182 retains those obligations at Gate 1a-core.

These statuses are the records’ entries, not new closures by me. The ledger’s content-stated asserter is Astra; the ratification/decision records state owner decisions recorded by Claude. I did not authenticate the original owner conversations. D1 §15 and D2 §14 retain their open empirical and qualification questions.

The native GitHub issue query failed with `error connecting to api.github.com`. Native issues, unmatched terminology and a complete historical tension audit therefore remain coverage limits. No new contradiction in D1 or D2 was established within the inspected scope.

**Persistence:** this message is the requested review record. No repository record was written; incorporation into an authorized review home remains with the coordinator.

