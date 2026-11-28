# UPMS Slice 1a-core Increment 11b Review, Independent Round One (Astra)

28 November 2026 · read-only independent review

**Recommendation: NO-PASS for increment 11b at `a6662e7`, within its stated scope, under the accepted authority.** Three blocking D4 findings remain: discovery recovery can lose its only executable call; unknown-structure coverage can omit unembedded spans; and discovery counting can exceed its engine deadline while reporting complete execution.

**Reviewer and harness.** GPT-6-based Codex, OpenAI family; “Astra” is the requested review label. This session does not expose a more specific backend model identifier. The harness provided read-only shell access and local Python execution. No agents were delegated, no candidate files were changed, and no database or daemon was started. This review is outside Claude’s model family. Shared specifications, fixtures and implementation dependencies remain common-mode limitations.

**Governing method:** no task-specific `protocol_version`; SSDP 7.2.1 applies through the software-design skill.

**Subject:** `a6662e779411ca927c7ae7558f7ada5c7bc9b109`, against accepted base `fdf968970fc62a2557695479ad1f94f20c154533`. The base is an ancestor of the candidate. The candidate worktree was clean, and the inspected candidate files matched their committed bytes. This review does not reopen 11a’s acceptance.

## SERIOUS CHALLENGES and owner dependencies

**No new SERIOUS CHALLENGE.** The findings below concern implementation of coherent requirements.

The following remain with the owner:

- **SC-11B-01:** query-less similarity proposals and hub orientation. The implementation honestly reports `not_evaluated/no_query_text`; that does not establish X31(n), C-10.7-3 or R14’s hub-orientation obligation.
- **Caller-supplied filter size / R-33:** filters can make every discovery page exceed orientation’s limit. This review does not decide the permitted filter domain or the structure conversion. Finding F-I11B-01 below occurs even when the discovery page itself fits.
- **Owner Questions 19 §3 / C-10.3-22:** existing recovery defects in other operations, including event `expand`. Adding `chunk` preserves the target in that recovery, but does not close its missing task attribution or establish its envelope fit.

## Findings

### F-I11B-01 — Medium, blocking: a fitting discovery request can lose its recovery call

**Location:** candidate `src/upms/discover.py:268–286`, particularly `_recovery`’s copied `filters`; `discover.py:380–384`; the resulting call reaches `src/upms/delivery.py:216–231`.

**Requirement:** D4 §10.3’s recovery-fit requirement, §10.10’s executable recovery, and core §10.4.2’s cheapest way forward. A recovery in an envelope-only answer has no second channel from which the caller can recover it.

**Concrete counterexample, executed with the pinned tokenizer:**

1. Use one eligible event cell, ample task allowance, `task_ref: "T"`, and this valid 64-entry filter:
   ```python
   {"channels": ["direct_entry"] + ["channel" + str(i) for i in range(63)]}
   ```
2. Without `max_content`, the actual discovery page builder produced a **669-token**, complete answer—well below orientation’s 1,500-token limit.
3. Repeat with `max_content: 1`.
4. The actual recovery builder offered the same filters, `task_ref: "T"` and a raised content bound.
5. The recovery envelope measured **316 tokens**. `Delivery.envelope` removed its only call, producing:
   ```json
   {"status":"budget_limited","next_calls":[],"next_calls_omitted":1}
   ```

The probe substituted database/count fixtures and plan persistence; it executed the candidate’s discovery assembly, recovery, token issuance, envelope sizing and envelope trimming. Opaque token sizes can vary; the observed envelope overflow does not depend on being close to 256.

This is distinct from the open oversized-page question: the requested page fits, but the server loses the recovery needed to obtain it.

**Bounded repair:** construct an executable recovery whose serialized arguments fit the envelope, preserving task attribution. A narrower request must state its narrowing; a compact recorded-request reference would require its public contract to go through the D4 owner. Test the resulting recovery at the maximum task-reference size and across admitted filter shapes. Do not count silent removal of the sole recovery as successful recovery.

**Evidence gap:** `RepairsFour.test_R4_01_a_recovery_keeps_the_task` uses empty filters. The oversized-filter test expects no call because the *page* exceeds its class limit. Neither discriminates this intermediate case.

### F-I11B-02 — Medium, blocking: the unknown-structure count mistakes a watermark for completed embedding

**Location:** `src/upms/discover.py:156–166`.

**Requirement:** D4 §10.7’s unknown-structure count, C-10.7-2, and D1 F-46/F-54’s disclosure of unprocessed populations. I-211 specifically includes spans not yet embedded where an embedding policy exists.

**Concrete counterexample:**

