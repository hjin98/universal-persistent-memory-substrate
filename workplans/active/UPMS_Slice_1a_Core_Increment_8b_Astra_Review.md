# UPMS Slice 1a-core Increment 8b Review (Astra)

## 1. Reviewer, harness, date and scope

- **Reviewer:** Codex, OpenAI family. Requested model: GPT-6 Astra (`gpt-6-astra`), as specified by the supplied invocation; backend routing was not independently verified.
- **Harness:** Codex, read-only shell inspection, hashing and static comparison.
- **Date:** 22 November 2026, America/Chicago.
- **Governing protocol:** SSDP **7.2.1**, explicitly assigned by implementation workplan candidate 4. The software-design skill supplied the independent implementation-review method.
- **Independence:** outside the Claude/Anthropic author family. This review is not blind and does not provide independent-family corroboration of earlier OpenAI reviews.
- **Boundary:** no files were created, changed, renamed or deleted. No tests, mutants, product processes or database operations were run. This response is the review record for the caller to save.

The reviewed implementation is HEAD `36eac04211d27eacfdb47ceb0b5e3c68f5403769`, compared with the recorded 8a PASS baseline, commit `7a9f17f`. The decision concerns **increment 8b within its stated scope**. D-183 approves the workplan; it does not accept this implementation. Workplan §4.1 permits no evidence-case closure here.

## 2. Files and hashes

All **43 supplied hashes matched**, including on the final recheck.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `workplans/active/UPMS_Owner_Decisions_Gate0_Readiness_2026-11-22.md` | `9cd78ed53c32b82f44a819a1e4f3bddf38f368b0b7db42a5bbe0aa678cd8288c` |
| `src/upms/README.md` | `f9fafd4435c208ac991d9587dc78d4fbdc0ffefcd86470736971615441649812` |
| `src/upms/db/migrations/0007_release_accounting.sql` | `3b3920c055bac78a138c4425c9b21fc4fe826e69e58d66ac75be44d7a886dc94` |
| `src/upms/db/migrate.py` | `fdc74245433ce276b03c9554d6b877c7e219a6cc308666eb6dbee792dc4186fa` |
| `src/upms/capture.py` | `4fa5666ea6cf7a13ea6ea73895c5f43e95e68b539abf415420caa50cd16e8317` |
| `src/upms/daemon.py` | `914a4514f2e3d6a1855be7b70c241e6b06675e4c686d8af302a6f7b1de8190dd` |
| `src/upms/delivery.py` | `db3dc2affb7dc375f2c82a3716e77aede87837f2c706a57935884c661bd39e06` |
| `src/upms/mcp.py` | `39ce6aedc872b1198e4de01e4ce861fc51c869510dda138fb3045af4529ffefa` |
| `src/upms/reads.py` | `e3e07a787124e287b4e90380a78a0cd5ebacc2f8ca7f62ecd7736374215bc548` |
| `src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` |
| `src/upms/release.py` | `0634f1318095ffc1db12d60a031ab5be20203ff9d7728c68891d1b3eabc41720` |
| `src/upms/tokens.py` | `5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6` |
| `src/upms/config.py` | `c559b2e67a35317da98585d3b4d01148cd19d69309ecb396b99136afb3a0c264` |
| `src/upms/client.py` | `e53e286f6df7cb078871c9a36c5c8e6c59ae9c16663943b3a733b0c09c6a3e67` |
| `src/upms/cli.py` | `e4f19d39e33b1bbc6ebad9adfe088c31a5ffa2fa2162131592661376c5a6ffd9` |
| `src/upms/protocol.py` | `1038637824406bc99e7b5aed38a1f0dd55794c6fcd5aba3ac7743531539e7873` |
| `src/upms/credentials.py` | `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7` |
| `src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` |
| `src/upms/canonical.py` | `c5324b29d2479acf384538fd295133217172b49a89641aef6ae26320296f0a0a` |
| `src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` |
| `src/upms/errors.py` | `934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c` |
| `src/upms/lang.py` | `ba9ba4b8e905ae61b9b4b3238e0338ad0fe216cb38a48630578b790319d4a810` |
| `tests/test_daemon.py` | `cdc9f9720e5286e45e8ce630c351633620f45e0ea79cd12fd48050bea8232763` |
| `tests/test_skeleton.py` | `e90586637a48fbe579dd1c0767780225235c71f7c39ade24da2e4808b5f71be3` |
| `tests/test_migrate.py` | `44b4cd05ea5c7749a33f95fc9ca26c0161aa75e3011439156e9904314161351e` |
| `tests/test_release.py` | `f6fd09bb29d620f157eb9cc2fa059f0e4a1d7074f8282735e0c2461fa0a79768` |
| `tests/test_capture.py` | `43644552495bb42e2e87244f0161eb4b5b4977adc3387075d523b3d6455706ce` |
| `tests/review_mutants.py` | `f1d9c59e87a4d28ec22a860b0668e938a5955dff1ded41bf8f17ebb38ba364ea` |
| `tests/review_mutants_result_increment_8b.md` | `7295961086cb6aecbabdee0def1e985aa369046409c8edb316c1b293628ec91b` |
| `tests/devcheck_codex.py` | `a12cb1d1c97ed86997d6a9ef834ccd4ad9f61aed67ea48f44066c9ef8bd83428` |
| `tests/devcheck_result_increment_8b.json` | `268829dd2e7c8404a0f657d6bf5e97f8e03ea6aba192834b0ef9ed226a39008c` |
| `tests/README.md` | `8a47417e1dce6e3ab61a4a3dc8a46c11815e71ab08802e0f3af76ed77de56462` |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_2026-11-22.md` | `9b25e084893f3009e6abd744862b19219df3b210a451cdcca4e94b5e3c9ca22e` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8a_Third_Repairs_Astra_Review.md` | `b94d9365229ed7126d373ba03a08d865935a91a08295c1b85a6e4ca8155f292e` |

