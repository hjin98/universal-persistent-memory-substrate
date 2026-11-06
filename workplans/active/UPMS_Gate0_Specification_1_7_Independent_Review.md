# UPMS Gate 0 Specification Package 1.7 Independent Review

**Model family / model name:** OpenAI GPT family / Codex, GPT-6-based. The exact serving-model identifier is not exposed to this reviewing context.

**Date:** 6 November 2026, America/Chicago.

**Repository binding:** Branch `upms-candidate-6-d1-formulation`; HEAD `ac0092b2022fac928343e2f5d5aebb16a307a33e`. Both match the request.

**File identities:** Paths in the following two tables are relative to `workplans/active/`, except those beginning `probes/`, which are relative to the repository root. Inclusion establishes inspected or verified identity; the coverage statement below distinguishes substantive reading from hash verification.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Gate0_Specification_1_7.md` | `4fca785b23710763d389f7322ce0e64279959bd23afb5e859ef7d8dce977998d` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_8.md` | `c7ad614bbd95be4852bd008ea8dd6ef9bb06a1c6910c1aa1f1ec09595fd1c295` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_8_Change_History.md` | `1e9370f7b3ceb1e0319af93361010ea79385e699916fa8db46402ea8f46abf98` |
| `UPMS_Gate0_Probe_Results_2026-11-06.md` | `568a10ab1de91e945bc18124bde30576abbf3145fc7eb3f31121d30cd27bc482` |
| `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06.md` | `02e210f19fa16565e4686747f0b2fc045f7f3c1a02400a15aac5cc921d50c1e4` |
| `UPMS_Gate0_Confirmation_Record_Proposal_D1_D100_2026-11-06.md` | `44b0961caff4834a302740a796c3eb27dfa0b660d36a10375cdca1ee41962084` |
| `probes/gate0/conda-explicit.txt` | `36bc191ae17f8854bedf0f070bf5baad7f0e01bbd0b21469362e4788c85f97cf` |
| `probes/gate0/p1_storage.py` | `f063281e55c2c12e1c1dbf3ca4147f53a45311aa55befb6d9cd7da6a1cc7bb9d` |
| `probes/gate0/p4_probe_mcp_server.py` | `7d2151dc75feeafed0c2b2dedd69a9cb4577b86dee6c305aba0204cc8d3d47e6` |
| `probes/gate0/p5_session_structure.py` | `48c41f91c3723a1f8b8dbf2f4ee61317aef52882bb21070a716d822919a7d65a` |
| `probes/gate0/p6_byte_bound.py` | `8ca402ca179171b32729762545fb8d1344f911d90e788cd4ff23c4867000b3f5` |
| `probes/gate0/p7_processors.py` | `48cb8e155bd600fbce07e5c4abf77581e190bd7e01aba4d033738bcdf913eab9` |
| `probes/gate0/p9_purge_proxy.py` | `6451cea487509db7de3c84788c3798b7dbf49cb497fa7fb1b10df5b90ac951c4` |
| `probes/gate0/pip-freeze.txt` | `2d6c1885959ff9e7378efa88e473cf61ee55a082e7dde7240a65f82dd6c49d5a` |
| `probes/gate0/README.md` | `49cb0beac386de76ad62bd56137dfce6fd1d8632ba8e8ff21d08cf3e19606048` |
| `probes/gate0/results/p1.json` | `efdae1d8a81fc658fa15c84a77bb78cba4103547f45d16c31bf9c8b51750c3af` |
| `probes/gate0/results/p4_mcp_observations.json` | `63ec7e5ec82f41e64137b86410392333846fa11ec31d9101289f4e13ed7967c3` |
| `probes/gate0/results/p5_structure.json` | `76552f8933457702821c5464e642e89e4e069552d525d891f3c4a8de9572e8ac` |
| `probes/gate0/results/p6_byte_bound.json` | `61728a18a5d16f8631f668fc7b844b06ac3dd5f7d3588283814f0d7af06cd03b` |
| `probes/gate0/results/p7_threads1.json` | `df04b65d5b947eaa645093b25df50578d1f7653e92aa3940cad61fc3ae3e3261` |
| `probes/gate0/results/p7_threads4.json` | `e7e8866786b8e16e8c57a639adb6ed0e7d26b6a714c261683cff9ff94c6d4927` |
| `probes/gate0/results/p7_threads8.json` | `e13c54c3c3832e0078b92a6c3158f81778508fe51e4675ad8a75406d49767402` |
| `probes/gate0/results/p9.json` | `ab8800ebadcd13d01e9fbd87bfdd27afa54c7e02c8d51e03ad52081b193d9a1b` |
| `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |
| `UPMS_Gate0_Owner_Questions_2026-11-06.md` | `14f95265796956beb409b6f732a8be114813c3c9c78edcc5002de5437bbf77a0` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` |
| `UPMS_Gate0_Specification_1_6_Independent_Review.md` | `cae0937cc9dbdccc4b59b505dd3c997a9a02be33f4e85d65aa1d09c6fc5e5b7a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` | `827271d79b9c637fb41e89756a2f446a2862bec10871a934c7fb01cf1023e0a5` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` | `0053686dad6d1ca88d6b95daa9c22120c8eb4a08c3f43dc58d6053735b3dcbdc` |
| `UPMS_Theory_Evidence_Proposal_v0.1_Independent_Review.md` | `cf7433bf6fe7225ef096971ce2ec3e6b4c4af7c2f7776a66fc9b891da79b79b1` |