1. Serve embedding version 2 with embedding enabled.
2. Create a readable English rendering whose inserted text makes its embedding input exceed the model limit.
3. Publish the A segment. The existing implementation supports exactly this outcome: `tests/test_increment10b_db.py:578–594` constructs a rendering with `" the" * 600`, verifies that its vector is absent, and verifies an `embedding_input_too_long` processing outcome.
4. `index_jobs.py:758–776` records the exclusion in `serving.a_unprocessed`; the published segment watermark nevertheless covers the rendering’s position.
5. Discover the eligible rendering. Its position is below both watermarks, its language is not `und`, and its analyzer is not the fallback. `discover.count` therefore contributes **zero** to unknown structure.

An in-memory probe executed the actual `discover.count` with an eligible rendering at position 5, both published marks at 10, and version 2 served. Both the processed control and the `embedding_input_too_long` fixture returned:

```json
{"value":0,"unit":"span","status":"exact"}
```

The function never consulted the available unprocessed-record state. The production reachability evidence is the existing overlong-rendering fixture and publication code; I did not rerun that database fixture.

**Bounded repair:** determine processing coverage for the served version using actual coverage/exclusion state, including `a_unprocessed`, rather than the maximum watermark alone. Count affected eligible spans once and keep exclusions subject to current eligibility. Add a discovery test following the existing overlong-rendering scenario, with a processed control and a hidden-record variant.

**Evidence gap:** the discovery tests exercise `und` spans and spans beyond the lexical watermark. They do not exercise a published A segment containing an explicitly unprocessed eligible record.

### F-I11B-03 — Medium, blocking: event-only discovery can overrun its deadline and still report complete

**Location:** `src/upms/discover.py:127–177`, especially the unchecked filtering/counting work at lines 153–168; `_coordination`’s early return at lines 90–92.

**Requirement:** D-188, D2 §7.3–§7.4, D4 §10.6, and the requirement to report exhausted work budgets honestly.

**Concrete counterexample, executed with a deterministic clock:**

1. Call `count` with `filters={"kinds":["event"]}` and a 0.2-second budget.
2. Eligibility finishes before the deadline.
3. During the event’s structure classification, advance the injected monotonic clock from 0 to 1 second.
4. The counting loop has no deadline check.
5. `_coordination` returns immediately because the filters exclude coordination records; its final deadline check is bypassed.
6. `count` returns an exact event count and `skipped=[]`.

Observed output:

```text
elapsed: 1.0
event count: 1, status exact
unknown_structure: 0, status exact
skipped: []
```

The discovery builder consequently selects `status: complete`. With a larger eligible population, filtering and counting can continue past the deadline without checkpoints. This is a missing check in 11b’s counting path, not a demand for instantaneous preemption of an individual database operation.

The same function supplies narrowing’s unexplored counts. Passing the correct remaining deadline does not enforce it inside this unchecked work.

**Bounded repair:** check the shared deadline during filtering/counting and at the end of every path, including paths excluding coordination. Retain checked contributions, identify the unfinished part, and propagate the budget-limited status through discovery and unexplored coverage without altering the search’s own coverage.

**Evidence gap:** `SearchCase.setUp` raises class and work budgets to 60 seconds for ordinary tests. Dedicated deadline tests principally inject an already-exhausted search or stop, and the hidden-row test exercises coordination’s final check. They do not test deadline crossing during event-only counting.

## Other requested checks

