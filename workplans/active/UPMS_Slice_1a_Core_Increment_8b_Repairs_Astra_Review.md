# UPMS Slice 1a-core Increment 8b Repairs Review (Astra)

## 1. Reviewer, authority and scope

**Reviewer:** Codex, OpenAI GPT-6 family. GPT-6 Astra is the model designation requested by this handoff; the exact backend subtype is not independently attested in this session.  
**Harness:** Codex with read-only shell tools.  
**Date:** 23 November 2026.  
**Governing protocol:** SSDP **7.2.1**, explicitly assigned by workplan candidate 4.

This review uses the software-design skill’s independent implementation-review procedure. The implementation author is Claude, Anthropic family. This reviewer is outside that family, but shares the prior OpenAI review lineage and its possible common-mode errors. No subagents were used.

Scope: the repaired increment 8b, its first review, D4 0.51, accepted core 6.29 and retrieval annex 6.28, evidence 1.53, profile 0.60, and workplan candidate 4 under D-183. This is a static review of implementation and submitted evidence. **No tests were run and no files were changed.** The final response is the review record for the harness to save.

## 2. Files and hashes

All **41 supplied hashes match** the files inspected. A final package recheck also matched. Hash verification identifies the inputs; it does not establish their correctness.

### Supplied package

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f  workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md
9cd78ed53c32b82f44a819a1e4f3bddf38f368b0b7db42a5bbe0aa678cd8288c  workplans/active/UPMS_Owner_Decisions_Gate0_Readiness_2026-11-22.md
15de411527c97c17901c3218fd9515b665eff6f81732249d49019e789bbbeb19  workplans/active/UPMS_Slice_1a_Core_Increment_8b_Astra_Review.md
c512790f5609e6712be9245717bc7296b95acde48bd13e0cb20339a9a729cbfd  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_8b.md
12cd1fdb292bc1d1a03191dc132be745c05e56123b6fc14d495ed33066b5fb50  src/upms/README.md
2390afde234444c070fe62c9dd804b0a5739d6d6a25dd6e21d83c5dbd6f718d5  src/upms/reads.py
fdef29fb09985573a7052e88c4fe05dc39063d875e7f8c4b24d1b6a0ac4fd997  src/upms/authz.py
316a7578a2b555ce461a2602c7786c2ab9c76f39e148c52e51a6608e864c2dd0  src/upms/release.py
628cf329f2a1f2d49c1293cb24710f5d7b9a2a567c82e37d014358546477627e  src/upms/capture.py
8b10eff738453eaaf8cd8ed53fcf4a4d1410ff5c1878028fe0e608015b83c026  src/upms/delivery.py
e5fbb154a677ea4c1dfddc0c266698a001b5b2e39fa35a3e75b316593f37c81f  src/upms/mcp.py
1b55a45d109611e236089c80565bdd8f2effca5db1fc88ec7cbe8d2cc001f7b8  src/upms/daemon.py
3b3920c055bac78a138c4425c9b21fc4fe826e69e58d66ac75be44d7a886dc94  src/upms/db/migrations/0007_release_accounting.sql
87bc314d6fc4ab2469ec143c30d8848778d2fb6c8a2489a461901b7b56de2693  src/upms/db/migrations/0003_restore.sql
6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05  src/upms/refsize.py
5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6  src/upms/tokens.py
2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15  src/upms/committer.py
835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845  src/upms/restore.py
7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512  src/upms/sessions.py
e53e286f6df7cb078871c9a36c5c8e6c59ae9c16663943b3a733b0c09c6a3e67  src/upms/client.py
934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c  src/upms/errors.py
83213ed89da851f0d22182dde52807ed8cf3d8088607cb3c50ff814fe09a8946  tests/test_skeleton.py
cdc9f9720e5286e45e8ce630c351633620f45e0ea79cd12fd48050bea8232763  tests/test_daemon.py
21acceb19fbfb28a4e536f89b7d26dc16ccd23514316cf9a3b30860b6683694b  tests/test_restore.py
43644552495bb42e2e87244f0161eb4b5b4977adc3387075d523b3d6455706ce  tests/test_capture.py
bb2dbf1a49e21f27fa9f5608e550074ac1da2849492ad30c878375f6ad494ae8  tests/review_mutants.py
7295961086cb6aecbabdee0def1e985aa369046409c8edb316c1b293628ec91b  tests/review_mutants_result_increment_8b.md
2eabc3d10af1b3e2ac0750131e570c2fa17785da941d7b0ee9e259564a6f512f  tests/review_mutants_result_increment_8b_repair1.md
a12cb1d1c97ed86997d6a9ef834ccd4ad9f61aed67ea48f44066c9ef8bd83428  tests/devcheck_codex.py
268829dd2e7c8404a0f657d6bf5e97f8e03ea6aba192834b0ef9ed226a39008c  tests/devcheck_result_increment_8b.json
df61b1ac9ed553e135d96c8b3ba94ac9287636eea5393d4dd3d908ac0d35d057  tests/devcheck_result_increment_8b_repair1.json
9b25e084893f3009e6abd744862b19219df3b210a451cdcca4e94b5e3c9ca22e  workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_2026-11-22.md
b6022b010b0e7a10a1e0779601fdbeb23515fec6b117781d1def3b147d362501  workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_Repair1_2026-11-23.md
b60e4b89abd5371e9caa0998d7d90a7071fbc6a7f51228c21e9612a758cf381e  tests/README.md
85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3  tests/base.py
```

### Additional authority and history inspected

```text
72aa84a83d7fa2d0c30091d90b9ef5f2f11c459cfbc93ecc9901ada7adb81d7c  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_8b_Repairs.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9  workplans/active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md
ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89  workplans/active/UPMS_R19_R20_Item_Closure_Astra.md
2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51  workplans/active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md
90e1726cf2140b152f624aa30510bdfa3c8074470cae6471195e9d277253d3ea  workplans/README.md
d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a  history/SEMANTIC_EVOLUTION.md
```

The independently recomputed source-tree digest, using the runner’s documented path-and-byte algorithm without executing the runner, is:

```text
73616564946d2a0941bf4df6f8a46043b0c32b89771676414995f713082913ee
```

It matches the repaired mutant and development-check records.

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE to D1, D2 or D3 is established.**

The blocking findings below concern D4 implementation conformance. The accepted response and accounting contracts provide a sufficient repair target; no upstream redesign is needed.

The missing tokenizer, temporary neighboring-span excerpt, unobservable fallback process handle and deferred integration branches remain stated limits. They are not the basis of this NO-PASS.

## 4. Disposition of the first review

| Finding | Disposition |
| --- | --- |
| **F-I8B-01 — Restore containment** | **Closed for the reviewed implementation paths.** `target` calls `authz.require`; rights precede containment disclosure. Each eligibility read uses one read-only REPEATABLE READ snapshot. Continuations enter the same path. The release transaction uses `authz.readable`, and failure with `require_all=True` forces reassembly rather than sending the already assembled item. Sessions opened before the scope review remain excluded. |
| **F-I8B-02 — Inherited source classes** | **Closed.** The target carries canonical record classes independently of observed span classes. Both the item JSON and rendering retain the record classes. The new MCP-level test exercises an inherited X class with M-only spans. |
| **F-I8B-03 — Missing operation JSON** | **Partially repaired; remains blocking.** The operation JSON now exists, is transmitted and is counted with the rendering. However, it is not the complete contracted `MemoryResult`; see §4.1. |
| **F-I8B-04 — Unaccounted refusals** | **Original ordinary-argument counterexample repaired; universal accounting claim remains incomplete.** The nine submitted cases now reach daemon accounting. Send-control errors still escape through bare responses, including a second response after content has already been sent; see F-I8BR-01. |
| **I-81 — Process identity qualification** | **Accepted with the revised limits.** The production connection-close path starts exit observation only for a bound handle. The fallback and absent-handle paths leave uncertainty blocking. Idle loss detection and host-specific evidence remain limits, not demonstrated capabilities. |

### 4.1 F-I8B-03 residual — Medium, blocking: the JSON remains incomplete

**Locations:** `src/upms/reads.py:162–205`; `tests/test_skeleton.py:215–243`; reading I-82.

**Contract:** core 6.29 §10.3; accepted retrieval annex 6.28 R4, especially lines 62–93; D4 0.51 §10.5.

The repaired JSON omits, among other required fields:

- top-level `budget`, present in core §10.3;
- top-level `consequence_class`, added by R4;
- coverage dimensions `interpretation`, `impact_pending` and `objection_coverage`;
- required coverage members such as `capture.capture_extent` and `processing.by_version`.

The generic `availability: {"unavailable": 0}` also does not supply R4’s separate availability quantities. R4 expressly preserves existing meanings and maps every old coverage field without dropping any.

**Concrete counterexample:** save a short note and expand it successfully with ample allowance. The second MCP text item is the dictionary returned at `reads.py:183–205`. It has no `consequence_class`, `budget` or `coverage.interpretation`, regardless of input. A consumer implementing the accepted response contract cannot find those fields, even as nulls or explicit unevaluated values.

`processing.not_evaluated` is useful disclosure, but does not make those absent fields present. The envelope supplies some budget information; neither the serializer nor the contract establishes it as a replacement for all omitted `MemoryResult` fields.

The new “every field” test repeats this omission: its required-key list excludes `budget` and `consequence_class`, and it does not enumerate the complete R4 coverage structure. The JSON-present and JSON-sized mutants therefore do not discriminate this defect.

**Bounded repair:** reconcile the serializer and its test against core §10.3 **and R4**, preserving each required field. Populate facts available to `expand`; use null or explicit unevaluated states where appropriate. Do not invent assessments or implement deferred retrieval machinery merely to fill fields. Continue sizing the exact serialized result.

This is not a demand to finish increment 11. The existing increment already publishes the operation JSON and claims its complete contract.

## 5. New findings

### F-I8BR-01 — Medium, blocking: send-control errors escape accounting and can produce a second terminal response

**Locations:** `src/upms/mcp.py:186–188,230–236,243–247`; `src/upms/daemon.py:394–407`; `src/upms/release.py:279–294`; `src/upms/committer.py:327–333`; reading I-78.

**Concrete counterexample, before output:**

1. A valid expansion commits its release record and is handed to MCP.
2. Before `begin_send`, a successor committer takes over after lease expiry. The old daemon still has the established client connection.
3. The old committer’s `_begin` detects the changed generation and raises `UpmsError("fenced")`.
4. `op_begin_send` preserves that code.
5. MCP’s catch at lines 232–234 writes `{"error":"fenced"}` directly.

That refusal has no size-only entry. `fenced` is neither `release_unavailable` nor `release_revoked`, nor one of I-78’s stated pre-operation exceptions. The earlier release record describes the assembled content result; it is not an accounting entry for this replacement error.

**Concrete counterexample, after output:**

1. `begin_send` succeeds.
2. MCP writes and flushes the content-bearing tool result at line 235.
3. The generation changes before `end_send`.
4. `end_send` raises `fenced`.
5. The exception escapes `tool_call` and reaches `handle` at lines 186–188, which writes an additional JSON-RPC error for the **same request ID**.

The client has now received a successful tool result followed by another terminal response. The second response is unaccounted. A failed send acknowledgement cannot undo the first response.

These are source-derived failure trajectories, not executed experiments. No unauthorized content disclosure is established by them.

**Bounded repair:** distinguish operation-result construction from send-control completion. Before output, normalize inability to obtain send authorization to the documented release-failure response, preserving diagnostic detail internally. After output, handle failed `end_send` as a control/lifecycle failure without emitting another response for that request. Preserve the unresolved right and its exposure history conservatively. Add discriminating checks on both sides of the actual write.

**Limit versus repair:** lack of automatic recovery after takeover may be stated as a support limit. Emitting a second terminal response and claiming an exhaustive exception list that omits the first trajectory are concrete defects in the implemented send path.

### F-I8BR-02 — Low, nonblocking: tool argument names can collide with Python dispatch parameters

**Locations:** `src/upms/mcp.py:115–123,219,243–245`; `src/upms/client.py:54` (`Client.call`).

**Concrete counterexample:** after initialization, submit:

```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "method": "tools/call",
  "params": {
    "name": "upms_expand",
    "arguments": {"op": "anything"}
  }
}
```

`tool_args` preserves the dictionary. The call becomes:

```python
self._call("expand", **{"op": "anything"})
```

Python raises `TypeError` for multiple values of `op` before `_call` executes. Neither `tool_call` nor `handle` catches it. The daemon therefore never receives the arguments and cannot return its ordinary accounted `plan_invalid` refusal. The analogous `self` collision also exists.

**Bounded repair:** carry the argument dictionary as data across the MCP/client dispatch boundary, or make the transport parameters positional-only consistently at both layers. Keep UPMS argument validation in the daemon.

**Disposition:** this is a malformed-input robustness limit, not an accounting leak from a returned refusal or an authorization bypass. It does not independently determine this review’s verdict, but the claim that every argument object reaches the daemon needs this qualification until repaired.

## 6. Disposition of readings I-73 to I-82

| Reading | Disposition |
| --- | --- |
| **I-73 — Task allowance** | **Accept within development scope.** Admission checks the remaining allowance inside the serialized release transaction. No overdraw trajectory was established. Escalation remains unimplemented; values remain defaults awaiting the prescribed calibration/adoption sequence. |
| **I-74 — Pinned tokenizer** | **Accept as a limit.** Missing encoding prevents sized agent results; the stand-in is explicitly identified. No reference-token qualification follows. Nothing was fetched. |
| **I-75 — MCP framing** | **Partially accept.** The three rendered texts pass through unchanged, and the actual content write is bracketed. F-I8B-03’s residual and F-I8BR-01 prevent complete response conformance. F-I8BR-02 qualifies argument forwarding. |
| **I-76 — `save_note`** | **Accept the inspected semantics.** M plus permitted R/X marks and prior group-release classes are retained; declarations and referents are checked transactionally. Moving part assembly into the daemon repairs the original front-end validation bypass. |
| **I-77 — Envelope** | **Accept the inspected sizing mechanism and cut-token repair, with coverage limits.** Both content texts are counted, and the selected serialized parts are reused. A cut result’s token survives in the operation JSON when `next_calls` is dropped. This does not establish every tokenizer/boundary case or optimal next-call selection. |
| **I-78 — Refusals** | **Partially accept.** The original semantic refusals are accounted. The claimed complete set of exceptions is false under F-I8BR-01. |
| **I-79 — Failpoints** | **Accept as development instrumentation.** The submitted rerun reports the intended release failpoint firing. No production qualification follows. |
| **I-80 — Expansion** | **Accept containment repair and the stated excerpt limit.** Eligibility is rechecked through the existing owner, including continuations and release commit. Neighboring spans remain the temporary implementation, not demonstrated enclosing-section/chunk conformance. |
| **I-81 — Send-owner process** | **Accept with stated limits.** Unbound or absent handles cannot settle uncertainty through the inspected production route. Idle supervision and cross-kernel behavior are not established. F-I8BR-01 separately concerns control-error handling. |
| **I-82 — `MemoryResult`** | **Partially accept; completeness claim rejected.** JSON transmission, canonical source classes, opaque snapshot and accounting are implemented. Required fields remain absent under F-I8B-03. |

## 7. Evidence, regression and limits

### What the static checks support

The containment repair reuses the existing authorization owner rather than creating another policy. `authz.require` checks ordinary visibility before revealing containment. The read snapshot contains eligibility, record metadata, spans and the observed tenant position. The final release check runs through the serialized committer and rejects an item that has become unreadable.

The continuation path re-enters current eligibility checks. I found no surviving version of the original containment or inherited-class counterexample in these paths.

The operation JSON contains identities, byte ranges, attribution, classes, coverage and opaque tokens rather than payload text. `C_ref` sums the exact operation JSON and rendering subsequently handed to MCP. The cut assembler retains the actual candidate strings whose sizes were checked, avoiding a fresh random token changing the selected size.

The shared capture pipeline retains direct-entry A/R behavior, optional direct-entry declarations, authenticated frames, quota and publication handling. The changed referent check narrows eligibility through containment; it does not remove the direct owner’s containment exception. Existing restore tests exercise actual restore containment and review, while the new expansion tests directly install containment. Their conjunction supports the repair mechanism, but is not an end-to-end restored-daemon/MCP experiment.

The bound-handle branch is guarded before starting the exit observer. No route through the inspected production connection-close handler aborts a right solely because an unbound handle reports exit. This does not qualify arbitrary callers of the internal `release.process_exited` primitive.

### Submitted execution evidence

The author reports:

- 405 suite tests, OK, six skipped;
- 69 owner-terminal daemon/skeleton tests, OK, one skipped;
- 27 repaired-round mutants killed by their intended tests;
- one repaired-source development attempt passing I-1 under conservative grouping and I-2(a).

I reviewed the submitted summaries, relevant test assertions, mutation mappings and development harness. **I did not reproduce those executions or independently inspect and rehash their raw logs/event streams.**

The rerun records three sessions in one conservative group, three note exposure edges, one content release and three size-only entries. Its failure trajectory records only `release_unavailable`, unchanged content-release count, absence of the planted text in the event stream, and a fired failpoint.

Those observations support the reported development trajectories. They do not discriminate the findings above. In particular:

- the “every field” oracle omits required fields;
- the send-owner tests cover revocation and connection loss, not the two typed control-error trajectories in F-I8BR-01;
- the malformed-argument cases do not cover dispatch-parameter collisions;
- the I-1 Boolean oracle does not itself require a successful expansion; the submitted tool list and release count provide that additional evidence for this run.

No evidence case closes under workplan §4.1. The relevant branches of T64, FRAME-1, T63, RETRY-1, S-4, TOKEN-1 and CM-1 through CM-8 remain partial implementation evidence. I-2(b), full retrieval, assembled integration, calibration and qualification retain their scheduled obligations.

## 8. Decision

**NO-PASS for increment 8b within its stated scope.**

The high-severity containment and source-class findings are repaired. The decision rests on two concrete remaining defects:

1. **F-I8B-03:** even an ordinary successful expansion omits required `MemoryResult` fields.
2. **F-I8BR-01:** committer fencing during send control can produce an unaccounted replacement error, or a second terminal response after the content result.

Both have bounded D4 repairs. Neither requires reopening accepted scientific or architectural authority.

This review closes no whole evidence case, accepts no implementation on the owner’s behalf, and authorizes no deployment.

## 9. Reviewer’s findings, null envelope, variants and tension search

**Material findings:** the residual F-I8B-03, blocking F-I8BR-01 and nonblocking F-I8BR-02. No new empirical scientific finding or new D1/D2 defect was established.

**Realized results and null envelope:** I produced no runtime results and ran no tests. I reviewed realized development and mutation-result summaries, reported suite outcomes, and the existing language-tagging timing record. I produced static conformance findings and review evidence.

The examined envelope covers authorization and containment, provenance-class disclosure, response serialization, exact-string accounting, task admission, continuation handling, send-control transitions, capture/restore interactions, and applicability of the submitted records. Materiality was judged by whether a discrepancy changes eligibility, provenance, accounted output, response interpretation or the client’s completed-operation state.

Materially unexamined areas include raw run streams, live database and socket execution, actual `o200k_base` counts, full restored-instance integration, every kernel/process failure interleaving, retrieval quality, calibration, latency, scale and complete historical D1/D2 adequacy. No global absence-of-defects claim is made.

**Variants:** I examined one repaired implementation, using the first review and first-round records for comparison. I created no implementation variants and made no outcome-based selection of a candidate. The evidence lineage reports three original development attempts and one repaired-source attempt: **four reported development attempts**, with harness and product changes disclosed in their records. The mutant records contain 20 original-round and 27 repaired-round executions; they overlap and are not 47 distinct mutant designs. The repaired round adds seven labels and repoints two existing mutations. No held-out data are reported for these checks. Additional author-side experimentation is unknown. No delegates were launched.

**Fresh tension search beyond the previous review:** I searched the current workplan index, semantic history, implementation/test mappings and the named finding/closure records for D1 1.22, D2 1.11, predecessor references, F-39, F-46, F-49, SC-D2110-01 and SC-P6-01. I reread the relevant current D1/D2 passages, their ratifications, the core-6.25 closure ledger, the R-19/R-20 follow-up and the language-tagging finding. This was a new bounded repository search, not reliance solely on the first 8b review’s conclusions.

| Record and recorded asserter | Binding and recorded dispositions retained |
| --- | --- |
| Core-6.25 closure ledger; Astra/OpenAI | Bound to D1 1.20, D2 1.11 and core 6.25. TE-R11, TE-R17, V4-12 and V4-15 remain recorded open for type-specific propagation, terminal-warrant and integration/vocabulary limits. |
| Same ledger and R-19/R-20 follow-up; Astra/OpenAI | The ledger records both open. The later item-level record supports R-19 closure while preserving D-39’s deferral. R-20 remains open, including residual rows 7b, 8, 9, S8 and S10. |
| D1-1.22 ratification; owner decision recorded by Claude | F-D122-01 remains editorial debt. F-39 permits only the stated identity-neutral author relations and still requires an accepted D2 realization before an author-aware method is enabled. |
| D2-1.11 ratification and closure ledger; owner decision recorded by Claude, technical assessment by Astra | SC-D2110-01 is recorded closed through separation of reference/model quantities. F625-01 remains owner-classified editorial debt under D-135. |
| SC-P6-01 dispositions and Gate-0 readiness decisions; owner decisions recorded by Claude | Tool-mediated mode answers the design issue; operational closure remains scheduled and unestablished by this increment. |
| Language-tagging cost finding; Claude/Opus 5.5 | Open against D4 capture/language tagging and core latency targets. Its single-host synthetic observations remain applicable as a warning about the shared capture path; this repair does not close or independently reproduce them. |

I found no additional unraised D1/D2 tension in that searched scope. The record contents supply the asserter identities; filesystem presence does not independently authenticate authorship or ratification. External issue trackers, original owner conversations and the complete historical evidence corpus were not searched.

Memory supplied historical review discipline only. Current authority, findings and hashes were rebound to repository files.