Additional sources received targeted substantive inspection:

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_5.md` | `406cf3b44d1ece405bf6690b2aba0ba861d17a7abd116e604345362bd26bc750` |
| `UPMS_Architecture_Manual_Candidate_6_3_Change_History.md` | `c2a7ded8dd9198a92989c81ca8216718b7a3af8ff2875bf48cce60c40775e571` |
| `UPMS_Architecture_Manual_Candidate_6_5_Change_History.md` | `0fc9822778e3851fb7fec9593e1bfe150064e09a84982a02fe51aa4310ecd733` |
| `UPMS_Owner_Decisions_2026-11-03.md` | `c1455f6f11246f697d68be7a449472f28209826146bcf4940a761dcae7ebb79e` |
| `UPMS_Owner_Decisions_6_2_Review_2026-11-03.md` | `e47594521218b5124b6d9914b6cc3c988520af29edaf1a4466d8ea7cf433a485` |
| `UPMS_Owner_Decisions_6_5_Review_2026-11-05.md` | `8cc6ffc8e9bf89119a92b0500ac4be3fee9775e0d818821bfb30985ee0aa59fa` |
| `UPMS_Owner_Decisions_6_8_Review_2026-11-05.md` | `5e9b40d43746059cbd4f23ff671bab735af7eccec5b940d3a36890f24cec33e9` |
| `UPMS_Owner_Decisions_6_11_Review_2026-11-05.md` | `e9f0bd7e0abfd80fcdd763a61bb9542a027dff726bb6fced4a1681f4bc033295` |
| `UPMS_Owner_Decisions_6_13_Review_2026-11-05.md` | `e4bf98de8acb0f4dc11f27ed521e085e0f78b6cb9715bfe60aaad28e4b8cf343` |
| `UPMS_Owner_Ratification_D1_1_16_Core_6_17_2026-11-05.md` | `7c5a079342ed548cb78c78fff42ddd27731062ec9d27a6d72544c7568ca25310` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Candidate_6_21_Independent_Review.md` | `8f2b567b177e38da3938ac95d6dc443293d606de60012616b595b63d7f888c23` |
| Repository-root `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| Repository-root `workplans/README.md` | `cf5862f5e1b3982b4e146caeb50ac47eff496e7c7f99e10b7247c86a90e6e6db` |
| Repository-root `history/SEMANTIC_EVOLUTION.md` | `82966e02cdab7ee356cbc457722d587329e1e61a88fdd9c6af70b30a9d54009d` |

Procedural sources, relative to `/home/samjin/.codex/`:

| File | SHA-256 |
| --- | --- |
| `skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `skills/software-implementation/SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `skills/software-implementation/references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `skills/software-implementation/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |
| `skills/numerical-algorithm-design/SKILL.md` | `4de404bb9c1e24e82e0d26806b35a01b43b933e63294a54492769d6b6ec2826d` |
| `skills/numerical-algorithm-design/references/numerical-algorithm-design.md` | `f41f73eb5d3acb09ce7138e3f18ca5cb9c26e90a651f13548b8eee3fa7ecf267` |
| `memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Parts read and not read:** I read the request first and checked its own hash and every directly bound file with `sha256sum` before substantive review. I additionally checked all 31 source bindings in the confirmation record’s §4, including the annotated filenames and the proposal’s retained copy. The combined inventory contains **60 unique files; all hashes match**. Completion verification repeated those checks successfully.

I read profile 0.8, its complete change map, the probe-results record, SC-P6-01, the confirmation record, the questions and decision records, the preceding 1.6 review, every probe script, the environment lists and README. I inspected all fields of the small probe outputs; P-5’s large structure output received targeted inspection of counts, versions, provenance, roles and token/session paths.

Parent inspection concentrated on core §§1.1, 8.2–8.6, 10.4, 14, 16 and 18; D4 §§5–6, 10.9–10.10, 12.7, 13, 19 and 21–25; evidence §5, allocation-related mappings and relevant extensions; annex R1–R3, R9–R11 and R15–R18; and D2 §§7 and 12–14. These parents were not freshly reread throughout. The unchanged D4 and evidence specifications retain their preceding review history; this is not a fresh audit of all 608 inventory mappings.