| Surface | Assessment |
|---|---|
| `expand` section selection | No additional defect found. `_section` chooses the smallest enclosing section, and `expand` tests the complete proposed section rendering against the bound before falling back. A pinned-tokenizer probe selected the expected child section exactly. |
| Neighbours and chunk identity | Chunk-number arithmetic avoids counting overlapping version-1 windows twice. For both embedding versions, a local probe compared `reads._chunks` against the A input path, `similarity.vector_inputs`, and obtained identical chunk numbers and byte ranges. This is shared-chunker consistency evidence, not independent validation of the chunking algorithm or persisted A segments. |
| `expand` continuations, no model, layers | The continuation retains the selected byte range; missing-model chunk requests are refused; span fallback and `index → excerpt` are explicit. No additional defect found by inspection. Version changes between search and expansion remain I-210’s stated identity limit. |
| Eligibility and release | Discovery counts and narrowing counts execute after the release right is held, with the held scope set passed through. Event/rendering counts use caller-filtered snapshots; coordination counts check readability and inactivity. No new disclosure found in the inspected paths. Comprehensive confidentiality testing was not performed. |
| Cells and snapshots | Record counts, UTC months and cell pagination are explicit. Discovery pages retain the original commit-position bound and compare count projections. Timing-dependent page refusal remains the stated limitation. |
| Recorded plans | Discovery records its filters, principal/session, scopes and snapshot position; released pages carry the plan reference. This was traced, not independently database-tested. |
| `refines_plan` ownership | Principal and session must match. The root survives successive narrowings. The inspected merge preserves it through `plan_ref` re-issue and rejects unsupported re-issue arguments. |
| Unexplored sizes | Root/request filter conjunction, bounded cell listing, scope/kind summaries and explicit partial-count statuses are implemented. F-I11B-03 limits the deadline claim. Record-granularity does not establish span-complete exploration of a partly pursued record. |
| Search’s own coverage | Unexplored stops remain separately identified; the search’s own events and hit total are retained. The new skipped parts have null span counts, so they do not reduce the search’s evaluated-span value. |
| Merge’s key-unavailable handling | One aggregated `key_unavailable` part remains at `search.py:805–813`; no per-record replacement was introduced by 11b. |
| D-186 / R-33 | Discovery still counts its complete texts as `C_ref`, as D4 §10.10 expressly permits for non-search results. The filter-size reopen condition remains unresolved. |
| Task attribution / R-34 / R-36 / R-37 | The repaired discovery and unexplored calls carry the task; discovery receives the common scope-note and task-reference checks; recovery adds the re-issue margin. F-I11B-01 prevents universal recovery-fit closure. |
| MCP / CM-7 | Using the pinned tokenizer and the compact serialization used by MCP: **1,839 tokens** for configuration 1, **1,865** for configuration 2, and **153** for the procedure. The definitions fit their limits. The new tool and parameters are registered. |

## Tests and realized evidence

The tests and mutants discriminate many particular repairs, but **do not establish all of the broader claims** in the claims table.

- The round-four record reports nine intended kills. Its source digest,
  `1c09c63b134e23665da2d95b24b82de1f3dc4ec34ae1c4bfcb94662e55512f0e`,
  matches the candidate when recomputed using the mutant runner’s algorithm.
- `i11b_r4_mod.log` reports **466 tests, OK, exit 0**. Its header is `8abdc0a+wt`; the matching source digest supports the mutation record’s product-code applicability, but does not independently establish every detail of the module run’s working tree.
- `i11b_exp1_mod.log` reports **38 tests, OK**. Its corresponding record reports two intended mutant kills.
- `wt11b_r3s_unix.log` reports **1,022 tests, OK, unix exit 0**, on the earlier candidate. It also records four leaked `upmskeys` directories; later teardown changes address that reported residue.
- Earlier records retain the `c11b_chunk_ignored` and `c11b_r2_language_case` survivors and their subsequent intended kills. They should not be erased from the selection history.
- **The whole-suite run at `a6662e7` was not complete when inspected.** At **2026-11-28 21:49:14 UTC**, its 11,007-byte log contained neither the final test count nor `unix exit`. No current whole-suite pass is claimed.

The existing tests provide useful positive evidence for sections, neighbours, paging, ownership, filter conjunction, task propagation and held-scope arguments. Their limits include the three counterexamples above, shared chunker oracles, and the documented synthetic extra-scope tests. The latter do not establish multi-scope record isolation end to end.

## Required disclosures

**Material findings:** F-I11B-01 through F-I11B-03. No empirical scientific or retrieval-quality finding is claimed.

**Realized results and null envelope:** yes—I produced deterministic in-memory probe results and token measurements, and reviewed existing test/mutation results. Materiality was judged against executable recovery, honest processing coverage, engine limits and release confidentiality. The probes used actual candidate functions with substituted database/persistence boundaries where stated. They are not database integration tests.

Materially unexamined areas include fresh PostgreSQL/daemon integration, mutation reruns, completed current full regression, production timing and scale, persisted A-segment identity under both versions, comprehensive lifecycle/concurrency confidentiality, retrieval quality, calibration and assembled gate qualification.

**Variants:** more than one was examined. My probes covered seven recovery parameter cases across two probe scripts, a deadline-crossing case, two processing-status fixtures, and both embedding configurations. No repair candidate was implemented or selected. Token accounting also distinguished preliminary default JSON serialization from the actual compact MCP serialization; only the latter supports CM-7. The historical mutant records contain overlapping reruns, and the candidate defines 46 distinct `c11b_` mutants. I did not reconstruct a complete count of the author’s prior implementation or fixture-selection trials; no claim of an untouched held-out evaluation is made.

**Recorded tensions against D1/D2:** I searched the main worktree’s `workplans/active/`, `workplans/archive/` and `history/` for F-46, F-49, F-54, D2 retrieval revisions 1.11–1.14, and the relevant challenge identifiers. This was a locator search over 1,201 active Markdown files and the semantic-history file, followed by focused reading—not a semantic audit of every match.