The on-disk request, `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_8b.md`, hashes to `c512790f5609e6712be9245717bc7296b95acde48bd13e0cb20339a9a729cbfd`.

The independently recomputed source-tree digest, using the mutant runner’s path-and-byte rule without executing the runner, is:

`cdef31d487b1d0aa23ea676e6a7e6e39c6921a01dde3c820badd60e7eb66c938`

It matches both submitted development and mutant records.

### Additional authority and evidence

Document paths below are relative to `workplans/active/` unless otherwise stated. Hashing and targeted consultation do not imply a complete rereview of every document.

| File | SHA-256 |
| --- | --- |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| Repository `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` |
| Repository `tests/test_restore.py` | `21acceb19fbfb28a4e536f89b7d26dc16ccd23514316cf9a3b30860b6683694b` |
| Repository `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| Repository `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |

## 3. SERIOUS CHALLENGE

**None newly established.**

The blocking counterexamples below concern implementation departures from coherent accepted contracts. They route to D4. No change to D1, D2 or D3 is needed to repair them.

The existing upstream limits and operational closure obligations remain attached. In particular, this review does not close SC-P6-01 or qualify the reference-token bounds.

## 4. Findings

All counterexamples below are **static execution traces**, not experiments run during this review.

### F-I8B-01 — High, blocking: `expand` bypasses restore containment

**Locations:** `src/upms/reads.py:54–57,125–132`; `src/upms/release.py:204–216,277–289`. Existing enforcing owner: `src/upms/authz.py:163–203`. The narrower startup check is `src/upms/committer.py:410–413`.

**Contract:** D4 §10.8 requires current eligibility; §14.6 permits only the owner’s direct entry while a scope is contained. A session opened before the scope’s review remains excluded afterward until covered by a post-review grant. This is also an affected regression against the existing restore implementation.

**Concrete counterexample:**

1. An acknowledged unproven restore leaves an otherwise readable event in a scope whose canonical `containment` names that restore.
2. Open a new MCP session with the ordinary read grant. This is the state already represented by `tests/test_restore.py:test_who_is_served_and_the_review`.
3. Call `upms_expand` for the event.
4. `reads.target` checks only `authz.rights_on`. That function evaluates ordinary rights but does **not** apply `authz.containment`.
5. `release.hold`, release commit and `begin_send` use `Committer.check_open`, which checks the separate in-memory `restore_unresolved` map, not canonical §14.6 containment. Release commit again uses only `rights_on`.
6. The event can therefore be decrypted, recorded and sent to the session instead of returning `scope_contained`.

The same omission admits a session opened during containment after the owner reviews the scope: `authz.containment` would still refuse that older session, but the expansion path never calls it.

**Bounded repair:** use the existing complete authorization owner at expansion and at the release’s final eligibility check, preserving indistinguishable refusal before containment disclosure. Do not duplicate containment policy in another flag or registry. Add a regression through the actual expansion/delivery path for contained scopes and pre-review sessions; the current restore test calls `authz.require` directly and therefore cannot detect this bypass.

This requires integrating an existing rule, not implementing later restore features early.