Confirmation sampling covered candidate 5 §18.2, proposal §0.2, change history A.12 and the moved D-47–D-56 table, and the decision records identified above. It included every ambiguity in confirmation §3, but did not independently rederive D-100’s four completions against the complete current D1 body. Several other §4 sources received hash verification only: candidates 6.1 and 6.2, the A.27 index, the mathematics decision records, the 6.4 decision record, proposed decisions 6.6–6.9, and the retrieval/evaluation decision records.

The complete proposal-finding lineage, anonymous-review and later-slice annexes, native issues, original owner conversations, raw MCP logs, raw Codex session contents, installed binaries, model/tokenizer artifacts, network-denial logs, KMS and secondary services were not inspected. Embedded references were not recursively verified beyond the request and confirmation-source inventories.

**Reviewer continuity:** I am the same reviewer and family as the reviews of packages 0.1 to 1.6, the D2 1.4 to 1.7 reviews, the 6.18 to 6.21 reviews, the 6.4 to 6.8 and 6.12 to 6.17 reviews, the 6.11 cross-check and the three design-note critiques. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. Software-design, software-implementation and numerical-algorithm-design skills were applied. Memory supplied historical process guidance only; substantive findings below use current repository evidence.

**Evidence status:** Read-only documentary review of retained realized results. Constructed counterexamples below are not observed UPMS failures. No probe script ran.

## 1. Serious Challenge first

### SC-P6-01 — Sustained for the demonstrated Codex integration; option B is not an adequate resolution

**Earliest owner:** D3, core 6.21 §§10.4 and 14.2; D2 for the proposed measurement.

Core §10.4 requires:

> Mandatory runtime instructions, the current request, tool definitions and output allowance are reserved first

Core §14.2 requires:

> UPMS extras ≤ min(8,000 tokens, 20% of remaining input)

D4 §10.10 faithfully makes the integration responsible:

> The integration reserves once per model input and passes the same reference to every read whose result that input will contain.

It also states:

> a runtime that cannot meet it cannot read memory through UPMS.

The retained P-4 messages contain no remaining-input figure. They show three calls with one `itemId` and turn identity. The public-tokenizer experiment supplies no tokenizer or documented byte-level premise for the bound model. Consequently, **this package establishes no conforming agent-facing allocation path**.

That is sufficient to sustain the Gate 0 feasibility challenge. It does not establish the stronger universal claim that every supported interface or possible integration with Codex 0.166.0 has been exhausted. The retained messages and structure census are not an exhaustive interface investigation.

**Counterexample trajectory:** A pilot implements the accepted D4 refusal rules correctly. Codex supplies neither a valid allocation nor an established size measure. Memory-bearing results remain unavailable, so the intended Codex recall and continuity cases cannot run.

**Consequence:** D4’s fail-closed behavior remains coherent, while the demonstrated D3 deployment cannot provide its intended memory-reading service. Gate 0 remains blocked.

**Bounded repair:** D3 must obtain a demonstrated conforming runtime path or propose an explicitly different guarantee, with D2 measurement semantics, affected descendant revisions, independent review and owner ratification. The challenge itself changes no accepted text.

| Option | Assessment |
| --- | --- |
| **A — Accept unavailability** | Technically consistent with current contracts. It remains the operative interim behavior. D-131 directs seeking a different rule; it does not itself authorize reads or ratify another rule. |
| **B — Turn-scoped allocation** | **Not sound as written.** It could enforce an atomic budget on UPMS releases during a turn, but its *R* is not established remaining input, its empirical tokenizer check cannot justify the claimed bound, and its assembly/retry consequences are incomplete. Findings below specify these gaps. |
| **C — Fixed per-turn budget** | A potentially enforceable service-output policy once identity, units and concurrency are defined. It provides no guarantee about remaining model-input room. Near capacity it may exceed all available room. It needs an explicit changed product guarantee and owner acceptance; the current byte-to-token problem also remains. |

The choice is not established as B’s single disclosed weakening from per-input to per-turn accounting. B has additional measurement and observation gaps.

## 2. Findings by earliest owning domain

### F-G0-56 — D2: empirical request counts cannot establish the proposed token upper bound

SC-P6-01 §3 proposes:

> qualification checks the bound empirically from the per-request `input_tokens` the runtime records against the bytes UPMS released

D4 §10.10 currently permits the byte substitute only:

> for byte-level BPE tokenizers (each token covers at least one byte)

The retained P-6 experiment checks 11 fixed strings against two public tokenizers. Its code correctly describes itself as:

> A sanity check only: it cannot establish the tokenizer of the bound Codex model, which is not public.

**Counterexample trajectory:** UPMS releases text into a code cell. The cell prints only a short summary, or prints nothing. The next request’s token count therefore does not measure tokenization of the released text. Conversely, that count can increase because of unrelated tool output, assistant text or runtime additions. Even an isolated successful sample would not prove a deterministic bound for every admissible future string.

**Consequence:** The proposed check has neither the claimed attribution nor the force of a general upper bound. This is a defect in the proposed measurement, not a newly demonstrated contradiction in accepted D2 1.7.