The material records inspected were:

- **Owner Questions 16 §8**, recorded by Claude, attributes SC-I11A-01 to -03 to Astra: ordering, absence and valid-time questions. Questions 19 §5 records them as still open. This review does not dispose of them or reconsider 11a.
- **Owner Questions 16 §11**, recorded by Claude: the E2 tag interpretation bears on F-46 and T148. Questions 19 leaves it open; no new disposition is inferred.
- **Owner Questions 17 §§2 and 5:** Claude’s SC-R10-A/B bear on D2’s content and engine-budget meanings. D-186/D-188 record owner rulings; D-191 binds the resulting revisions. Reliance here is on those ratified bytes.
- **Claude’s second 11b review, F-11B-R2-08(a):** record-level narrowing can leave spans within a pursued record unexplored. I-211 now states that granularity. This review does not infer that documenting the reading establishes span-level coverage.
- **SC-11B-01 and R-33:** remain as described above.

The GitHub issue query failed with `error connecting to api.github.com`. Native issue contents and private correspondence were therefore unreachable. No exhaustive absence-of-tensions claim is made.

This chat record is the requested deliverable. No repository review record was written under the read-only instruction.

## Files and SHA-256 bindings

Paths below are relative to the repository root. `W/` means `workplans/active/`; `C/` means `.dev/wt11b/`. Hashes bind whole files; reading was whole-file or targeted excerpts/diffs. The anonymous-review annex was hash-checked only. Locator-search matches beyond this inventory were not substantive review inputs.

### Authority and review records

```text
0ac5a72b191b17775b3823db9f1983582a292f7cb47ac3ed47146e7e68122a98  AGENTS.md
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  C/AGENTS.md
dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61  W/UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a  W/UPMS_Retrieval_Method_D2_Candidate_1_14.md
2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7  W/UPMS_Architecture_Manual_Review_Candidate_6_30.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  W/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e  W/UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md
e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md
53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2  W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md
a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c  W/UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md
33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160  W/UPMS_Owner_Questions_16_2026-11-27.md
4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809  W/UPMS_Owner_Questions_17_2026-11-28.md
bec18839173783dafe91741de1a1d71a44abac5e652ae44d171bae8de7b73c4b  W/UPMS_Owner_Questions_19_2026-11-28.md
314c0e55777b500b2a3ea491593c90eb1daa59960c7849ee67763b878e60f7fb  W/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Independent.md
15071ceccc1900824ccba4d493a30133003527a0541c630ff2ac20fc9b0f8c94  W/UPMS_Slice_1a_Core_Increment_11b_Claude_Review.md
f4c63437ac09b4e180c03afbc90bed622406221560657e55f99ff749f25693c2  W/UPMS_Slice_1a_Core_Increment_11b_Repairs_Claude_Review.md
5a128186baa730af47a54f9227d0d4ad9e17842e1207809b14fc4355fb3a79e1  W/UPMS_Slice_1a_Core_Increment_11b_Repairs_2_Claude_Review.md
87593e6b1e120d355de92de29fc4b293868487d1f75d4ab98dfee9095fa43746  W/UPMS_Slice_1a_Core_Increment_11b_Repairs_3_Claude_Review.md
e5f5b3e6b6a14c01bf500f816b80b11ee12717e202d47e5b1cccdcb3e375ae60  history/SEMANTIC_EVOLUTION.md
```

The authority hashes match the applicable ratification bindings. Frozen “PROPOSED” headers and the candidate worktree’s older authority list do not supersede those bindings.

### Candidate source and tests