### F-I8B-02 — High, blocking: expansion drops inherited source classes

**Locations:** `src/upms/reads.py:58–69,144–154`; contrasted with `src/upms/capture.py:420–445`.

**Contract:** core 6.29 §7.1 requires model-derived objects to carry M plus their input classes; §7.2 requires retrieved items to carry their source classes. D4 §§8.1, 10.5 and 19 preserve these semantics at the agent-facing result.

**Concrete counterexample:**

1. Save an external-marked note and expand it into the conservative group.
2. Save a second note entirely in the agent’s own words.
3. Capture correctly stores the second record with classes `{M, X}` because X was previously released to its group. Its observed spans are M.
4. Expand the second note.
5. The target query never selects `record.source_classes`. The renderer derives its displayed classes solely from `span.source_class`, so it reports `source class M` and omits X.

An entirely relayed note gives an even simpler distinction: its record contains M and R, while the rendering reports only R.

The durable note is correctly classified; the disclosure to its consumer loses that classification.

**Bounded repair:** carry canonical record classes into the retrieved item and text rendering, while retaining observed span classes as separately identified information. Verify an exposure-derived class through `save_note → expand → MCP`, not only in the saved acknowledgement or database row. No source-class policy change is needed.

### F-I8B-03 — Medium, blocking: `expand` omits the required operation JSON

**Locations:** `src/upms/delivery.py:104–113,183–192,225–229`; `src/upms/reads.py:144–179`; `src/upms/mcp.py:223–239`.

**Contract:** D4 §10.5 specifies `MemoryResult` JSON with every field present, null where empty, plus its text rendering. Section 19 requires these tools to return the operation’s JSON and that rendering.

**Concrete counterexample:**

1. Save one short note and expand it at `full`, with enough allowance to return it completely.
2. MCP returns two text items: the control-envelope JSON and a prose source rendering.
3. The JSON has `result: null`. It has no `items`, item exact facts, assessments, answer-support coverage, eligible snapshot or index-watermark fields.
4. A consumer cannot obtain the specified machine-readable record even for this simplest successful expansion.

This is broader than an unfinished search planner or later retrieval-quality feature: there is no operation JSON for the already exposed read.

**Bounded repair:** serialize the applicable `MemoryResult` for `expand`, stating unavailable or unimplemented dimensions honestly and using null/empty fields where the contract permits. Preserve the text rendering and count the exact resulting representation under the existing bounds. This does not require building the increment-11 search engine or inventing assessments.

### F-I8B-04 — Medium, blocking: recognized tool refusals bypass accounting

**Locations:** `src/upms/mcp.py:99–125,205–216`; `tests/test_skeleton.py:516–527`.

**Contract:** D4 §§10.10 and 13.1 account for agent-facing results without memory content before send. Reading I-78 expressly claims that refusals of `save_note` and `expand` receive size-only entries.

**Concrete counterexample:** after successful MCP initialization, issue this ordinary JSON-RPC tool call:

```json
{
  "jsonrpc": "2.0",
  "id": 7,
  "method": "tools/call",
  "params": {
    "name": "upms_save_note",
    "arguments": {
      "declarations": [{"kind": "none"}]
    }
  }
}
```

The call is validly framed and satisfies the published schema’s only top-level required field. `note_args` raises `Invalid("give text or parts")`. `tool_call` writes a `-32602` response directly, without contacting `upmsd`, sizing the refusal or committing an entry. Repeating it produces additional unaccounted agent-facing refusals.

The existing test explicitly expects this route; the mutant that removes daemon-side refusal accounting does not discriminate it.

**Bounded repair:** send semantic refusals of initialized, recognized UPMS tools through the daemon’s accounted refusal path. Reserve bare JSON-RPC errors for transport/protocol failures outside an identifiable UPMS operation, and state that boundary explicitly. The required `release_unavailable` failure signal and the specified `release_revoked` send-control response need their own stated treatment; neither justifies bypassing accounting for ordinary tool-argument refusals.

## 5. Disposition of readings I-73 to I-81