**Bounded repair:** Obtain an applicable tokenizer or documented bound and account for the actual rendered representation and overhead. Alternatively, propose a byte-budget policy that makes no token-bound claim, or a separately defined empirical claim with its population, failure handling and assurance limits. D2 must distinguish these guarantees before D3 adopts one.

### F-G0-57 — D3: option B’s *R* omits costs already required by the parent

SC-P6-01 §3 defines:

> *R* = the model's input limit minus the input tokens of the session's latest model request

Its recommendation claims:

> Its one weakening, a per-turn rather than per-input share, is stated, bounded and measurable.

A previous request’s input count is not the remaining room after reserving the next input’s mandatory material and output allowance. Freshness within the same turn does not establish that equivalence.

**Counterexample trajectory:** A reported window is 100,000 tokens and the latest request used 90,000 input tokens. B allocates 2,000. Assistant/tool-call text, other results and required reservations consume another 9,000 before the next input. Only 1,000 remains before the UPMS result; B can still release 2,000. This occurs even before considering additional later inputs in the turn.

The retained structure output does not establish that `model_context_window` means the relevant input limit, how output reservations are represented, or when usage becomes durable relative to tool execution. SC-P6-01 §5 correctly leaves write ordering open, but resolving ordering alone would not resolve the missing costs.

**Consequence:** B does not preserve the claimed measured 20%-of-remaining share, even at its first read. The later-input weakening disclosed in its table is incomplete.

**Bounded repair:** Define the measured quantity, request/turn/window binding, accounting cut, mandatory and output reservations, intervening consumption, model changes, compaction and stale/unreadable-record behavior. Demonstrate those semantics on the bound runtime. If only historical unused-window capacity is observable, name that weaker quantity and seek acceptance of the resulting guarantee.

### F-G0-58 — D3: a release budget does not control assembly; retries and exposure must retain their existing owners

The probe-results record §3 appropriately says:

> what the model input contains is not observable by UPMS.

Core §8.2 deliberately records **release**, not confirmed consumption. D4 §13.1 says:

> A committed release record proves that UPMS released the content, not that anyone received or read it.

**Counterexample trajectory:** One result is charged once to a turn allocation. A persistent code cell retains it and prints it repeatedly, including in later turns, without another UPMS read. The model can receive multiple copies while UPMS’s release ledger remains within every turn budget. Alternatively, the cell discards the result: the release must still remain in conservative exposure ancestry.

Thus atomic drawdown can bound service egress; it cannot alone establish UPMS’s actual share of model inputs.

The current retry contract also matters. D4 §6.2 excludes delivery context from logical arguments and states:

> A retry with the same `request_id` and logical arguments but a new allocation or page is the same request

**Retry trajectory:** A mutation commits a preview result, delivery fails, and an exact retry occurs in another turn. Reusing the old allocation can bypass the new turn’s budget; including the new turn/allocation in the logical digest can wrongly produce `idempotency_conflict` or cause reexecution. A repeated delivery must retain the first logical result while checking current eligibility and charging its new release.

**Consequence:** B is not a complete replacement for the current integration contract. Evidence I-6 still requires:

> Every observed model input's UPMS results carry one `allocation_ref` and their combined size is within it

A turn-level release test would not satisfy that unchanged oracle.

**Bounded repair:** Keep release provenance and conservative exposure intact. Define atomic allocation identity and lifecycle, concurrent calls, expiry, restart, retries, failed sends and content-bearing mutation results. Preserve §6.2’s logical-result/delivery-context distinction. Revise I-6 to test the newly accepted property, including attempted bypasses; do not relabel turn accounting as proof of per-input assembly.

### F-G0-59 — D4 evidence: P-5 has a retained-output mismatch and overstates capture coverage

Probe results §2 says:

> from 89 recent local session files (28,356 records; content never read)

The bound `p5_structure.json` instead contains:

```json
"files": 92,
"lines": 28452
```

It also contains `session_meta.payload.cli_version` counts for **three** versions: 48 entries for `0.165.0-alpha.1.2`, 45 for `0.166.0`, and 9 for `0.162.1`. These are metadata-entry counts, not a demonstrated partition of files or turns by build.

The results record nevertheless says:

> The local session records hold every turn

Profile §3.2 says they:

> tag each content item's provenance

The script walks schema paths and aggregate enumerations, visits only the first 50 elements of each list, and retains at most 25 enumeration values per path. It does not join every content item to its provenance, compare captured turns with a known test conversation, or run the test adapter required by profile §6’s P-5 procedure.

**Counterexample trajectory:** A build records most turns correctly but omits one tool-origin user item, or stores provenance on only some message forms. The same role and provenance vocabularies remain present, so the structure census still looks successful.

**Consequence:** Useful format discovery is being promoted into complete capture evidence. The incorrect counts also break the record’s claim that every number comes from its retained outputs.