```text
07b999c68f5241724f5c300824d7fe383eb2ca0184b114a5ca55441163be1db1  C/src/upms/README.md
edbea42b00f8dbc3e0dde97a5af7669bd50e1a7ee904670505318af06841d3bc  C/src/upms/discover.py
ed4f1bb652a1a84337907706e6066671ba67f294d7b76489475a4e5dc29fd6b0  C/src/upms/reads.py
7143b199fe1aaf7de029ff0fc549830b7938d6e2e4ce893e7b725ef6c27afd91  C/src/upms/search.py
eaa04703ed6f6731c6561fcfd259fef09ebb704a6adc00674633dd5cc749780c  C/src/upms/daemon.py
4effa3597d79755ac0effdb0beb584c0fa9da890bb96c96a194fc005489d8258  C/src/upms/mcp.py
e202f9acf80a06a0655d943433a013c16221c9e6d84ee9ebfabe9cdaf5c76630  C/src/upms/delivery.py
6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05  C/src/upms/refsize.py
9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc  C/src/upms/index.py
997d0bb3185bd4c304cba52ba203bc807d5bd08872eedc0483d1ebaa5368439d  C/src/upms/index_jobs.py
f76b0b241cc99043928f168b15b7b13415ab5180c823df5d0b1aa6cbc7384784  C/src/upms/chunks.py
7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45  C/src/upms/similarity.py
69cdc7df5726d8e757ba7657db958f78a41ee8cde71983613e6413dfe9167e2c  C/src/upms/embedding.py
3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc  C/src/upms/authz.py
048ad39f67d007cd9bed54cabbe4475a717ce5c3a9f2d9b6dc09eac9fbc14e7b  C/tests/README.md
17fcee42281a10b984bf2d2e0f5ede94493315c38cc0e1e66de3e1794ceb0054  C/tests/base.py
17f8719314bb246f4459f708e86f00baac1c3145a4f388f47299dd2a66918831  C/tests/review_mutants.py
c3048ed66c6d10afa5b901c7644801e00d800f6a6e720a4b18c2073694f29d68  C/tests/test_increment11b_db.py
d6b119d683f2183189b6a542f60b1899c12dc5c22a888d400e0f8c85dd475863  C/tests/test_increment11a_db.py
28e6da25b619fdd9955b4f16b74f83eb9d444aa9167ce8912a0a4ca9fb188745  C/tests/test_increment10b.py
119f9f7d6728df74ba0b91f681d69a9a6b88f7aacf03777777fc024b3bf18453  C/tests/test_increment10b_db.py
e57d3c9abe9bb278ed954ad3e94fa24f5944ccb05370f43fa470ad7d21e3ec05  C/tests/test_skeleton.py
960657fb83cb8ca5ddcf2390a38768b9c0ee7a5c9b8aed83d3a35af04aa83133  C/tests/test_backup.py
52979055c6fc6d8da734083840561055eff2ef954e7e50945bdbe47c80e393f7  C/tests/test_overview.py
```

### Result records and local tokenizer inputs

```text
5a9f33cf1eb7a41187403c396e843dc4eebb0007d74d1459371f280e65602d5d  C/tests/review_mutants_result_increment_11b.md
b725541657a4fab28582c204dc834e7d96293120e7a8e4626af220b3367ba043  C/tests/review_mutants_result_increment_11b_r1.md
d1c2b70e8287943f495456d587682379dc61b06ebb8cfe182b972f466888f5bb  C/tests/review_mutants_result_increment_11b_r1b.md
c67b2c29a9fbc030a99e7f9b9a4915ca8c1968bb9d633838f4eca12f379789be  C/tests/review_mutants_result_increment_11b_r2.md
270a929dbbcbef1e23acc20737b63f387728295f7b6e1a86540b2ead80effdf8  C/tests/review_mutants_result_increment_11b_r2b.md
cfaf14f6b7c46bb2fc9b8e917319fd7982c89b9cc951de649cf6fdb079c4a34b  C/tests/review_mutants_result_increment_11b_r3.md
cdf5df2fa0c77311644fb01ab90a279d653f86b4587ebf664ea199d76845a4a7  C/tests/review_mutants_result_increment_11b_r3s.md
a671df3babfd5af056a3f3fe50219921ccb1513c27573e098c16f040a9d75d59  C/tests/review_mutants_result_increment_11b_exp1.md
0cce35a9330292a13f20dd49ac93bb6bdbbf74686a14b7b06aa87b4174a6adeb  C/tests/review_mutants_result_increment_11b_r4.md
6d792f00ec6ac2ea7a4d425c23b3f33ace6994c3384ed3bcd951b52d00431215  .dev/logs/wt11b_r3s_unix.log
a11e6675ccd4ce37401de0f45644f3a2237205ef465671c408b50b9fca206067  .dev/logs/i11b_exp1_mod.log
5f34d567fd2b37fb6ee90c6c0c1575a1a9edce09fd36256149b065034d90179f  .dev/logs/i11b_r4_mod.log
284a1274c07435d2cb6fedf5b46e6f5d308c10e3a25f1b6dce266d26b4d8498e  .dev/logs/wt11b_r4_unix.log
0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39  .dev/downloads/multilingual-e5-small-614241f/onnx/tokenizer.json
446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d  .dev/downloads/o200k_base/o200k_base.tiktoken
```

The running full-suite log hash binds only the timestamped observation above.

**Decision:** repair and independently re-evidence F-I11B-01 through F-I11B-03 before recommending PASS. The owner questions remain unresolved; this recommendation grants no acceptance, qualification or deployment authority.