| Reading | Disposition |
| --- | --- |
| **I-73 — Task allowance** | **Accept within the stated development scope.** The key includes session and task; committed `C_ref` is summed, and admission occurs in the release transaction under serialization and the task advisory lock. I found no sequential or concurrent overdraw trajectory through the inspected path. Values remain defaults, not calibrated adoption. |
| **I-74 — Pinned tokenizer** | **Accept as an explicit limit.** The production constructor checks library version and encoding-file hash; missing/unavailable encoding prevents construction of delivery. Stand-in results name their unit. No `o200k_base` sizing or CM-5/CM-7 closure is established. I fetched nothing. |
| **I-75 — MCP framing** | **Accept the direct-write mechanism; reject full conformance as claimed.** Direct framing lets the send owner bracket its write. F-I8B-03 and F-I8B-04 remain. Only the two implemented tools and the procedure were assessed. |
| **I-76 — `save_note`** | **Accept the inspected storage rule.** M, permitted R/X marks, prior group-release union, required declarations, transactional referent checks and the exposure edge are present. The authenticated frame does not infer speaker/task/project facts from note text. F-I8B-02 concerns subsequent disclosure, not loss of classes from the note’s canonical row. |
| **I-77 — Envelope** | **Accept the size-checking mechanism, with incomplete response conformance.** Successful envelope construction verifies its own rendered size and enforces the limit. Write acknowledgements contain identities/counts/classes, not submitted text. F-I8B-03 remains. Dropping `next_calls` must not be treated as proof that every cut result retains a usable continuation; the pinned-tokenizer case has not been demonstrated. |
| **I-78 — Refusals** | **Not accepted as a universal claim.** Daemon-handled refusals use size-only entries, but F-I8B-04 bypasses them. |
| **I-79 — Failpoints** | **Accept as development instrumentation.** The submitted I-2(a) record reports the intended failpoint firing. These controls establish no production qualification or complete failure coverage. |
| **I-80 — Expansion and continuations** | **Partially accepted.** Layer fallback, encrypted principal/session binding and the one-hour expiry check are present. Current eligibility is incomplete because of F-I8B-01. Neighboring spans are an honestly disclosed temporary excerpt implementation; this does not establish §9.7 enclosing-section/chunk conformance before increment 10. |
| **I-81 — Send-owner process** | **Qualified, not universally established.** Connection ownership and normal `sending → uncertain → aborted` handling are present. The preferred peer-pidfd path and reported real-process exit check support the ordinary branch. The numeric-PID fallback is not itself proof of an identity-bound handle, and handle acquisition may return `None`; that branch cannot support the claimed observed-exit completion. Also, MCP detects control loss when a client call fails, rather than continuously while idle. State these support limits or tighten admission; do not claim all-host supervision from the inspected evidence. |

## 6. Checks, evidence and limits

### Session writes and regression

Static comparison with the 8a baseline supports preservation of `capture_direct`’s A/R modes, no-session attribution, optional declarations, ingestion identity, quota checks, encrypted staging, publish-before-acknowledgement and retry publication handling. The shared path retains those mechanisms rather than replacing them with a second capture implementation.

For session notes, the record-class union and exposure edge are computed inside the fenced write transaction. Releases committed later are excluded by position. Marks cannot manufacture A or C; an A inherited from an earlier genuine direct-entry release is a different, required operation.

The known language-tagging cost finding remains open and affects the shared capture path. No performance conclusion follows from this review.

### Release, sizes and send ownership

For results that reach `Delivery`, source inspection supports:

- content-release or size-only commit before handing the result to the send owner;
- failed accounting leaving the earlier write outcome intact;
- task draw-down in the content-release transaction;
- bounded content assembly and envelope sizing;
- connection-specific `begin_send`/`end_send`;
- withholding the content after a failed `begin_send`;
- connection-loss uncertainty rather than treating disconnection as proof of process exit.

These findings do not cure the authorization and accounting bypasses above. They also do not establish all failure interleavings, exact span-level release reconstruction, production tokenizer behavior or platform-wide process-handle correctness.

The MCP executable’s inspected path reads its owner and transmitter credentials and communicates through `Client`. I found no database connection, KMS operation or canonical write in that path. Imports of shared modules alone were not treated as possession of their credentials.

### Development checks

The submitted records support **I-1 under conservative grouping and I-2(a) as author-reported development checks**:

- three MCP sessions, including a resumed Codex thread, share the owner’s group;
- three saved notes have exposure edges naming that group;
- the ordinary run records one content release and three size-only entries;
- the failed-release run reports only `release_unavailable`, unchanged content-release count, no planted note text in the event stream and a fired failpoint.

The source-tree digest matches the submitted candidate. The reported UTC run times fall on 22 November in America/Chicago.

I inspected the harness and summarized result record. I did **not** independently inspect or rehash the raw Codex streams retained in the author’s untracked run directory. The suite counts, owner-terminal run and mutant kills remain reported execution evidence, not runs performed by this reviewer.