**Bounded repair:** Correct the counts and build scope in a new record. Describe the observed fields as candidate adapter inputs. Retain a synthetic, build-bound source-to-adapter comparison covering speaker/provenance alignment, missing records, forks, compaction, mixed-content messages and project filtering, with explicit gaps. No inspection of the owner’s real message contents is needed.

MCP-only’s declared capture limitation remains a viable owner choice. The stronger adapter coverage has not been established.

### F-G0-60 — D4 evidence: P-1 supports logged acknowledgements under process kill, with narrower bookkeeping limits

The results correctly report **969 total**, rather than summing the cumulative round counts. Every retained round reports zero missing logged acknowledgements, and the offline checksum check reports zero bad blocks.

The writer commits before:

```python
f.write("%d\n" % i); f.flush(); os.fsync(f.fileno())
```

The verifier derives the expected set solely from that side file. It waits for the writer but does not validate its exit reason or separately account for every successful COMMIT return.

**Counterexample trajectory:** A writer dies unexpectedly, or acknowledgement-file I/O fails after a successful COMMIT and before its ID is retained. That successful return is absent from the expected set. More generally, a failed writer can produce a vacuous zero-missing result unless population and exit conditions are checked. The present nonzero populations rule out complete vacuity in these retained runs.

**Consequence:** This is useful evidence that the logged acknowledgement set survived these five postmaster kills. It does not justify an unrestricted claim covering every observed COMMIT return or other fault classes.

**Bounded repair:** State the acknowledgement boundary precisely; validate writer outcomes and per-round progress, and account for the successful-return/logging interval. Retain the existing process-kill, migration and quota exclusions.

The missing migrations and unprovisioned quota are accurately disclosed. P-1’s measured `pg_total_relation_size` also includes the probe table’s own indexes; the absent capacity evidence concerns the complete D4 schema and indexes, payloads, backups and workload, not merely that small-table ratio.

### F-G0-61 — D4 evidence: P-7’s comparison and retained records do not support all its claims

Probe results §2 claims:

> Bit-identical outputs (language confidences, segmentation, stems and embedding bytes)

However, `langid()` converts confidences using:

```python
round(v.value, 6)
```

before both within-process comparison and output hashing.

**Counterexample trajectory:** Two raw confidences lie just below and above 0.8 but round to the same six-decimal value. The probe can report identical outputs even though the unrounded values differ across the parent’s language-detection threshold.

The retained outputs do support equality of the reported digests across the three retained processes, successful within-process comparisons of the represented outputs, and the reported batch-versus-single embedding comparisons. They do not retain full raw confidence comparisons.

The telemetry assertion is a separate retention gap. The results say:

> `ORT_DISABLE_TELEMETRY=1` does (verified under an egress-denying sandbox)

Neither the retained JSON nor `p7_processors.py` records the environment value, network policy, attempted connections or the comparison with `disable_telemetry_events()`. Those are author-reported observations without retained discriminating evidence in this package.

**Consequence:** The broad bit-identity and verified-egress-fix claims are not independently supported as written. The timing measurements remain useful: the 4-thread combined processor p95 is 6.419 ms on these short fixed texts. Subtracting that from 500 ms gives about 493.6 ms of nominal headroom, not a measured retrieval-system margin.

**Bounded repair:** Compare and retain unrounded confidence representations, accurately describe the digest comparison, and retain the environment and network-denial evidence. Report processor latency as a component measurement. The proposed deny-other-egress qualification case is appropriate, but has not run as retained evidence here.

### F-G0-62 — D4 evidence: P-9 measures a useful proxy, but does not meet its complete stated condition

Profile §6 requires:

> Rewrite time and purge debt recorded.

D4 §12.7 defines purge debt as:

> bytes and segments awaiting rewrite, and mirror objects awaiting deletion

The output contains the proxy’s size, rewrite time, rate, target-posting count and ingestion counter. It contains no purge-debt measurement, and no binding from its 1.92 GB table to the largest segment allowed by the real sizing rule.

**Counterexample trajectory:** The proxy finishes quickly, while a real segment requires additional tier work, temporary-output cleanup or mirror/standby coordination. Its maximum size and pending debt remain unknown. The proxy result is unchanged.

There is also a timing qualification: the ingestion thread starts before the rewrite timer, while its counter is read after the post-rewrite target query. Therefore `ingested_during_rewrite: 24` is not an exact count restricted to the timed 21.2-second interval.

**Consequence:** The result is adequate evidence of this PostgreSQL proxy rewrite, not evidence that the complete P-9 condition or real-segment target was met. The distinction from aggregate T168 is correctly retained.

**Bounded repair:** Preserve the proxy observation, remove the “met” promotion, record the missing debt/sizing evidence, and measure the real segment boundary when available. Retain overlapping ingestion timestamps and worker failures. Do not transfer the proxy’s three-orders-of-magnitude time ratio into an established production purge guarantee.

### F-G0-63 — D4 authority recording: the accepted recommendations must remain distinguishable from author interpretations

The decision record’s opening safeguard is sound:

> where it says more than the owner was shown, the recommendation as shown governs.

