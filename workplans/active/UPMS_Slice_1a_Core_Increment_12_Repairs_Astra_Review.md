# UPMS Slice 1a-core Increment 12 Repairs Review (Astra)

## 1. Reviewer, scope and decision

**Reviewer:** Astra, OpenAI GPT-6 family, through the Codex harness.  
**Date:** 23 November 2026.  
**Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4.

This is the **additional, same-family review**. Sol and I share the OpenAI family; this record does not satisfy the outside-family review requirement. Common-mode errors remain possible.

**Decision: PASS for increment 12 within its stated scope, conditional on the full suite, the owner’s-terminal Unix run, and every mutant being killed by its intended test.**

This is a delta review of `e007ea3..8a9f796`. All five first-round Astra counterexamples are repaired in the inspected code, with discriminating regression tests. No new blocking counterexample was established. Unchanged portions retain the first review’s findings and coverage limits.

## 2. Candidate and hashes checked

Verified:

- Worktree: `.dev/wt12`
- Branch: `upms-increment-12`
- Candidate: `8a9f796f878cd01ed10fb2c833bb4bdfa0f712ef`
- Immediate parent: `e007ea3e458d45d468021c7dbd930ed6d49c6661`
- Worktree clean at inspection and completion.

**All 27 supplied SHA-256 hashes matched.** Paths below are relative to the repository root.

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
60af9c9097ada59dd7b75782d86e04a73ca595933d313478bde5e8434e238532  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_12.md
3aa7ebcabd4d49241688bc866a96d2cd34685d4d592bda6ce65116ff7cc3c961  workplans/active/UPMS_Slice_1a_Core_Increment_12_Claude_Review.md
17656a37eceeea35068c81acf3cd1d66cc3af8bb04adcca1759283da35558105  workplans/active/UPMS_Slice_1a_Core_Increment_12_Astra_Review.md
351e4c39e0b723c1398da60803ec2ed5b437e67779b3aaf67607548af9a97e5a  .dev/runs/s12r1/brief.md
f3f294cc5f9bb8e93ca7ee7cd6d9410719f07b4bdbfcdbd2dbd3e66b50ed632d  .dev/runs/s12r1/report.md
69f1f3b6ed2aec91f1dc1dab8cbbdbed415fa0107361e4ce36cc22711e4ed9b9  .dev/wt12/src/upms/README.md
a961f81a79fba9279c2152a0d53ce86208d8ed0480f87a280da58017cc860e1f  .dev/wt12/src/upms/authz.py
7bd3c4521d280552039de477d8d986114c6accb0e8dc9b9de198795f51d6e3e5  .dev/wt12/src/upms/capture.py
1dd85aedbbfb4b80e701bf90a9152c6270df15382177431bd905465501a6782b  .dev/wt12/src/upms/checkpoint.py
ff71166dcfe36f67cf548f17303799c3fb9c3280a4b599f1ac5ff8d14a3fcfc9  .dev/wt12/src/upms/cli.py
4afdea79a588a763d3955aea0833eee9f120251ae109c32d8f074c616e182706  .dev/wt12/src/upms/config.py
af9475948d336b3528fb5f9cf7a2e1f671567327972530cd58ae05ae481de112  .dev/wt12/src/upms/daemon.py
513f8985627a57e52f60ad2e2509707509ba92fb7562aa454e4948d19faf763d  .dev/wt12/src/upms/delivery.py
3bf13fa46c42f50c8b0f48da1dd2477b6deee95c639df56b7a900f0d4df89979  .dev/wt12/src/upms/logged.py
da06b1d0650943d5fee2aba4eaeb0edb3b925c3e3bcf5c9526d434499cae18d7  .dev/wt12/src/upms/reads.py
d2dcf0a110869c380f633c92351bcedc7d58d1543e36e629d85986af357cf493  .dev/wt12/src/upms/recovery_log.py
33ef592177c80f0b50022cc6f0f2cc50d87057ff84ab580ae55ceb055f734356  .dev/wt12/src/upms/restore.py
cbbc26cf39ae14d8802dde42db8644d8e7b034874c1acaabfb854e1a983dacdf  .dev/wt12/tests/README.md
be84955f9789af6a21d6b54a0379bf12bed171497081d4da85e19ceed3c863f6  .dev/wt12/tests/review_mutants.py
1f68fd0e1dbb2b112b3b8520dd97dfe4b674b55c6ce441270962a833d362e8cd  .dev/wt12/tests/test_daemon.py
12bd2d018c9cd93b7bf161503cd66d414d06c8efd8cb00a7240011ca83cebec7  .dev/wt12/tests/test_session_capture.py
9369fd8b6a94d75ff9c9bad76d34bf473f6b641f3c110548f652945f89a7d6e2  .dev/wt12/src/upms/db/migrations/0011_session_capture.sql
0dae083a0c8f94019d743e3ff9e856df470b769d47f9d717021b462359a27280  .dev/wt12/src/upms/mcp.py
dde6c8fc999f59fb2bbacb70f4378b925783c0ca6b1a9c6d37ad0e264992c855  .dev/wt12/src/upms/objectstore.py
```

Additional authority, context and tension records inspected at relevant passages and hashed:

```text
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28  workplans/active/UPMS_D1_1_22_Astra_Review.md
a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9  workplans/active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md
2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51  workplans/active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md
d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a  history/SEMANTIC_EVOLUTION.md
af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5  .dev/wt12/src/upms/committer.py
316a7578a2b555ce461a2602c7786c2ab9c76f39e148c52e51a6608e864c2dd0  .dev/wt12/src/upms/release.py
5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6  .dev/wt12/src/upms/tokens.py
```

Sol’s report identifies the pre-commit reporting point as HEAD `e007ea3`. The reviewed subject is the subsequently committed `8a9f796`, verified above.

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE is established by this delta.**

**SC-I12C-01 remains owner-routed and unresolved.** I retain my first review’s distinction: unavailable recovery keys prevent unattended archive recovery, but do not establish that an owner-authorized recovery operation is impossible. The revised README now explicitly records that newest-backup recovery is unrealized and that X26/C-8.2-14 has no workplan destination pending the owner’s ruling.

That is an acknowledged limit of this bounded increment, not closure of the backup obligation. This PASS neither supplies the missing ruling nor assigns that work implicitly to increment 15.

Checkpoint presentation no longer presents an implementation blocker: the code separates the canonical numeric position from its opaque client representation without changing the parent contract.

## 4. Disposition of first-round Astra findings

“Repaired” below means supported by code and test inspection. Runtime evidence remains conditional.

| Finding | Disposition and inspected repair | Discriminating evidence |
| --- | --- | --- |
| **F-I12-A01 — checkpoint refusal identity** | **Repaired.** `capture.py` binds the submitted checkpoint arguments before logical validation. Terminal refusals use `commit_bound`; a previously stored request reaches the committer comparison before checkpoint validation. Only the keyed binding and content-free refusal are retained. | `test_checkpoint_refused_first_request_keeps_its_identity` covers never-store and malformed-field refusals, identical retries and changed retries. `test_checkpoint_success_conflicts_with_differently_refused_retry` covers the reverse trajectory. The two corresponding new mutants restore the respective failures. |
| **F-I12-A02 — startup cleanup** | **Repaired.** `recover_publishes()` now calls `expire_uncommitted()`. Its committed-reference protection applies even when publication encountered a conflicting committed object. The no-clobber behavior and repair listing remain. | `test_C2_startup_preserves_good_expired_stage_beside_conflicting_object` creates the precise good-stage/bad-object case, restarts past expiry, and checks preservation and reporting. `c12_startup_expires_referenced_stage` reinstates the original defect. |
| **F-I12-A03 — direct access explanation** | **Repaired.** Direct and MCP explanations commit size-only accounting before returning the evaluation. The direct owner is the recipient; `--session` selects the inspected session. No target revision is recorded as released. | `test_direct_explain_release_failure_emits_no_evaluation` injects accounting failure through the CLI path and requires empty stdout. The size-only/recipient test checks the accounting row, empty released revisions and recipient identity. Three mutants discriminate bypassed accounting, false content release and recipient confusion. |
| **F-I12-A04 — unobserved A** | **Repaired under option (a).** Direct checkpoints use R. The CLI no longer accepts `--typed`, and a wire-level `input_mode` argument is refused. I-105 explicitly leaves typed A unrealized pending I-72’s instrumented prompt. | `test_checkpoint_direct_R_and_no_exposure` and the CLI test check R and refusal of the former flag. `c12_checkpoint_unobserved_A` would violate their assertions. |
| **F-I12-A05 — blanket checkpoint expansion refusal** | **Repaired.** `expand` now presents checkpoints at index, excerpt and full detail, with attribution, qualified work claims and an opaque watermark. It uses the ordinary content-release path. | `test_checkpoint_expand_all_layers_attribution_and_opaque_watermark` checks all layers, structured fields, author, reference eligibility, token contents and released revision. `test_checkpoint_expand_continues_the_projected_document` checks bounded UTF-8 pagination and reconstruction. Mutants restore blanket refusal, raw watermark disclosure and acceptance of unreadable evidence. |

The tests contain assertions that distinguish these repairs from the original defective behavior. Their actual execution and intended mutant failures remain to be verified.

## 5. New findings and focused falsification

**No new material finding was established.**

### Checkpoint presentation and continuation

In `reads.expand()`:

- `watermark_position` is removed from the decoded document **before** either the structured checkpoint result or rendered projection is constructed.
- The watermark is issued through the existing authenticated-encryption token machinery, bound to the tenant, principal and scope.
- Pagination operates on the projected UTF-8 document. It does not slice the canonical payload or its generated numeric suffix.
- Continuations carry the projected offset and a fingerprint of that projection inside the opaque token. A changed projection is refused with `checkpoint_projection_changed`.
- `checkpoint.attributed()` labels work as claimed when references are empty, malformed, absent or unreadable. Every supplied reference must pass the reader’s authorization check to omit the label.
- `Delivery.read()` holds the release right, measures the returned parts and commits the released checkpoint revision before handover. The daemon retains the right for the ordinary send protocol.

I found no path exposing the generated raw watermark through the currently implemented checkpoint expansion layers or their continuations. This conclusion excludes future search excerpts and task projections; their obligation is explicitly retained for increments 11 and 13.

The pagination test exercises reconstruction, but does not itself exercise a reference-eligibility change between pages. The fingerprint guard is supported here by inspection, not by an observed runtime trajectory.

### Request identity

For valid authenticated requests reaching checkpoint logical validation, both original trajectories now converge on the existing idempotency owner:

1. Refused request, then different checkpoint: the retained binding prevents a different commit.
2. Successful request, then differently invalid checkpoint: the existing request is compared before the new checkpoint’s validation.

`max_content` is excluded from the checkpoint binding as delivery context, consistently with D4 §6.2. The repair does not persist rejected checkpoint plaintext.

### Local log and grant replay

The inspected production callers now derive the local path from `config.local_log_path()`: `<data_dir>/log/local.log`.

`FileLogCopy.open_local()` synchronizes the parent directory, preserves the legacy log through a durable link before removing its old name, and refuses two distinct existing logs. Restore can use the instance configuration, including its key-store location.

The revised grant test goes through:

**daemon grant → durable log → `restore.instance` → `restore.replay` → restarted authorization evaluation.**

It no longer substitutes a direct call to `apply_decided()` for restore replay. This is a meaningful end-to-end development fixture, although I did not execute it.

### Other repaired surfaces

The inspected changes also support:

- **C-01:** only missing agent declarations count; user/tool turns record `not_required`, and their supplied declarations fields are refused.
- **C-06:** access explanations release no revisions and therefore add no target classes to the exposure union.
- **C-10:** scope additions require `write_own`; `write_others` still permits writes to other records. The grant handler independently checks the authenticated CLI transmitter.
- The shared declaration guard’s mutant anchors remain aimed at declaration enforcement after the capture refactor.

No regression was established in these changed paths. This is static support, not full-suite regression closure.

## 6. Revised readings

| Reading | Disposition |
| --- | --- |
| **I-105** | Supported as revised: direct R, identity binding before logical validation, canonical numeric watermark and content-free acknowledgement. Typed A remains explicitly unrealized. |
| **I-106** | Supported for implemented expansion: structured presentation, attribution, all-reference eligibility, opaque watermark and projection-bound pagination. Future excerpts and task projections retain their numeric-span exclusion obligation. |
| **I-107** | Supported within the operation-interface scope. Conservative exposure edges on user/tool observations are now disclosed. Adapter parsing, observation accuracy and coverage remain unqualified. |
| **I-108** | Supported: agent-only missing-declaration defects; user/tool declarations refused; agent omission accepted; unreadable declared referents refused under D4 §8.4. This does not resolve the broader annex wording question by changing its authority. |
| **I-109** | Supported for local publication recovery and reference-protected cleanup. Startup hashing cost, ZIP-only archive detection and the unavailable backup branch remain limits, not conformance or performance claims. |
| **I-110** | Supported for grant semantics, the second transmitter check, unified log path and the revised restore-replay fixture. Lifecycle branches and broader restore qualification remain outside this delta. |
| **I-111** | Supported: inspected session and recipient are distinct; both entry paths account before handover; explanations release no revisions. Oversized MCP metadata falls back to a bounded response offering the index layer. |

The two `capture_turn` readings requested in the repair brief are now recorded accurately. The original four scoping decisions remain unchanged.

## 7. Evidence and conditions

I performed only read-only inspection and in-memory structural checks:

- Verified the candidate, parent, branch and supplied hashes.
- Inspected the repair diff, affected tests and relevant unchanged semantic owners.
- Checked **406 mutant definitions**, including **61 `c12_` definitions**.
- Found **zero invalid sequential anchors**.
- Found **no missing intended `c12_` test method names**.
- Parsed every `c12_` Python replacement successfully.
- `git diff --check e007ea3 8a9f796` passed.

I did **not** execute project tests, mutants, database operations, daemon processes, restore operations or compilation producing files.

The reported **81 tests, OK, 5 skipped**, Sol’s **55 offline tests**, compilation and smoke-check results remain attributed reports. I did not reproduce them or inspect their complete execution logs.

The PASS requires results on the reviewed candidate, or a properly reviewed successor:

1. The full suite passes.
2. The owner’s-terminal Unix run passes.
3. Every required mutant is killed by its intended test, with failures attributable to the intended forbidden behavior rather than setup or unrelated errors.

Static anchor validity does not satisfy condition 3.

## 8. Closing disclosures

**Material findings.** No new material defect or empirical scientific finding was established. F-I12-A01–A05 are repaired within the inspection envelope. SC-I12C-01 and the stated qualification and integration limits remain open.

**Realized results and null envelope.** I produced hash, anchor, syntax and diff-check results and prepared this review evidence. I reviewed the supplied execution summaries and the historical language-tagging timing record as attributed reports.

The examined envelope covers the repair diff, request-result binding, checkpoint projection and continuation, release accounting, declaration roles, stage preservation, log custody, grant replay wiring and their tests. It excludes actual PostgreSQL behavior, Unix transport execution, process-kill recovery, filesystem crash durability, mutant execution, pinned-tokenizer sizing, performance, adapter qualification and complete regression qualification. Materiality was assessed against preservation of identity, provenance, recoverable content, authorization and release evidence.

**Variants.** I compared one repaired candidate with one baseline and structurally evaluated the supplied 406 mutation definitions; the 61 `c12_` replacements also received syntax and intended-method checks. No implementation variant was authored or executed. No scientific dataset, model or held-out selection was performed. Sol reports two explanation-envelope representations in its development lineage; I did not reconstruct its complete selection history or treat my counts as that history.

**Recorded-tension search.** I searched local active and archived Markdown and semantic history using declaration/Definition 16.9, D1 predecessor finding identifiers, D2 accounting finding identifiers and language-tagging terms. I inspected the relevant current authorities, ratifications, D1 review, core 6.25 closure ledger, D4 reading and timing record. This was a bounded search, not an exhaustive rereview of every matching file. Native remote issues and private review channels were not searched.

Relevant recorded entries remain:

- **F-D122-01:** Astra’s D1 1.22 review records predecessor-label editorial debt; the owner ratification recorded by Claude carries it forward. That review records SC-D121-01 and F-D121-02/03 closed for the successor, and F-D121-04 substantially closed.
- **SC-D2110-01 / F625-01:** the Astra closure ledger records the measurement-basis challenge repaired in D2 1.11. Owner decision D-135, recorded by Claude, retains the `X_mod` unit-cell omission as editorial debt; the defining equation governs.
- **F621-01:** the ledger retains T148’s resource-outcome oracle issue as open. This review makes no retrieval-oracle qualification claim.
- **R-4/T150:** Claude-authored D4 0.51 retains the operation-substitution tension. These capture repairs do not close it.
- **Language-tagging cost:** Claude’s 19 November finding remains open against capture behavior and latency qualification. Its synthetic timings were not rerun.

The relied-on D1 meaning was declaration attribution; the relied-on D2 meaning was the distinction between returned content and control-envelope accounting. No additional unraised contradiction in those definitions was established by this search. The recorded limitations are not closed here.

## 9. Final decision

**PASS for increment 12 within its stated scope, conditional on the full suite, the owner’s-terminal Unix run, and every mutant being killed by its intended test.**

This decision covers the inspected repairs and their static conformance. It closes no evidence case, supplies no owner ratification, and authorizes no integration or deployment. Outside-family review remains required.

No file was written, created, renamed or deleted. This message is the review record.