The I-1 Boolean oracle is weaker than the complete narrative: it checks session count, one group, note count and edge prefixes, but does not itself require a successful ordinary expansion. The submitted run’s additional tool list and release count supply that evidence here. It is not evidence for compaction, forks or per-session identity.

The tokenizer stand-in is a valid disclosed limitation for these particular grouping/order development checks. It supplies no reference-token qualification.

## 7. Decision

**NO-PASS for increment 8b within its stated scope.**

F-I8B-01 and F-I8B-02 provide concrete counterexamples in the implemented expansion path. F-I8B-03 and F-I8B-04 additionally prevent accepting the claimed response and accounting semantics.

The ordinary walking-skeleton development trajectory is supported by the submitted record. Passing that trajectory does not establish conformance of the implemented branches.

The missing tokenizer, temporary span-neighbor excerpt and deferred I-2(b) qualification are separately stated limits, not the basis of this NO-PASS. No evidence case is closed, no implementation is accepted and no deployment is authorized by this review.

## 8. Reviewer’s findings, null envelope, variants and tension search

**Material findings:** F-I8B-01 through F-I8B-04. They are implementation findings, not new empirical scientific results. No new defect in the relied-on D1 or D2 formulation was established.

**Realized results and null envelope:** I produced no runtime results and ran no tests. I reviewed the submitted development results, mutant summary and reported suite outcomes, and the existing language-tagging timing record. The review examined source-level authorization, provenance disclosure, response construction, accounting, bounds, send transitions, capture regression and the applicability of those records.

Materially unexamined areas include raw development streams, live database/socket behavior, actual BPE counts, all process/kernel failure interleavings, retrieval quality, calibration, latency, scale, full restore integration and complete historical D1/D2 adequacy. Materiality was assessed against the accepted contracts and whether a defect changes eligibility, provenance, accounting or the consumer’s interpretation. There is no global “no findings” claim.

**Variants:** I inspected one submitted implementation against one prior baseline; I made no candidate variants and performed no outcome-based implementation selection. The reviewed evidence reports 20 hand mutants plus a control, and three development attempts, with only the third serving as the final-source record. Earlier attempts changed harness configuration and later product code as disclosed. No held-out data were used in those development checks. Complete author-side experimentation beyond the supplied history is unknown. No subagents were used.

**Fresh tension search beyond prior reviews:** I searched the current repository’s workplan index, semantic history, finding/closure records, implementation readings and evidence mappings for the current D1/D2 identities, predecessor references and claim identifiers including F-39, F-46, F-49, SC-P6-01 and SC-D2110-01. I reread relevant passages of D1 1.22, D2 1.11, their ratifications, the core-6.25 closure ledger, the R-19/R-20 follow-up, the language-cost finding and the new owner decisions.

The recorded dispositions relevant to reliance remain:

| Record and asserter | Binding and recorded status |
| --- | --- |
| Core-6.25 closure ledger; Astra/OpenAI | Bound to D1 1.20, D2 1.11 and core 6.25. TE-R11, TE-R17, V4-12 and V4-15 remain recorded as open domain/integration limits; no whole-finding closure is inferred here. |
| Same ledger, followed by R-19/R-20 item-level record; Astra/OpenAI | The ledger recorded both open. The follow-up establishes R-19 item-level closure, explicitly retaining D-39’s deferral; R-20 remains open with identified residuals. These historical statuses are not rewritten by this review. |
| D1-1.22 ratification; owner decision recorded by Claude | F-D122-01 remains editorial debt. F-39’s revised retrieval permission does not enable an author-aware method without an accepted D2 realization. This increment introduces no such method. |
| D2-1.11 ratification and closure ledger; owner decision recorded by Claude, technical assessment by Astra | SC-D2110-01 is recorded closed by separating reference/model quantities. F625-01 remains owner-classified editorial debt under D-135; the defining equations govern. |
| SC-P6-01 dispositions and D-181/D-182; owner decisions recorded by Claude | The tool-mediated contract answers the design problem. Operational closure remains pending; Gate 0 schedules rather than demonstrates it. |
| Language-tagging cost finding; Claude/Opus 5.5 | Open against D4 capture/language tagging and core latency targets. Synthetic single-host timings are reported; larger-input behavior and real-prose performance are not qualified. The shared capture refactor does not close it. |

No additional unraised D1/D2 tension was found in this bounded search. External issue trackers, original owner conversations and the complete historical evidence corpus were not searched. This is not an unqualified clearance of D1/D2 or a fresh adjudication of the historical ledger.

Memory was used only to locate prior review discipline and history; current authority and the decision above were rebound to the inspected repository files.