Most profile bindings respect it: D-125 remains directional, D-127 remains unimplemented, D-129 leaves capture undecided, and qualification values remain deferred.

Two qualifications should remain explicit:

| Item | Fidelity assessment |
| --- | --- |
| **D-126** | The questions file’s recommendation is “Local OpenBao with replicated storage”. The decision record and profile broaden the recorded choice to OpenBao **or HashiCorp Vault**. Vault was an offered alternative, but the accepted recommendation specifically names OpenBao. A conforming alternative may remain available under core §17.1’s D4 product delegation; it should not be attributed as the owner’s selected recommendation. |
| **D-130** | Question 8 recommends “Yes, once questions 3 to 5 are answered”. D-130 expressly labels dependency-wise execution as the author’s reading. The record does not establish that the owner separately waived that condition or named the missing services. The dependency-wise interpretation is plausible, but remains an interpretation subordinate to the bound recommendation. |

**Counterexample trajectory:** A later worker treats the expanded D-126 wording as a direct owner choice of either product, or D-130’s interpretation as proof that every original prerequisite was satisfied.

**Consequence:** Delegation or interpretation can be mistaken for a recorded owner selection.

**Bounded repair:** Record OpenBao as the accepted recommendation and identify alternatives as delegated choices. Preserve D-130’s quoted condition and distinguish authorization from prerequisite completion. These issues do not establish that probe results are fabricated or invalidate the owner’s express acceptance of D-123.

### F-G0-64 — D4 review-evidence reporting: the confirmation record overstates the 6.21 review’s coverage

Confirmation §1 says:

> The author cannot verify that every proposal finding is answered; that check is the core's §18.1 item, which the 6.21 review passed.

The 6.21 review’s **Parts not read** expressly states:

> Earlier review chains were not recursively reaudited.

Its §5.3 says:

> Their original evidence chains were not freshly reaudited.

Its §7 verdict is **PASS for Gate 0 entry**, explicitly within its review scope. It is not an unqualified attestation that every historical proposal finding was independently checked and closed.

**Counterexample trajectory:** The owner answers “Confirm as listed” believing that §1’s stated complete proposal-finding check has occurred. A carried finding outside the 6.21 review’s fresh coverage is thereby treated as independently closed.

**Consequence:** The proposed blanket answer is offered on an overstated evidential premise. This blocks calling the confirmation record fit for that answer as written.

**Bounded repair:** Retain the exact proposal NO-PASS and direction-only recommendation, but state the actual scope of the inherited reviews. If Gate 0 requires a complete historical-finding reconciliation, provide a bounded ledger checked against operative successor text. Otherwise make clear that direction confirmation closes no unverified technical finding.

This repair concerns the confirmation record. It does not overturn the ratification of D1 1.20 or core 6.21.

## 3. Probe adequacy decisions

“Adequate” below concerns the stated, bounded feasibility claim. It is not implementation qualification.

| Probe | Decision |
| --- | --- |
| **P-1** | **Adequate for the narrower logged-acknowledgement/process-kill observation; not adequate for the full P-1 pass condition.** Migration and quota evidence are absent, and F-G0-60 bounds acknowledgement bookkeeping. |
| **P-2** | **Unavailable; not run.** No backup/restore or node-loss pass. |
| **P-3** | **Unavailable; not run.** No recovery-log replication/reconciliation pass. |
| **P-4** | **Adequate for observed start/resume/fork/separate-session identities and for selecting the conservative fallback.** Not adequate for unforgeability, compaction persistence or proof of unshared model context. Profile §3.2 correctly retains the conservative group rule. |
| **P-5** | **Not adequate for the complete capture claim as written.** Useful structural discovery; wrong reported counts, mixed build scope and no retained adapter coverage test. |
| **P-6** | **Adequate negative feasibility evidence that no conforming path has been demonstrated.** The public-tokenizer sanity results agree with their output. They establish neither the bound model’s tokenizer premise nor exhaustive absence of other supported integration paths. |
| **P-7** | **Not adequate for all claims as written.** Adequate sampled processor timing and represented-output comparisons; raw-confidence bit identity and the telemetry mitigation lack the claimed retained support. |
| **P-8** | **Unavailable; not run.** No KMS/key-inventory pass. |
| **P-9** | **Adequate proxy timing evidence only; not adequate for the complete P-9 pass condition.** Purge debt and the largest real segment remain unmeasured. |
| **P-10** | **Unavailable; not run.** No secondary-node capture/barrier latency pass. |

The results record’s limits are therefore **incomplete**. Its explicit exclusions are useful, but must also include the measurement, population, retention and observation limits identified above.

## 4. Profile fidelity and remaining Gate 0 closure

### 4.1 Change-map reconstruction passes

I applied **P.8.1 through P.8.23** sequentially to the complete profile 0.7 bytes **in memory**. Every old passage occurred exactly once. The result matched profile 0.8 byte for byte:

`c7ad614bbd95be4852bd008ea8dd6ef9bb06a1c6910c1aa1f1ec09595fd1c295`

No undeclared profile edit was found. Exact reconstruction establishes revision fidelity, not correctness of the new assertions.

### 4.2 Owner decisions are substantially preserved, with the qualifications above

| Decision | Profile assessment |
| --- | --- |
| D-125 | Faithfully records direction while leaving machine, site, endpoints and failure domains open. |
| D-126 | Correctly retains qualification and credential gaps; the owner-selected recommendation should be OpenBao, with Vault distinguished as an alternative. |
| D-127 | Correctly distinguishes accepted encryption/capacity intent from provisioning. The LUKS2 arrangement remains an author proposal, with swap and temporary-file residuals disclosed. |
| D-128 | The lifecycle and concurrency values match the bound profile proposals. |
| D-129 | Correctly keeps the default grant and leaves capture choice to the owner after P-5. Running P-5 does not itself select option (b). |
| D-130 | Authorization is recorded; its dependency-wise reading must remain an interpretation. |

Profile §6’s statements that P-5/P-7 met their conditions and P-9 met them on a proxy need correction under this review. The P-1 qualifications must remain visible.

### 4.3 Profile 0.8 is NO-PASS

Remaining Gate 0 blockers include:

1. A conforming context-allocation path or reviewed and ratified replacement for the challenged D3 rule.
2. Concrete secondary services, locations, endpoints and failure domains.
3. Concrete KMS operation and recovery arrangements, including surviving key state and off-node recovery material.
4. Encrypted storage and enforced allocation, with the disk-capacity interpretation resolved.
5. P-2, P-3, P-8 and P-10 evidence.
6. Corrected and sufficiently bounded P-1/P-5/P-7/P-9 evidence, and a bound capture choice.
7. Proposal and D-1–D-100 confirmation through a faithful record.
8. The remaining product acceptance, specification-freeze and evaluation-freeze obligations of core §§16 and 18.1.

P-4’s conservative fallback is permitted by its parent; proof of distinct, unshared sessions is not mandatory if that fallback is retained. It cannot supply an unforgeable turn key for B without additional evidence.

D-132’s post-calibration values remain deferred. Their absence is not a new immediate Gate 0 blocker.

## 5. Confirmation-record fidelity

### 5.1 Inventory and sampled resolutions

The table contains **100 unique IDs, D-1 through D-100, with none missing**. Its stated categories account for all 100: 89 in force, four superseded, three undecided proposals and four moot. This is an inventory check, not independent authentication of every historical acceptance.

| Sample | Assessment |
| --- | --- |
| D-1, D-9, D-16, D-18, D-19 | Candidate 5 §18.2, A.12 and the D-37 record support the distinctions between old proposed wording, later confirmation and amendment. |
| D-20–D-36 | The sampled summaries preserve proposal §0.2’s direction and decision sequence, including D-26 → D-31 → D-32 and the later D-35/D-36 qualifications. |
| D-47–D-56 | A.12 and the moved table support the stated rules and “Draft on these” provenance. |
| D-63–D-70 | The summaries agree with their decision record, including D-65’s synchronous off-site log and D-70’s discharged-assumption distinction. |
| D-86–D-89 | The record supports the growing footprint, configuration-based coverage, qualified sharing/current-audience rebind and fixed relation-target shapes. |
| D-90/D-91/D-93 | The D-94 record supports treating D-90 and D-93 as replaced proposals, while retaining D-91’s selection rule inside D-94(b). Confirmation §3.1 accurately explains the distinction. |
| D-35/D-52 | §3.3 correctly gives later front-end appointment authority precedence. |
| D-94/D-97 | §3.4 correctly distinguishes workflow closure everywhere from scientific settlement at the assessed target. |
| D-98–D-100 | §3.5 correctly discloses author wording/completions and their limits. This review did not independently validate every completion against the current D1 formulation. |
| Author-written supersessions | §3.6–§3.7 appropriately expose the provenance gap instead of representing every historical status as a fresh owner quotation. |

The D-16 stale sentence exists in core §16. The proposed correction is consistent with the earlier confirmation. Its table row’s reference to “§6, item 2” is erroneous: the confirmation record has no §6; the relevant discussion is §3, item 2. Section 4 also duplicates its table header. These are bounded editorial defects.

### 5.2 The proposal recommendation is appropriately narrow, but its evidence claim needs repair

The original review’s verdict is quoted faithfully:

> NO-PASS / SERIOUS CHALLENGE for acceptance of this exact proposal; SUPPORT WITH REVISIONS for the one-memory direction.

The recommendation:

> Accept the proposal v0.1 **as the direction record only**

is compatible with preserving that verdict, provided the exclusions remain explicit: its differing contracts are not accepted as specifications, ratified successors govern, and confirmation does not close technical findings.

**Decision:** The confirmation record is **not yet fit for the proposed blanket “Confirm as listed” answer**, because of F-G0-64. Its inventory and sampled resolutions are substantially useful and need bounded correction, not wholesale replacement. It is suitable for discussion and row-specific feedback meanwhile.

