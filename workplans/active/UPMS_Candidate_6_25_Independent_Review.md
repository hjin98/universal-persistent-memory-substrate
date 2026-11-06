# UPMS Core 6.25 and D2 1.11 Independent Review

**Model family:** OpenAI GPT  
**Model name:** Codex, based on GPT-6; the exact deployed model identifier is not exposed in this session  
**Date:** 6 November 2026  
**Repository:** branch `upms-candidate-6-d1-formulation`, HEAD `189a3b76301e7bd350dbaf5f64a7f05112e7fc6f`

I am the **same reviewer and family** as the reviews of **core 6.22 to 6.24 with D2 1.8 to 1.10**, the reviews of **Gate 0 packages 0.1 to 1.8**, the **D2 1.4 to 1.7** reviews, the **6.18 to 6.21** reviews, the **6.4 to 6.8 and 6.12 to 6.17** reviews, the **6.11 cross-check** and the **three design-note critiques**. **This review is not blind.** I am outside the author’s Claude family. Repeated exposure creates anchoring and common-mode limits. No subagents were used.

**Governing method:** SSDP 7.2.1; task/workplan `protocol_version`: none. The numerical-algorithm-design and software-design skills were applied.

## Input identities and unread parts

I read the request first, followed by `AGENTS.md`. Before substantive review, `sha256sum` verified the supplied request hash and all 13 package-table bindings: **14 matches, no failures**. I also verified all 23 bindings in the referenced 6.22 request, including the unchanged P-11 script and outputs. Final verification matched **32 unique supplied or inherited bindings**, with HEAD unchanged.

The following filenames are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Candidate_6_25.md` | `d5fa2ade6da0fdc21dc831c9559d7f78d41ec812e63dbb38d1bc281aff160ffa` |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| `UPMS_Architecture_Manual_Candidate_6_25_Change_History.md` | `c9a7c0d417e9e456a492dc38a200513c3fb6a157780b83e8ea76b5ff0c02a9ab` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11_Change_History.md` | `9bd6a08d124607cef6df874988677a0cab759d5752cb21e0c3192ff05eb46501` |
| `UPMS_Candidate_6_24_Independent_Review.md` | `789aa7c4f02f8cfe6fd4d6880d8f9542ea39d35742edf090e48ecaeb4cc108c9` |
| `UPMS_Architecture_Manual_Review_Candidate_6_24.md` | `88788928358dc054adb028d1407aca5004dbe9984a34a008962ba3b118504910` |
| `UPMS_Retrieval_Method_D2_Candidate_1_10.md` | `0f1bb05895879dd61f9920852b6c6dc30724a759780faeee8c2f34150d7a74c0` |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` | `2241c58bf16922d69345c6d169284867580cbcf67fbd3f2539cb1ee88ce4367d` |
| `UPMS_Owner_Decisions_Context_Modes_2026-11-06.md` | `0ecd3ec50c9c72e930a788c3215b95580916661ece5bab15a002805787fc84a8` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_7.md` | `620eff437d91e2db0a15cba15401edca83b173b50edd5a4023e9f0ea5e6858ac` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| `UPMS_Review_Request_Candidate_6_22.md` | `9f26857683b71c5b82d94a9d6229a6e9955213bc98a27d5eb95363616d432547` |
| `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md` | `395857a7f56e068f03400e8997c529044feabaf2f74e74a9770c8e65f88588a8` |
| `UPMS_Gate0_Specification_1_8_Independent_Review.md` | `264a47d52e7a5548cb793098c32e2fcc8ef9d403534951a3076414ece76d4d58` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |

Additional repository inputs:

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `9aa6e0b0d9b0fb92cfc629ed05da6b222d0150830f13e749d2799b4190e0e1e4` |
| `workplans/README.md` | `10f633f2f92a57a8877ccff7fe858b4d1466720c3d269ade88de5ce989b547c3` |
| `history/SEMANTIC_EVOLUTION.md` | `c1037eac41a2e8f113364273493e5837049083f35434a428a5002f45973e1692` |

Procedural inputs, relative to `/home/samjin/.codex/skills/`:

| File | SHA-256 |
| --- | --- |
| `numerical-algorithm-design/SKILL.md` | `4de404bb9c1e24e82e0d26806b35a01b43b933e63294a54492769d6b6ec2826d` |
| `numerical-algorithm-design/references/numerical-algorithm-design.md` | `f41f73eb5d3acb09ce7138e3f18ca5cb9c26e90a651f13548b8eee3fa7ecf267` |
| `software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `software-design/references/semantic-definition-and-traceability.md` | `584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c` |
| `software-design/references/evidence-evolution-and-dependencies.md` | `8fe20778d49d0546a3a9523aaab3ea287dbd50f48ea43af779f30e1b7fc8001d` |
| `software-design/references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |

**Coverage.** I examined D2 1.11, its complete operative diff from 1.10, both change maps, the predecessor review, D-133, both ratifications, the retrieval annex, SC-P6-01 revision 2 and P-11 revision 3. Core reading concentrated on §§1.4, 8, 10.1–10.5, 14.1–14.2, T169–T173, §15.2 and §§17–18. Accepted-parent comparisons covered the affected core and D2 contracts; D1 reading concentrated on §§9, 11, 13, 15 and 16.

**Parts not read.** I did not freshly audit the complete core, complete D1, anonymous-review annex, complete Gate 0 review, complete historical finding set or downstream D4/evidence specifications. Index, history and procedural-reference reading was targeted. Additional files inherited from the 6.22 request, including P-11’s script and raw outputs, were hash-verified only in this turn. I did not inspect runtime implementation, actual tokenizers, complete provider payloads, original owner conversations or native issues. No historical memory supplies a substantive premise of this review.

## 1. Serious Challenges first

**No new Serious Challenge established within this review’s coverage.**

SC-D2110-01 is repaired by the operative D2 definitions. F624-01 is repaired in the operative core profile. One nonblocking D2 editorial finding remains below.

This is a documentary judgment about promotion readiness, not runtime qualification or Gate 0 passage.

## 2. Finding by earliest owning domain

### F625-01 — D2: the grouped unit cell omits model tokens for `X_mod`

**Owner:** D2 1.11 §2, grouped `X`, `X_mod`, call-count, compaction-count and setup-cost row.  
**Status:** Nonblocking editorial defect.

The quantity definition says:

> `X_mod(τ)`, the sum of `C_mod`, reported additionally where every result's model-token count is measured

The same row’s unit cell says:

> reference tokens; counts

But the preceding content row explicitly defines `C_mod(π)`:

> in model tokens

**Counterexample trajectory.** An assembled-mode task has `X = 190` reference tokens and `X_mod = 180` model tokens. A reader copying only the grouped unit cell could label both size totals as reference tokens, obscuring the distinction the revision correctly introduces.

**Consequence.** The table’s compact unit summary is incomplete. It does not establish a second defensible computational interpretation: the explicit `C_mod` definition and the definition of `X_mod` as its sum determine model tokens.

**Bounded repair.** Add “model tokens” to that unit cell, or split the grouped row into quantity-specific rows. No method change, conversion rule or accounting subsystem is needed. Any correction to the frozen candidate must be delivered as a new revision.

No new D1 finding or additional D3 finding was established.

## 3. Closure of the requested findings

### SC-D2110-01 — Closed for the revised method

D2 1.11 §2 now says:

> It is counted in two units: `C_ref(π)` in reference tokens (below), always; and `C_mod(π)` in model tokens, where the mode measures them (assembled mode).

It then fixes the implicit content quantity:

> A rule that says `C` without a unit means `C_mod` in assembled mode and `C_ref` in tool-mediated mode

The `X` definition explicitly uses:

> `C_ref + E_ref` over its results plus the reference-token size of an attributed session-start push, summed, in **both modes**

Section 10.7 independently requires:

> every component counted in reference tokens whatever the mode

The former counterexample therefore no longer produces two admissible values of `X`.

For illustration, consider two assembled-mode results:

| Quantity | Result 1 | Result 2 | Task total |
| --- | ---: | ---: | ---: |
| `C_mod` | 100 | 80 | `X_mod = 180` model tokens |
| `C_ref` | 120 | 70 | `X = 190` reference tokens |
| `E_ref` | 0 | 0 | 0 |

With `x_max = 185` reference tokens, the exceedance indicator is true. Substituting the model-token total of 180 would violate the revised definition rather than implement an alternative permitted reading.

These are constructed values, not tokenizer measurements.

### F624-01 — Closed

Core 6.25 §14.2 now says:

> the task budget's returned-context component bounds the **content** released per task (annex R9); control envelopes are additional, each bounded, and measured with the release; the session-start push is bounded separately

That is the requested bounded correction. It agrees with §10.4.2 item 2’s content allowance and item 7’s explicit statement:

> It does **not** bound total release

For example, a task can release 90 reference tokens of content, a 10-token envelope and a separately bounded 20-token startup push, giving `X = 120`. An exhausted retry returning another 10-token envelope raises `X` to 130 while task content remains 90. The profile summary now describes that behavior correctly.

