# UPMS Gate 0 Specification Package 1.8 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed to this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `480148f38386c5d6dce712d7f87485ac07960902`. Both match the requested binding.

**File identities:** Paths below are relative to `workplans/active/`, except paths beginning `probes/` or explicitly identified otherwise. Inclusion records inspected or verified identity; substantive coverage is distinguished below.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_8.md` | `5e38147fbc26c495655f72f58c716ac7d75e35938b99986a9bf512a1622ef79c` |
| `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md` | `7526e5c6f161550254640496fe1afb020978dce433ba44699e052450c162bd93` |
| `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md` | `395857a7f56e068f03400e8997c529044feabaf2f74e74a9770c8e65f88588a8` |
| `UPMS_Gate0_Confirmation_Record_Proposal_D1_D100_2026-11-06_Revision_2.md` | `36eea6d83c18302fc649db13f19638cb1aeff2054551125f38d9784467070a1a` |
| `UPMS_Owner_Decisions_Gate0_2026-11-06_Erratum_1.md` | `29cee63a0c328fab3e53800f16f1f206a1a68d5d304596f440c0fcb98ef75455` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_9.md` | `dc214a98a4b13292ecdb86374141c3fa7853318676f126d27f4354c7d044ff03` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_9_Change_History.md` | `f03d63a4ac2bd90ae37c57beff07501a519af29c8f59a2f1481af2e62213b0c6` |
| `probes/gate0/conda-explicit.txt` | `36bc191ae17f8854bedf0f070bf5baad7f0e01bbd0b21469362e4788c85f97cf` |
| `probes/gate0/p1_storage.py` | `a56ebe032a7c1e30f719663b234fdebd0718fdad7533525e2fe09a227eea3c68` |
| `probes/gate0/p4_probe_mcp_server.py` | `7d2151dc75feeafed0c2b2dedd69a9cb4577b86dee6c305aba0204cc8d3d47e6` |
| `probes/gate0/p5_adapter_check.py` | `c08cc5ee12d611969e398f57a5a1c6fafa0b3a1d9bb68dfab43e5d88813fae77` |
| `probes/gate0/p5_session_structure.py` | `48c41f91c3723a1f8b8dbf2f4ee61317aef52882bb21070a716d822919a7d65a` |
| `probes/gate0/p6_byte_bound.py` | `8ca402ca179171b32729762545fb8d1344f911d90e788cd4ff23c4867000b3f5` |
| `probes/gate0/p6_hook_logger.py` | `a884debf42f29c57d73996bb4c947a5cff5771bc1f476aacb4ccb42ea7d9b1cf` |
| `probes/gate0/p7_processors.py` | `408cfde3548e9a38a42b617f68a2dde1c066582bcc29160aba6f2b243634500c` |
| `probes/gate0/p7_telemetry_trace.sh` | `6b7c22d92835336a70971c9f78daed68019cd4f132451ffbf4f30740d61f16e8` |
| `probes/gate0/p9_purge_proxy.py` | `6451cea487509db7de3c84788c3798b7dbf49cb497fa7fb1b10df5b90ac951c4` |
| `probes/gate0/pip-freeze.txt` | `2d6c1885959ff9e7378efa88e473cf61ee55a082e7dde7240a65f82dd6c49d5a` |
| `probes/gate0/__pycache__/p1_storage.cpython-310.pyc` | `1a58ea460609e105b6622e3ce7e24bac7498b8c2ea93d64e4b06432cb05d2e55` |
| `probes/gate0/__pycache__/p7_processors.cpython-310.pyc` | `600681bb1713e3dbef98e1db86cf06177d5d3c1137afb7954ac501813e08ad4c` |
| `probes/gate0/README.md` | `0b75afc72ab294033627ceb6a656a6105b1281139d3df76a34a58ccb91391bc6` |
| `probes/gate0/results/p1.json` | `ce2ba6a66ac29518c8b275c1089cd7cc57d565d96de5044f519adbd8efd7bcec` |
| `probes/gate0/results/p4_mcp_observations.json` | `63ec7e5ec82f41e64137b86410392333846fa11ec31d9101289f4e13ed7967c3` |
| `probes/gate0/results/p5_adapter_check.json` | `a28e3d2cf598e344ba9f70a26451e3e559ba1423ac654f865fc2ed10ca12e4a2` |
| `probes/gate0/results/p5_adapter_expected.json` | `37461327774a81ba2d4dcebe58b4c428f5eeacee2f721dd73ad0184b1f8d8ebc` |
| `probes/gate0/results/p5_structure.json` | `76552f8933457702821c5464e642e89e4e069552d525d891f3c4a8de9572e8ac` |
| `probes/gate0/results/p6_byte_bound.json` | `61728a18a5d16f8631f668fc7b844b06ac3dd5f7d3588283814f0d7af06cd03b` |
| `probes/gate0/results/p7_telemetry_trace/api_disable.strace` | `3097064db60bcf5f53439602b0af2c08206a39f6a05e20e3ac8557d8cba10ff5` |
| `probes/gate0/results/p7_telemetry_trace/default.strace` | `f4414ec1c8c305960e42a19e0a19f59b80a65a6fb4a7b9610224bee432b72812` |
| `probes/gate0/results/p7_telemetry_trace/env_disable.strace` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `probes/gate0/results/p7_telemetry_trace/summary.txt` | `b2ea43837dfebba377f8ac55a6d875b3cb18a93e771fecc54c44bcd1efbb4de9` |
| `probes/gate0/results/p7_threads1.json` | `d24e764a09d2edeb43b5e3b79d57c17d4b9ed5be6214f1177e11e195c904f4a2` |
| `probes/gate0/results/p7_threads4.json` | `ea28918e34d1edd78a8413f58be5920739e21d7426fcbe1895275a8387bb003e` |
| `probes/gate0/results/p7_threads8.json` | `76bf0b240d5ac92833dffbb5d9424046a7054e1f9b0cfd099706a98d366963ca` |
| `probes/gate0/results/p9.json` | `ab8800ebadcd13d01e9fbd87bfdd27afa54c7e02c8d51e03ad52081b193d9a1b` |
| `UPMS_Gate0_Specification_1_7_Independent_Review.md` | `7b354bdf2a1d90c79af849bd8c326ca233410b7d8170ea66a876d8feb63ef0e0` |
| `UPMS_Gate0_Probe_Results_2026-11-06.md` | `568a10ab1de91e945bc18124bde30576abbf3145fc7eb3f31121d30cd27bc482` |
| `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06.md` | `02e210f19fa16565e4686747f0b2fc045f7f3c1a02400a15aac5cc921d50c1e4` |
| `UPMS_Gate0_Confirmation_Record_Proposal_D1_D100_2026-11-06.md` | `44b0961caff4834a302740a796c3eb27dfa0b660d36a10375cdca1ee41962084` |
| `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |
| `UPMS_Gate0_Owner_Questions_2026-11-06.md` | `14f95265796956beb409b6f732a8be114813c3c9c78edcc5002de5437bbf77a0` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_8.md` | `c7ad614bbd95be4852bd008ea8dd6ef9bb06a1c6910c1aa1f1ec09595fd1c295` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` | `827271d79b9c637fb41e89756a2f446a2862bec10871a934c7fb01cf1023e0a5` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Candidate_6_21_Independent_Review.md` | `8f2b567b177e38da3938ac95d6dc443293d606de60012616b595b63d7f888c23` |

Additional sources received targeted substantive inspection:

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cf5862f5e1b3982b4e146caeb50ac47eff496e7c7f99e10b7247c86a90e6e6db` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `82966e02cdab7ee356cbc457722d587329e1e61a88fdd9c6af70b30a9d54009d` |