No answer to this review, and no confirmation of direction, should be interpreted as retrospective qualification or unconditional acceptance of the exact proposal’s challenged contracts.

## 6. Retained specification decisions and authority boundaries

D-123 in the bound decision record accepts the exact three-surface scope proposed in its predecessor:

- restore coverage;
- `reported`/`recorded` decision status and labels;
- the “cites a withdrawn record” label.

It retains the exclusions for validated states, signatures, late-objection delta and other beyond-deliverable surfaces.

| Deliverable | Decision |
| --- | --- |
| **D4 specification 0.9** | **PASS retained as a Gate 0 specification deliverable. D-123’s condition is now satisfied.** |
| **Evidence specification 1.6** | **PASS retained as a Gate 0 specification deliverable. D-123’s condition is now satisfied.** |
| **Profile 0.8** | **NO-PASS.** |
| **SC-P6-01** | **Sustained for the demonstrated integration; B is not an adequate resolution as written.** |
| **Confirmation record** | **Not yet fit for blanket confirmation as written.** |

SC-G0-01 is closed for the exact three surfaces D-123 accepts. The frozen proposed-D-123 file’s “not decided” wording does not override its later bound decision record.

The context challenge does not make D4’s specified refusals incorrect. The existing I-6 remains a meaningful acceptance obligation that the demonstrated integration cannot presently satisfy. Adopting B or C would require affected specification and evidence revisions; this review does not grant those revisions the existing PASS.

These decisions do not ratify the two specifications, pass Gate 0, authorize implementation or qualify a running service.

## 7. Evidence, tensions and execution limits

The local tension search covered the bound package, preceding 1.6 review, relevant parent and ratification sections, and targeted workplan-index and semantic-history entries.

| Recorded subject | Status and review treatment |
| --- | --- |
| SC-P6-01, asserted by Claude AI | Open D3 challenge; sustained with the scope qualification above. Its recommended B remains unaccepted. |
| SC-G0-01, asserted by Codex AI | Previously owner-open; D-123 now supplies the exact required scope acceptance. |
| F621-01, asserted by Codex AI | Retained open by the ratifications; this review establishes no runtime or qualification closure. |
| D-101 adequacy challenge | Historical larger-scale challenge, recorded in the annex/history. This review makes no larger-profile qualification claim or new disposition. |
| Original proposal findings, asserted by Codex AI | Exact proposal remains NO-PASS. This review sampled their representation and rejects treating a scoped successor PASS as an exhaustive closure certificate. |
| D2 affordability and empirical reliability questions | Remain open under D2 §14 and the ratification. These probes do not answer them. |

Native issues and original conversations were not searched. Recorded asserters and owner quotations are what the documents report, not independently authenticated conversations. This is not an omission-free tension search.

**Executed here:** Read-only hashing, text/source inspection, JSON inspection, inventory recount and in-memory reconstruction. No installation, model inference, probe, network-denial experiment, database operation or UPMS test ran.

**Realized-result envelope reviewed:** The retained probe outputs, their generating scripts and the claims made from them. Materiality was assessed against correct gate decisions, durability, capture fidelity, context accounting, permitted egress and lifecycle feasibility. Secondary/KMS behavior, real segment behavior, full capture coverage, retrieval quality and end-to-end performance remain materially unexamined.

**Variants and selection:** The author reports P-1 failed starts, five P-7 runs, two P-5 runs and single P-4/P-6/P-9 runs. Only three P-7 result files are retained here; the discarded P-5 output and earlier telemetry records were not available for inspection. Complete historical selection and environment lineage therefore remain unverified. I evaluated one successor package and constructed counterexamples; I executed or selected no product variant.

No retention policy or product inspection surface changed. Findings requiring later work are recorded here; the invoking process is responsible for saving this final message. No file was edited, created, renamed or deleted, and no writing Git command ran. HEAD remained unchanged.

## 8. Questions and required decisions for the owner

1. Which revised context guarantee should D3 develop, given that B does not presently preserve its claimed remaining-input share? Current reads remain unavailable until a conforming path or replacement is accepted.
2. Which secondary machine, site, endpoints and failure domains should be bound, and where will the log copy reside?
3. Which concrete OpenBao deployment and off-node recovery arrangements should be used? Any alternative product should be identified as a delegated substitution with its own evidence.
4. How will encrypted storage, the 64 GiB allocation and swap/temporary-file residuals be handled?
5. After a corrected P-5 coverage statement, should the pilot use MCP-only or a build-bound session-log adapter?
6. Does the owner confirm D-130’s dependency-wise interpretation while retaining its quoted prerequisite condition?
7. After correcting the confirmation record’s evidence claim, does the owner confirm the direction-only proposal and listed decisions, or identify rows to change?
8. After calibration, which qualification claims, limits and generation/adjudication resources should be bound under D-132?