## 4. Unit and accounting audit

| Operative use | Assembled mode | Tool-mediated mode |
| --- | --- | --- |
| §2 content quantity | `C_mod` for implicit `C`; `C_ref` also measured | `C_ref` |
| §7.2 estimation and admission | Content prediction in model tokens | Content prediction in reference tokens |
| §7.3 class, requested and task content limits | Apply to `C_mod` | Apply to `C_ref` |
| §7.4 returned-content cut | Cuts the mode’s `C` | Cuts the mode’s `C` |
| §§10.1–10.2 reachability witness | Uses the effective budget, including model-token content limit | Uses the effective budget, including reference-token content limit |
| §10.3 within-limit requirement | Applies to `C_mod` | Applies to `C_ref` |
| §10.3 context-cost exceedance | `X` and `x_max` in reference tokens | `X` and `x_max` in reference tokens |
| §10.7 release accounting | Reference-token components; additional model-token reporting where measured | Reference-token content, envelopes and attributed push |
| §14 hand-off | Requires reference counts and applicable model counts | Requires reference counts and separate envelope measurement |

Section 7.3 expressly maps estimates, admission, cuts, witnesses and the within-limit requirement to:

> `C` in the mode's unit (§2)

Section 10.3 fixes the exceedance comparison as:

> `X(τ) > x_max`, both in reference tokens

Thus the numeric class-table entries labeled “tokens” inherit the explicit mode-dependent content unit. They do not acquire a fixed model/reference conversion.

`X` and `X_mod` need not agree numerically because their tokenizers count differently. Neither value supplies a conversion bound for the other. Section 2 expressly says reference tokens are:

> **not** a claim about the model's tokens

The accounting populations also remain explicit:

- `X` includes released content, control envelopes and the startup push attributed to the first task.
- Setup cost `S` is reported separately.
- In assembled mode, `E_ref = 0` because everything UPMS adds is content.
- `X_mod` is additional reporting where the required model-token measurements exist. Section 10.7’s stated release scope includes the attributed push; silently omitting a measured push would not satisfy that scope.
- Neither cost total measures model consumption. Agent-side repetition or discarding does not change service release accounting; another service delivery is another release.
- Unknown compaction counts remain unknown.

F625-01 is the residual table-summary defect, not a remaining mixed-unit acceptance rule.

## 5. Parent conformance and retained guarantees

The ratifications still bind **D1 1.20, D2 1.7 and core 6.21 with its accepted annexes**. D-133 authorizes direction and drafting; it does not itself replace those texts.

Accepted core 6.21 §10.4 requires:

> Assembly uses the actual model tokenizer and input limit and accounts for non-text and tool-schema costs.

Core 6.25 retains that sentence in §10.4.1. Reference-token accounting does not replace the assembled-mode allocation measure.

D1 1.20 §9 requires operational estimates to have:

> their own defined meaning

The revised quantities supply that meaning without representing release cost as confidence in a claim. Section 10.7 continues to exclude `X` from `U`; lower release cost cannot offset confident error or unjustified abstention.

D1 §16.2 F-46 requires:

> Every material limitation along any dimension is stated

The separate exhaustion envelope preserves that duty when content allowance is zero. Its content-free requirement, individual size bound and inclusion in measured release avoid reviving the former contradictory hard total-release promise.

Annex R9 delegates class budgets and their components to D2 §7.3. Its escalation and availability-based reuse rules remain compatible with the revised content quantity. Core §10.4.2 continues to cover continuations, refetches, retries and write results. Reuse still requires demonstrated availability of the exact revision and rendering; window identity alone is insufficient.

D1 §11 and core §17.2 retain their realized-record, intended-reader, routine-question and product-inspectability markings. Technical review does not accept surfaces marked beyond the requested deliverable.

No new defect in accepted D1 or the retained retrieval annex was established.

## 6. Change fidelity and evidence applicability

Both change histories reconstructed their successors entirely in memory. Every old passage occurred exactly once at its replacement step.

| Change map | Edits | Result |
| --- | ---: | --- |
| Core A.35 | 10 | Exact core 6.25 bytes and bound hash |
| D2 D.111 | 16 | Exact D2 1.11 bytes and bound hash |

**No changes outside the disclosed maps were found relative to core 6.24 and D2 1.10.**

The accepted D2 1.7 qualification procedure of §10.6 is retained unchanged in substance. Its body differs only in the trailing separator associated with adding §10.7. The new reference-token exceedance requirement remains inside that single qualification lineage; it does not restart its error schedule or turn an observed percentile into a qualified ceiling.