Procedural sources, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/software-design/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/numerical-algorithm-design/SKILL.md` | `4de404bb9c1e24e82e0d26806b35a01b43b933e63294a54492769d6b6ec2826d` |
| `skills/numerical-algorithm-design/references/numerical-algorithm-design.md` | `f41f73eb5d3acb09ce7138e3f18ca5cb9c26e90a651f13548b8eee3fa7ecf267` |
| `skills/.system/openai-docs/SKILL.md` | `aa6829e21df2223167c85d2e49b6337a7345c84c1033f1ec10182c7882b36d45` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Integrity:** I read the request first, then verified its supplied hash and every directly bound file with `sha256sum`: **47 files, all matching, before substantive review**. I additionally verified all 31 source bindings in confirmation revision 2 §4 and the file-table bindings of the 6.21 ratification. Completion verification covered **80 unique repository files**, all matching. These additional identity checks do not imply substantive review of all those sources.

**Parts read and not read:** I read the six deliverables under review, the preceding 1.7 review, the questions and decision records, and all probe source scripts and the README. I inspected the small result files and telemetry traces; the large P-5 structure output received targeted inspection of populations, build counts, roles, provenance and compaction-related paths. Profile 0.8 was used in complete in-memory reconstruction. The three revision-1 documents received predecessor comparison, rather than a fresh audit throughout.

Parent reading concentrated on core §§8.1–8.2, 10.4, 14, 16–18; D2 §§7 and 11–14; retrieval annex R7, R9–R12 and R18; D4 §6.2, allocation and release contracts, purge requirements and related interfaces; and evidence §1, §5 and allocation mappings. I did **not** freshly audit the complete D4 specification, all evidence inventory mappings, the complete D1 formulation, historical proposal-finding closure, or the original D-1–D-100 evidence chains.

Environment lists and bytecode files received hash verification only. Installed packages, binaries, model/tokenizer artifacts, raw session contents, raw MCP logs, original P-1 acknowledgement files, original conversations, earlier outputs retained only in Git history, native issues, KMS and secondary services were not inspected. Most additional confirmation-source files received identity verification only. References were not recursively audited beyond the stated inventories.

The requested hook Markdown URL could not be rendered by the browsing tool because of its content type. The official rendered [Hooks documentation](https://learn.chatgpt.com/docs/hooks) was accessible; I inspected the relevant trust, lifecycle, common-field and model-request sections. This is live, unpinned documentation, not evidence that Codex 0.166.0 implements every described behavior.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages **0.1 to 1.7**, the **D2 1.4 to 1.7** reviews, the **6.18 to 6.21** reviews, the **6.4 to 6.8 and 6.12 to 6.17** reviews, the **6.11 cross-check** and the **three design-note critiques**. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-design, software-implementation and numerical-algorithm-design guidance was applied, with OpenAI Docs for the external hook claims. Memory supplied historical review guidance only; substantive decisions below rest on inspected current evidence.

**Evidence status:** Read-only documentary review of retained results. Counterexample trajectories are constructed, not observed UPMS failures. No probe script ran.

## 1. Serious Challenge first

### SC-P6-01 — Sustained; revision 2 improves the proposed guarantee but does not establish a conforming replacement

**Earliest owner:** D3, core 6.21 §§10.4 and 14.2; D2 for measurement and affected returned-context budgets.

Core §10.4 requires:

> Mandatory runtime instructions, the current request, tool definitions and output allowance are reserved first

Core §14.2 bounds:

> UPMS extras ≤ min(8,000 tokens, 20% of remaining input)

D4 §10.10 states:

> The integration reserves once per model input and passes the same reference to every read whose result that input will contain.

The retained evidence still demonstrates no allocation path satisfying these requirements for the bound Codex integration. Revision 2 correctly withdraws B and explicitly limits the negative result to the demonstrated interface. Its byte-release proposal also correctly abandons a claim about the actual share of model input.

**Counterexample trajectory:** Implement D4’s specified refusals faithfully. Codex supplies neither an established remaining-input allocation nor an applicable tokenizer measure. Agent-facing memory results remain unavailable, preventing the intended recall and continuity service.

**Consequence:** The feasibility challenge remains a Gate 0 blocker. It does not prove that every supported Codex integration is impossible.

**Bounded repair:** Demonstrate a conforming integration, or review and ratify an explicitly weaker replacement through its affected D2/D3 owners and descendants. Revision 2 is a useful proposal for that work, not closure.

| Option | Assessment |
| --- | --- |
| **A — Keep the accepted rule** | Coherent and operative today. Reads remain unavailable for the demonstrated integration. D-131 requests further design work; it does not itself authorize a weaker rule. |
| **C — Fixed byte budget** | An honest service-release policy in principle. It needs an authenticated accounting interval, atomic charging and defined recovery/retry behavior. A turn-based version avoids the historical-capacity calculation, but does not establish remaining room or control model consumption. The claim that C is the “only enforceable rule” if hooks fail is not established. |
| **D — Hook-bounded release** | Its weaker aim is substantially clearer than B’s. A byte cap per authenticated service interval is potentially enforceable. The proposed correspondence between that interval and actual model-request boundaries remains incomplete: F-G0-65. It is **not ready for adoption as written**. |
| **B — Previous proposal** | Appropriately withdrawn. This review does not revive it. |

### What D would change or leave unresolved

D’s explicit exclusions are valuable: it does not bound repeated consumption of released text, intervening non-UPMS additions, or actual remaining input.

Nevertheless, adoption would affect more than the three D4 sections named in its table:

- Core §§10.4 and 14.2 would gain a different allocation guarantee and measurement unit.
- D2 §§7.3–7.4 and annex R9 still govern returned context and its admission/caps. A byte release cap does not silently replace their token-based limits.
- D4 allocation schemas, §10.6, §10.10, MCP interfaces, content-bearing mutation results and §6.2 retries need consistent treatment.
- Evidence I-6, T17, RETRY-1 and affected mappings must test the accepted replacement.
- The checkpoint/retrieval split, hub limits and evaluation’s matched context budgets need an explicit compatibility disposition.

An 8,000-byte ceiling is a materially different allowance from 8,000 tokens, particularly across languages. Long tool phases and multi-page previews may exhaust an interval before an operation can progress. Neither effect is necessarily unacceptable, but its consequences must be evaluated under the changed guarantee.

## 2. Findings by earliest owning domain

### F-G0-65 — D3: trusted hook configuration does not establish authoritative, exactly-once interval control

**Subject:** SC-P6-01 revision 2 §§3–5, especially option D.

Option D says:

> Owner-trusted `mcp_tool` hooks open a UPMS allocation when request *N* completes and seal it before request *N*+1 is sent

It also requires every read in that interval to draw from the allocation atomically. Atomic drawdown is necessary, but does not establish who may replenish the allocation or which actual request an opening represents.

The official documentation supports synchronous MCP hook calls and lifecycle notifications, but states:

> Hook output is diagnostic only. It can’t change the model’s context or block a request.

Its MCP lifecycle section also permits errors, missing servers and unavailable tools without blocking the operation. These statements limit the proposed boundary assumption. They do not prohibit a hook from updating UPMS state. [Official Hooks documentation, “Execution and lifecycle” and “PreModelRequest and PostModelRequest”](https://learn.chatgpt.com/docs/hooks).

**Constructed counterexample trajectories:**

1. **Replenishment through repeated control calls.** The server accepts an opening based on session, turn and model fields, which do not identify a unique request attempt. A repeated or agent-issued opening is treated as a new allocation during one actual request interval. Each allocation individually respects its cap, while their combined release exceeds the promised interval cap. The proposal specifies neither a protected control-call origin nor an idempotent attempt identity rejecting this trajectory. This is an admitted design gap, not a demonstrated Codex exploit.
2. **Missed seal.** UPMS has an open allocation. The next pre-request callback fails before sealing it; the runtime proceeds. “No open interval” refusal does not help because the old allocation remains open. This establishes a failure of the promised sealing correspondence, not by itself proof of a byte-cap overrun.
3. **Ambiguous recovery.** A callback times out after changing server state, or a delayed opening arrives after a newer transition. Without defined ordering and duplicate handling, retrying may replenish twice or reopen an obsolete interval.

P-4’s unresolved `_meta` protection cannot be assumed to authenticate these new control operations. Trusting a hook definition authorizes its execution; it does not independently prove that the receiving server can distinguish that call from an ordinary agent call.

The capacity calculation also needs explicit unavailable cases: missing `token_usage`, failed/cancelled requests, changed models, compaction, stale limits and nonpositive *R*. Historical usage is not automatically a measure of current context occupancy.

**Consequence:** The proposed hook probe could pass its happy path while the interval guarantee remains unestablished. D is not yet a complete resolution of F-G0-58 or SC-P6-01.

**Bounded repair:**

- Define authoritative opening/sealing identity and distinguish lifecycle control from ordinary reads.
- Make duplicate and stale transitions harmless, with ordering against release commits.
- Define startup, failure, timeout, restart, resume, fork and compaction behavior without granting an unverified fresh budget.
- Define *R* as an explicitly historical metric, its units and refusal domain. Do not call it actual remaining room.
- Include all memory-bearing responses and repeated deliveries in the same charging rule.

The next probe should retain both runtime-side attempt events and server-side transitions, and exercise duplicate calls, ordinary-agent attempts to invoke lifecycle controls, unavailable servers, timeouts before and after state changes, missing usage, retries, compaction and restart. A logging run can establish observed fields and ordering. It cannot alone prove authentication, failure closure or the universal absence of bypasses.

If only notification-defined service intervals can be established, name that guarantee accordingly. Do not infer complete model-request mediation from diagnostic notifications.

### F-G0-66 — D4 evidence: the telemetry trace lacks a retained successful-workload discriminator

**Subject:** Probe results revision 2 §2 P-7 and §4; `p7_telemetry_trace.sh`.

The retained summary says:

```text
default inet_connect_attempts=1
api_disable inet_connect_attempts=1
env_disable inet_connect_attempts=0
```

The traces agree. The first two show a connection attempt to `127.0.0.1:3128`; the environment-disabled trace is empty. The destination beyond that proxy is correctly identified as an author observation without a retained proxy log.

However, the script discards workload stdout/stderr, does not retain the traced command’s exit status, and records no successful session-creation marker. Its shell uses `set -u`, not a failure check that validates each workload.

**Counterexample trajectory:** The environment-disabled process fails before completing session creation. Its connect-only trace is empty and the summary still reports zero attempts. That artifact is indistinguishable from successful execution without connection attempts.

The separate processor JSON files report successful inference with `ORT_DISABLE_TELEMETRY=1`, which is useful supporting evidence. They do not authenticate completion of the traced invocation.

**Consequence:** The connection counts are supported. The stronger §4 statement that the record establishes that the variable “stops ONNX Runtime's outbound attempt” remains indicative rather than independently discriminating evidence of the complete claimed experiment. This does **not** invalidate the retained processor timing or output comparisons.

**Bounded repair:** Retain exit status and a successful-workload marker alongside each trace, with effective configuration and observation duration. Until then, report the exact observed counts and qualify the causal mitigation claim. The complete profile’s deny-other-egress case remains unexecuted.

### F-G0-67 — D4 profile fidelity: the capacity row still contradicts the corrected P-1 interpretation

Profile 0.9 §3.4 retains:

> P-1 measured 2.0 bytes of table per payload byte for small rows, which does not yet include indexes

Probe results revision 2 §2 correctly says:

> includes the probe table's own primary-key index

The script computes the table ratio using `pg_total_relation_size('probe_event')`; the retained numbers are 811,008 table bytes and 405,153 payload bytes.

**Counterexample trajectory:** A worker uses profile §3.4 to add an assumed missing primary-key-index allowance to that ratio, or treats it as an index-free baseline. The same evidence receives two incompatible interpretations.

**Consequence:** F-G0-60’s corrected footprint interpretation has not propagated completely into the current profile. The larger capacity estimate remains unverified regardless.

**Bounded repair:** State that the ratio includes the synthetic table’s own index, while excluding any demonstration of the complete D4 schema, derived indexes, payload arrangement, backups and workload. Also update Appendix A’s observed-facts reference from revision 1 to revision 2. These are bounded documentary repairs, not evidence that 64 GiB is sufficient.

### F-G0-68 — D4 gate guidance: historical finding reconciliation must not be presented as optional

Confirmation revision 2 §1 says:

> If the owner wants Gate 0 to rest on a complete reconciliation

Core §18.1 already requires each identified historical review finding to be checked against the operative body text, and states:

> a finding closes only when the operative text resolves it

**Counterexample trajectory:** The owner confirms the direction, declines the offered ledger, and a later worker interprets the conditional wording as making the underlying reconciliation optional.

**Consequence:** Direction confirmation is correctly separated from technical closure, but the remaining Gate 0 obligation is described too discretionarily.

**Bounded repair:** State that the required historical finding checks remain outstanding unless applicable evidence establishes them. A new ledger is one way to present those checks; that particular format is optional. Waiving the parent obligation would require a separate owning decision.

This is **nonblocking for the bounded direction-and-row confirmation answer**, because the record explicitly says that answer closes no technical finding. It does not reopen the original false-coverage assertion of F-G0-64.

## 3. Disposition of F-G0-56 to F-G0-64

“Closed” below concerns the stated documentary defect within this review’s scope. It does not mean implemented, qualified or ratified.

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-G0-56 — empirical tokenizer bound** | **Closed by withdrawal of the unsupported claim** | SC revision 2 §2.3 rejects request-count attribution and sample-based proof. D explicitly makes no token claim without D2’s accepted bound. No applicable bound for the pilot model has been established. |
| **F-G0-57 — previous count called remaining room** | **Original B claim withdrawn; replacement pending** | D adds reservations and names a weaker historical quantity while disclaiming intervening content. This repairs the former equivalence claim, but does not yet establish *R*’s operational applicability or refusal domain. |
| **F-G0-58 — release versus assembly, retries** | **Principles corrected; operational replacement incomplete** | SC §2 preserves release/consumption separation and the logical-result/delivery distinction, and requires I-6 revision. F-G0-65 identifies remaining lifecycle and authority gaps. |
| **F-G0-59 — P-5 population and capture claims** | **Closed for the narrower report** | Counts and build-entry interpretation match the output; census limitations and adapter gaps are explicit. Complete adapter coverage remains unestablished. |
| **F-G0-60 — P-1 bookkeeping** | **Closed for the revised acknowledgement-set claim** | Progress and exit reasons are retained; the COMMIT-return/side-file boundary is explicit. Migration, quota and other fault classes remain excluded. Profile projection still needs F-G0-67. |
| **F-G0-61 — P-7 comparisons and telemetry** | **Comparison and latency reporting repaired; telemetry support remains qualified** | Unrounded confidence representations and effective environment are now retained. Connection traces add evidence, but F-G0-66 limits the mitigation conclusion. |
| **F-G0-62 — P-9 proxy promotion** | **Closed by accurate downgrade** | The record no longer claims the complete pass condition. Missing debt and real-segment sizing are explicit; the ingestion counter’s longer interval is disclosed. |
| **F-G0-63 — owner decision fidelity** | **Closed in the erratum and corresponding profile rows** | OpenBao is the accepted recommendation; substitutions require their own evidence. D-130’s condition remains operative, and dependency-wise execution is identified as unconfirmed author interpretation. |
| **F-G0-64 — confirmation overstates earlier review coverage** | **Closed for confirmation fitness** | The record quotes the inherited review limits and explicitly says direction confirmation closes no technical finding. Historical reconciliation remains a separate obligation; F-G0-68 corrects its gate guidance. |

## 4. Probe adequacy decisions

“Adequate” means adequate for the bounded claim identified here, not implementation qualification.

| Probe | Decision |
| --- | --- |
| **P-1** | **Adequate for the revised logged-acknowledgement/process-kill observation; not adequate for the complete P-1 condition.** |
| **P-2** | **Unavailable; not run.** No backup/restore or node-loss pass. |
| **P-3** | **Unavailable; not run.** No recovery-log replication/reconciliation pass. |
| **P-4** | **Adequate for the observed identities and conservative fallback; not adequate for protected identity or unshared-context claims.** |
| **P-5** | **Adequate for format discovery and the disclosed small positive adapter check; not adequate for complete adapter coverage.** |
| **P-6** | **Adequate negative evidence that no conforming allocation path has been demonstrated.** Hook feasibility remains unmeasured; supported-path exhaustion is not established. |
| **P-7** | **Adequate for sampled processor determinism and component latency.** Telemetry connection counts are supported; the stronger mitigation conclusion remains qualified by F-G0-66. No complete egress or retrieval-system pass. |
| **P-8** | **Unavailable; not run.** No KMS/key-inventory pass. |
| **P-9** | **Adequate proxy timing evidence only; not adequate for the complete P-9 condition.** |
| **P-10** | **Unavailable; not run.** No secondary-node latency pass. |

### P-1 rerun

The five new acknowledgement populations are **190, 148, 272, 130 and 241**, totalling **981**. Every round reports `commit_failed:AdminShutdown`, writer return code zero, positive progress and zero missing acknowledged IDs. The checksum report records zero bad blocks.

The writer’s zero return code reflects its handled termination; the retained reason is what distinguishes the observed server-related exit. The claim properly covers IDs whose COMMIT returned **and** whose acknowledgement was fsynced to the side file. It does not cover an unrestricted population of all successful COMMIT returns.

This is useful evidence against process-kill loss for that set. It establishes neither the full UPMS commit protocol nor power-loss, node-loss, migration or quota behavior.

### P-5 adapter check

The retained adapter output supports:

- Original/resumed session: two expected prompts, each captured once; no unexpected class-R item.
- Fork and separate session: the second expected prompt captured once in each; no unexpected class-R item.
- One harness-origin user-role item excluded in each non-fork session.

It also reports class-M captures beyond the expected final `done` replies: four captures in the original session, two in each other session, with respectively two, one and one classified as `M_other`. Revision 2 does not claim these prove complete assistant-output fidelity.

The fork overlap is a content-hash overlap, not proof of replicated historical occurrences. Reusing the same prompt prevents that distinction, as the revised record correctly discloses. Raw source sessions were not included in this review, so I inspected the checker and retained comparison rather than independently repeating source-to-adapter verification.

The population corrections match `p5_structure.json`: **92 files, 28,452 parsed records and 102 session-metadata entries**, whose build counts are **48/45/9**. These counts do not establish per-build completeness.

### P-7 rerun

`langid()` now uses `repr(v.value)` rather than six-decimal rounding. The comparisons therefore retain the floating-point distinctions hidden by the earlier representation.

All three retained processes report digest `a78b8b77633eef38`, successful within-process comparisons, equal batch/single embeddings and maximum absolute batch difference zero. The digest represents the constructed output, including truncated embedding hashes; it is not a retained dump of every raw output.

Combined processor p95 values are:

| ONNX threads | Combined warm p95 |
| --- | ---: |
| 1 | 15.127 ms |
| 4 | 6.571 ms |
| 8 | 5.529 ms |

These support the sampled component-feasibility conclusion. At four threads, subtracting 6.571 ms from 500 ms gives **493.429 ms of nominal arithmetic headroom**, not a measured system margin or a guarantee about combined latency percentiles.

The three JSON files also retain `ORT_DISABLE_TELEMETRY: "1"`. Telemetry evidence is materially improved, with the remaining discriminator gap stated in F-G0-66.

### P-9

The retained result supports a **21.2-second rewrite of a 1,917,018,112-byte proxy**, with zero target postings remaining. The 24 ingestion events belong to the longer ingestion-thread lifetime. Purge debt, the largest real segment and aggregate lifecycle behavior remain unmeasured. The revised downgrade is appropriate.

## 5. Profile, confirmation and erratum fidelity

### 5.1 Profile change map

I applied **P.9.1 through P.9.9** sequentially to profile 0.8 in memory. Every old passage occurred exactly once. The reconstructed bytes matched profile 0.9:

`dc214a98a4b13292ecdb86374141c3fa7853318676f126d27f4354c7d044ff03`

**Revision fidelity passes.** F-G0-67 is a retained semantic inconsistency, not an undeclared edit.

### 5.2 Confirmation revision 2 is fit for its bounded owner answer

The inventory contains **100 unique IDs, D-1 through D-100, with none missing**. Its decision table is unchanged from revision 1 except for the D-16 locator correction; §3 is unchanged. The four superseded, three undecided and four moot rows leave 89 in-force rows as stated.

That verifies inventory and revision fidelity. It does not independently authenticate the historical acceptance provenance or revalidate every D-100 completion.

The record now states:

> **Confirming the direction closes no technical finding**

Its quotations of the 6.21 review’s coverage limits agree with that review’s **Parts not read** and §5.3. The original proposal’s exact-text NO-PASS is preserved.

**Decision: fit for the owner to answer “Confirm as listed,” understood exactly as direction-only acceptance and the listed decision confirmations/resolutions.**

That answer does not:

- accept the proposal’s differing contracts as specifications;
- certify complete historical finding reconciliation;
- close SC-P6-01;
- pass Gate 0 or qualify implementation.

F-G0-68 is a bounded correction to the remaining gate guidance, not a reason to withhold this explicitly limited confirmation.

### 5.3 Erratum 1 is adequate

The erratum accurately distinguishes the accepted recommendation **“Local OpenBao with replicated storage”** from a delegated alternative product.

It also preserves **“Yes, once questions 3 to 5 are answered”** and identifies dependency-wise execution as the author’s interpretation, not a separately confirmed owner waiver.

**Decision: adequate as a correction of the author’s recording.** It decides nothing new, supplies no missing infrastructure and does not retrospectively establish prerequisite completion.

## 6. Deliverable decisions and remaining Gate 0 closure

| Deliverable | Decision |
| --- | --- |
| **Profile 0.9** | **NO-PASS.** |
| **D4 specification 0.9** | **PASS retained as a Gate 0 specification deliverable. D-123’s condition remains satisfied.** |
| **Evidence specification 1.6** | **PASS retained as a Gate 0 specification deliverable. D-123’s condition remains satisfied.** |
| **SC-P6-01 revision 2** | **Challenge sustained; improved proposal, incomplete replacement.** |
| **Confirmation revision 2** | **Fit for the bounded direction-and-row answer.** |
| **Owner-decision erratum 1** | **Adequate.** |

The unchanged specifications retain their reviewed contracts, including refusal when a conforming allocation is unavailable. Their PASSes do not transfer to a prospective byte-interval replacement. Accepting C or D requires affected revisions and review.

Profile 0.9 still lacks:

1. A demonstrated conforming context path or accepted replacement.
2. Concrete secondary machine, site, endpoints and failure domains.
3. Concrete KMS recovery and off-node credential/unseal arrangements.
4. Provisioned encrypted allocation and resolved storage interpretation.
5. P-2, P-3, P-8 and P-10 evidence.
6. Complete required storage/purge feasibility evidence and a bound capture choice.
7. The owner’s proposal/decision confirmation and applicable historical finding reconciliation.
8. Remaining product acceptance, specification-freeze and evaluation-freeze closure.

P-4’s conservative fallback remains available. Proving distinct unshared sessions is not mandatory when that fallback is retained; it also does not authenticate D’s new interval controls.

D-132’s post-calibration values remain deferred. Their absence is not a newly introduced immediate Gate 0 blocker.

These decisions do not ratify either specification, pass Gate 0, authorize implementation or qualify a running service.

## 7. Evidence, tensions and execution limits

The local tension search covered the bound package, relevant parent and ratification passages, the preceding review, and targeted workplan-index and semantic-history entries. It was not an omission-free search.

| Recorded subject | Entries and treatment |
| --- | --- |
| **SC-P6-01**, asserted by Claude AI | Revision 1 raised the challenge and recommended B; the Codex 1.7 review sustained the demonstrated-integration challenge and rejected B. Revision 2 withdraws B and proposes D/C. This review sustains the challenge and identifies F-G0-65. |
| **F-G0-56–64**, asserted by Codex AI | Revision-2 documents carry Claude’s repair claims. This review’s bounded assessments are in §3. |
| **SC-G0-01**, asserted by Codex AI | The decision record supplies D-123’s exact three-surface acceptance. This review retains that scope disposition; it grants no additional product surfaces. |
| **F621-01**, asserted by Codex AI | Retained open in the ratification records. This review makes no independent runtime or qualification closure claim. |
| **D-101 adequacy challenge**, attributed in project records to Claude on the expanded requirement | Indexed as a larger-scale architecture challenge; the retained 6.21 review distinguishes it from a demonstrated defect of the pilot envelope. No larger-profile qualification is established here. |
| **Original proposal findings**, asserted by Codex AI | Exact proposal remains NO-PASS. Confirmation revision 2 now disclaims exhaustive closure evidence. That reconciliation was not performed here. |
| **D2 empirical reliability and affordability questions** | D2 §14 and its ratification retain them as open. These feasibility probes do not answer them. |

Native issues and original owner conversations were not searched. Documented asserters and quotations remain recorded claims, not independently authenticated conversations. No new defect in accepted D1 or D2 is established within this review’s limited scope.

**Executed here:** Read-only hashing, text/source inspection, JSON inspection, inventory checks, predecessor comparisons, in-memory profile reconstruction and official-documentation retrieval. No installation, database operation, inference, network-denial experiment, UPMS test or probe ran.

**Realized-result envelope:** Retained probe results and their generating source, assessed for consequences to gate decisions, durability, capture, context accounting, egress and lifecycle feasibility. Secondary/KMS behavior, actual segment behavior, complete capture, retrieval quality and end-to-end performance remain materially unexamined.

**Variants and selection:** Revision 2 reports two completed P-1 runs after two failed starts; two P-5 census runs and one adapter check; one P-6 byte-bound run and one untrusted-hook attempt; eight P-7 processor runs and one telemetry trace; and one P-4 and P-9 run each. Those are author-reported lineage counts. Earlier replaced outputs, discarded census output and the untrusted-hook attempt’s raw record were not independently inspected here. Complete historical selection remains unverified. I executed or selected no product variant.

No retention policy or product inspection surface changed. This final review is the authorized persistence artifact; the invoking process is responsible for saving it. No file was edited, created, renamed or deleted, and no writing Git command ran. HEAD remained unchanged.

## 8. Questions and required decisions for the owner

1. Should D3 develop a historical-capacity-dependent byte release rule, or a simpler fixed byte release rule? Either needs explicit acceptance of the weaker guarantee.
2. After reviewing the exact hook configuration through the ordinary trust mechanism, should a diagnostic probe be authorized with the failure and duplicate-control cases in F-G0-65?
3. Which secondary machine, site, service endpoints and failure domains should be bound?
4. Where will OpenBao recovery/unseal material reside, and how will surviving key state be demonstrated?
5. How will the encrypted 64 GiB allocation, disk-capacity interpretation and swap/temporary-file residuals be resolved?
6. Should the pilot use MCP-only capture with declared gaps, or continue qualifying a build-bound session-log adapter?
7. Does the owner confirm or reject the author’s dependency-wise interpretation of D-130?
8. Does the owner confirm the direction and decision rows in confirmation revision 2? Independently, the historical finding checks required by core §18.1 must remain on the Gate 0 closure path.
9. After calibration, which qualification claims, limits and generation/adjudication resources should be bound under D-132?