P-11 revision 3 is unchanged. Its report supports naming OMP an **unqualified assembled-mode candidate**. It does not establish complete pre-send accounting, message-level non-persistence, coverage of retries or compaction, retrieval quality, context savings or reduced compaction. Core §14.1 accurately preserves those limits.

This turn reused the predecessor review’s bounded assessment of the retained P-11 evidence and checked the current report and artifact hashes. It did not independently reanalyse the raw logs.

**Variant disclosure:** P-11 reports three runs, with the third prompt changed after the second result. Both outcomes are retained in the report. Its assertion that no other run occurred was not independently verified against execution history. This review produced no new runtime or model trials.

## 7. Decisions and SC-P6-01

| Subject | Decision |
| --- | --- |
| **D2 1.11 for accepted-current promotion** | **PASS within the stated review coverage.** SC-D2110-01 is repaired. F625-01 is nonblocking editorial cleanup. |
| **Core 6.25 for accepted-current promotion** | **PASS within the stated review coverage, together with D2 1.11.** F624-01 is repaired, and the D2 co-dependency is now technically ready for ratification. |
| **SC-P6-01** | **Answered at the proposed D2/D3 design level; formal accepted-current and operational closure remain pending.** The mode split and coherent release accounting provide a viable weaker replacement. Until the owner ratifies it, the challenge remains applicable to the demonstrated Codex path under accepted core 6.21. |
| **OMP assembled-mode qualification** | **Not established.** P-11 supports candidate designation only. |
| **Gate 0 or implementation readiness** | **Not established by this review.** |

I found no additional substantive text defect blocking promotion of these two candidates within the reviewed scope. Owner ratification remains necessary, including confirmation of the content-only choice. Calibration, frozen values, a bound qualification plan and downstream evidence remain necessary before their corresponding operational claims can be made.

Promotion must preserve the distinction between the revised authority and its descendants. The affected D4 specification, evidence specification, profile bindings, retry/delivery accounting and acceptance mappings still require reconciliation. A PASS here does not certify that reconciliation or authorize deployment.

## 8. Recorded tensions and review limits

The local tension search covered the predecessor review, SC-P6-01 revision 2, the relevant Gate 0 1.8 findings, ratifications, affected parent sections, D1’s dependency and open-challenge sections, D2’s open questions, and targeted index/history entries. Native issues and original conversations were not accessed.

| Recorded matter | Assessment in this review |
| --- | --- |
| **SC-D2110-01**, asserted by Codex AI | Repaired by D2 1.11’s explicit measurement bases. |
| **F624-01**, asserted by Codex AI | Repaired in core 6.25 §14.2. |
| **SC-P6-01**, raised by Claude AI and sustained by Codex AI | Candidate design supplies the replacement; accepted-current and descendant closure remain pending. |
| **F-G0-65**, asserted by Codex AI | The challenged authoritative-hook interval mechanism is not adopted. No new hook qualification is claimed. |
| **F621-01**, asserted by Codex AI | Retained open and nonblocking by the ratifications; no executable-evidence qualification was performed here. |
| **D-101 larger-scale adequacy challenge**, attributed to Claude AI in the records | Retained retrieval parents address its design scope; no larger-profile qualification was performed here. |

These are revision-scoped reviewer assessments, not owner dispositions in the findings’ original homes.

**Executed:** read-only hashing, searches, diffs, in-memory change-map reconstruction and arithmetic on constructed examples. No probe, runtime test, inference call, tokenizer operation, file mutation or writing Git command ran.

**Materiality basis:** whether a defect could change promotion, the advertised content/release guarantee, acceptance indicators or runtime qualification claims. No new empirical scientific finding was produced. The counterexamples are documentary constructions, not observed UPMS failures. Runtime enforcement, tokenizer correctness, retrieval outcomes and larger-scale performance remain outside this review.

**Persistence:** This final message is the complete requested review record for the invoking process to save. I created, edited, renamed and deleted no file.

## 9. Questions for the owner

1. Do you ratify core 6.25 and D2 1.11 together at their reviewed hashes, confirming content-only task allowances, additional individually bounded envelopes and the separately bounded startup push?
2. Do you accept F625-01 as nonblocking editorial debt, or require a separately frozen correction before ratification?
3. After calibration, which tokenizer identity, class/task allowances, envelope/setup limits, `x_max`, `q_x` and qualification claims should bind the pilot?
4. Which downstream specification and evidence revisions will carry the revised guarantee and its impact closure? OMP qualification remains separate work.