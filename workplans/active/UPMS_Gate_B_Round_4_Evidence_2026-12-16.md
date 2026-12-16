# Gate B Round 4 implementation evidence

16 December 2026 · SSDP 7.2.1 · GPT-6.2 Sol (OpenAI family, AI), implementing under the UPMS product owner's Round 4 brief. Claude Opus 5.5 owns integration and arranges cross-family review. This is a proposed D4 implementation and evidence package. Gate B qualification and OD-2, OD-3 and OD-5 remain open.

## Possible SERIOUS CHALLENGES

- **D4 proposal 0.20 §B1.3, D3 0.3 row “Exchange, uncertainty or restart.”** The proposal says an authorized exchange is recorded before it happens. The model's `exchange` record attests an already observed, exact placement after parent sync. The H-1 recovery permits only scratch disposition during the observed-move window. Proposal 0.21 and Gate C still need to distinguish the authority and proof durable before any physical move from the later attestation. D3 requires prebinding both allocations and publication proof under both locks. The model supplies no new authority to perform the move. Claude owns the proposal.
- **D4 proposal 0.20 §B4, D3 0.3 rows “Exchange, uncertainty or restart” and “Retire and account.”** The teardown challenge and its digest are public. File ownership, exact challenge and digest, and a latched readiness fence demonstrate a challenge/response structure. They cannot establish the absence of bound generations. A supervisor must measure that fact under lifecycle exclusion and produce the exact permit before live teardown can be qualified. The draft describes that limit. Stubs supply the permit only to exercise owner-tool behavior.
- The other Round 3 boundary questions remain open, including inode-witness non-aliasing and unprivileged ext4 feature evidence (§§B1.4 and B2.2), continuity between host policy samples (§B3.3), independent resolution of lost custody evidence (§§B6.3 and B6.5), and the selection and seal interpretation (OD-5). Missing evidence and recorded restores remain held.

## Bound authority and inputs

Worktree `.dev/wt16m`, branch `upms-increment-16c-merged`, base `c03f6aa4464ac3fc064baeded0ccd721bd8aa716`. The owner brief assigns the Gate B model and host files, the untracked owner draft and its stub tests, and the two new evidence artifacts. Accepted D3 0.3 and the ratification's named interpretations govern. Proposal 0.20 and the Round 3 disposition are design inputs. The owner selected `restore_via_tool` in OD-4. The public pending-upgrade path still calls `require_current_source` through a read-only connection before registry validation. The file matches the Round 3 digest.

| Input | SHA-256 |
|---|---|
| `UPMS_Gate_B_Round_3_Disposition_2026-12-16.md` | `fba2ac4f990b413518ea9ded26bdab0ec74c477f25ce0b610c8c7fcde8b08675` |
| `UPMS_Gate_B_Round_3_Claude_Review_2026-12-16.md` | `d588a18811106b1c4e57ca2e5104dbcace22c235899593fd892ecb5a6d2b8ba5` |
| `UPMS_Gate_B_Round_3_Evidence_2026-12-16.md` | `3810ac2ee415baa24dde6dce6390bae5b40219fa0a2516fed227aae3ce29524c` |
| `UPMS_Gate_B_Protocol_Model_Reachable_States_Round_3_2026-12-16.md` | `34259ca7a64c11800acd4e2f94f6317162102f309549f3ee5980a2cc2a43c8aa` |
| `UPMS_Owner_Decisions_Gate_B_2026-12-16.md` | `f1e53d15027366d957a38f2d71877eb85c93348d61766c42884efaf64fb70211` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_20_Gate_B_Allocations.md` | `35740762bfcdb05a79e783aa5e11dfc23889841ce380a809e15f8eb9d42e51fc` |
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |

## Disposition by finding

| Finding | Change and witness |
|---|---|
| H-1 | When the ordinary arrangement fails directory continuity, DISPOSE tries the exact swapped live/stage identities only with settled original retention and before the exchange record. The same allocation checker still requires all applicable object and nonce bindings. The test runs policy after the move and policy before the move with dispositions outstanding. After a restart, the owner supplies each of the three bound generation dispositions. The supervisor projects them, attests the exchange and reaches PROCEED. Both trajectories admit corrected selection. Premature move, substituted identity, absent disposition proof and EXCHANGE with unresolved taint refuse. |
| M-A | Both restore settings check every principal state, every incident reconciliation endpoint and every advancing first-command suffix endpoint. The search must reach an outcome within the stated bound. The tests distinguish a one-edge budget with an admitted command and no exit from the four-edge witnessed recovery. A damaged-directory reason is excused only with an injected evidence fault. |
| M-4 residual | Carried to Claude's 0.21 text. The Round 3 model already projects an owner's key-and-copy disposition for post-restart unmeasurable scratch and preserves a prior measured-removal digest when one exists. This round adds no new copy attestation authority. |
| Script Low, never installed | Teardown checks for the actual recognized unit file. It skips stop and disable when the file is absent, and cleans a published unit even if interrupted before its installed flag. |
| Script Low, residue and repeat setup | Teardown durably retains its latch until backing, key, readiness, manifest, challenge, installed executable and unit cleanup is complete. It removes the state last. The header names the retained staging copy, root/runtime directories, shared lock and user-side request artifacts. The stub kills teardown during backing removal and after unit removal, then provisions afresh with a different reviewed digest. |
| Script Low, permit | The header names the exact request, public fields, ownership and mode checks, required supervised measurement and pending live producer. Stub counterfactuals exercise wrong challenge, wrong permit type, a concurrent retirement request and a recorded restore. |
| Script Low, backing creation window | The header identifies the create-before-anchor window and the manual, independently verified owner step. The stub kills immediately after exclusive create for each backing. The tool holds on retry until the fixture owner verifies and removes its injected unanchored file. A separately planted unadmitted file remains unchanged by the tool. |
| Script Low, owner and procedure | `--owner-user` is required for setup, open, rekey and teardown. A fixed-path `getent passwd` lookup obtains UID, GID and home. Setup records the account in owner state and the boot unit passes the name back on open. The header supplies root-owned staging, reviewed-hash usage, space and packages. The unit carries `TimeoutStartSec=10min`. |

After successful teardown the residual owner-tool paths are the staged source (for example `/root/upms-luks.sh`), `/run/upms-luks/lifecycle.lock` and its parent, `/var/lib/upms-luks`, `/etc/upms-luks`, `/etc/upms-luks.d`, `/mnt/upms` and its `instance`, `verify`, `decompress` and `diag` mount-point directories. The resolved account's request directory and consumed `teardown.tsv` stay with the request custodian. Unrelated contents are preserved. The cleanup stubs exercise teardown against a never-installed setup and a setup whose unit file exists before its state flag is durable.

## Proposed readings

1. An observed exact swap under settled original retention may coexist with pending scratch disposition. DISPOSE accounts for unavailable scratch while preserving both directory bindings and the attempt's fences. EXCHANGE still needs all taint resolved and a positive sync proof. The physical exchange and its prior authorization are Gate C.
2. An exit counts only when its trajectory reaches `PROCEED`, completed de-enrollment or an explicitly listed restore hold. Evidence loss is an exception only for a trace with a named evidence-loss injection, a listed compatible hold reason, and no witnessed bounded exit. These exceptions preserve the remaining evidence for a separately authorized recovery procedure.
3. The proposed owner-tool defaults are a ten-minute boot startup timeout, a pinned non-root NSS account for each fresh setup, and reuse of empty administration/mount directories and the existing lock inode after teardown. The staged root copy remains the retry entry point. A prior draft state can be torn down using its verified installed bytes and recognized legacy unit. It does not assign a new authority to any user-side permit.
4. After restart, the owner's explicit key-and-copy attestation accounts for copies the supervisor cannot measure. Measured removal remains required where the supervisor has the mapping and the required readiness and policy evidence. The M-4 specification wording belongs to the integrating proposal.

## Explored endpoints and bound

The numbered schedule follows Round 3. It starts with one unenrolled instance and three scratch roles, permits one rescission before one non-rescinded attempt, and explores no-write, forward and corrected selection. It generates every serial order of the three scratch transactions with the image retirement in any of four positions. It checks a restart at every principal state. At the canonical role order with image retirement last it also injects the selected record and nonce losses, directory loss/replacement or unqualified witness, policy and policy-record losses, wrong retirement request, process sync loss, and the selected restore snapshots. Incident recovery follows one attributed automatic effect at a time. The explorer checks the resulting endpoint, then the endpoint after each advancing first command and its reconciliations. The separate mixed-request and repeated-restart tests retain their Round 3 purposes.

From each checked state the exit search follows deterministic reconciliation and tries applicable explicit commands plus an exact Gate C observation when awaited and up to one additional host restart. The bound is eight command or environment edges with at most 64 automatic effects per segment, including the initial segment, for an upper bound of 584 modeled transitions. An observed incident restart can therefore be followed by a second host restart during its exit search. The search stops at a concrete outcome and reports the longest successful witness it actually found. The direct endpoint probes also require an admissible command at every explored `PROCEED`. An evidence-loss exception requires a loss, corruption, replacement, wrong binding or restore injection on the path. A clean principal, restart or policy trace cannot use that exception based on the hold reason alone.

| Metric | `restore_via_tool` | `untracked` |
|---|---:|---:|
| Principal states | 13,739 | 13,739 |
| Principal restart placements | 13,739 | 13,739 |
| Role orders with image placement | 24 | 24 |
| Distinct checked states including principal | 150,747 | 146,171 |
| Distinct state/depth/evidence-loss contexts | 154,333 | 149,369 |
| Depth-one contexts, including principal | 23,944 | 23,944 |
| Depth-two incident contexts | 130,389 | 125,425 |
| Incident traces, including first-command suffixes | 155,830 | 149,702 |
| First-command suffix traces | 10,965 | 10,965 |
| Incident reconciliation visits including repeats | 427,084 | 423,068 |
| Distinct states reaching a bounded outcome, excluding listed terminal starting states | 35,629 | 35,629 |
| Longest witnessed exit in command/environment edges | 6 | 6 |
| Command probes in schedule and endpoint enumeration | 2,639,611 | 2,723,379 |
| Admitted commands in endpoint probes | 32,907 | 32,907 |
| Command attestation-omission checks | 27,740 | 27,740 |
| Continuation attestation-omission checks | 4,860 | 4,860 |
| Incident process crashes losing nonce-sync knowledge | 36 | 36 |
| Explorer wall time under nice 19 | 211.144s | 226.410s |

The observed-move principal rows 330 and 550 in each setting both reference policy incident group I188 in both settings. These endpoints satisfy the bounded exit check. The separate overlap test reaches 770 states via 796 edges at command depth five, including 234 edges reaching overlapping requests. The focused taint test covers seven prefixes, 12 taint-field deletions and 17 second-restart placements. The nonce test covers 18 positions with two process crashes, four release rechecks and 26 encoded rows.

### Holds accepted by the exit invariant

- `enrollment_terminal` follows completed de-enrollment and ends that enrollment.
- `owner_restore_pending_provenance` marks a recorded OD-4 restore requiring independent provenance outside Gate B.
- `restore_history_missing` holds under the independent restore serial when the body is absent or inconsistent. The tested protocol cannot establish the missed restore provenance.

Counts are endpoint visits, including repeated visits. A zero shows a listed reason had no exception visits in this schedule.

| Hold reason | Why the modeled command set may stop | `restore_via_tool` | `untracked` |
|---|---|---:|---:|
| `enrollment_terminal` | Completed de-enrollment ends this enrollment. | 2,256 | 2,352 |
| `owner_restore_pending_provenance` | The recorded restore requires independent owner provenance. | 6,128 | 0 |
| `restore_history_missing` | A surviving restore serial cannot authenticate the missing history. | 3,064 | 0 |
| `J_missing_after_A` | Authority survives without the journal proving the prepared prefix. | 4 | 4 |
| `close_intent_field_missing` | The owner's close intent no longer agrees with generation history. | 6,540 | 6,540 |
| `close_readiness_unverified` | The close lacks its measured scratch identity or readiness evidence. | 0 | 0 |
| `de_enrollment_release_unverified` | The de-enrollment record lacks its released predecessor projection. | 48 | 96 |
| `directory_continuity_unproved` | A bound directory was removed, replaced, or lost its qualified witness. | 4,242 | 4,246 |
| `generation_disposition_missing` | A consumed generation lost its retirement attribution. | 7,683 | 7,683 |
| `generation_filesystem_missing` | The reserved generation lost its filesystem identity. | 7,683 | 7,683 |
| `generation_history_missing` | The generation serial and surviving history no longer agree. | 19,905 | 19,905 |
| `host_generation_not_ready` | Live generation evidence or a prerequisite projection was lost. | 1,008 | 1,344 |
| `ledger_missing_or_chain_broken` | The sole ledger copy or its chain proof is unavailable. | 39,375 | 39,375 |
| `owner_enrollment_line_missing` | The sovereign enrollment line is missing. | 1,511 | 1,511 |
| `persistent_allocation_not_ready` | A persistent directory or its measured identity is unavailable. | 4,545 | 4,545 |
| `phase_authority_missing_or_stale` | The phase authority no longer matches the ledger. | 328 | 328 |
| `phase_fence_missing_or_stale` | The phase's stage fence is unavailable or stale. | 256 | 372 |
| `phase_journal_missing_or_stale` | The projection journal is unavailable or stale. | 144 | 144 |
| `policy_continuity_record_missing` | The policy guard and sampled incident scope no longer agree. | 3,026 | 3,026 |
| `policy_history_missing` | The independent policy witness chain is unavailable. | 1,513 | 1,513 |
| `prepared_authority_missing_after_stage_fence` | The stage fence survived its authority. | 2 | 2 |
| `registered_nonce_missing_or_unverified` | The registered nonce cannot be reconstructed from its digest. | 4,272 | 5,576 |
| `release_fence_lost_before_settlement` | Release lost its custody fence before settlement. | 112 | 112 |
| `rescinded_preparation_continuity_unproved` | The rescission cannot authenticate the surviving directories. | 6 | 6 |
| `retained_original_intent_missing` | The retained-original assertion lacks its durable owner intent. | 192 | 386 |
| `retirement_completion_missing` | Request-specific retirement lost its completion evidence. | 3,186 | 3,186 |
| `retirement_request_binding_mismatch` | The request no longer matches its authorizing ledger record. | 504 | 504 |
| `retirement_request_missing_after_close_intent` | The close intent survived its exact request. | 0 | 0 |
| `settled_phase_authority_missing_or_stale` | The settled phase lost its authority projection. | 656 | 712 |
| `settled_phase_projection_missing_or_stale` | The settled phase lost its journal or fence. | 488 | 970 |
| `settled_prepared_projection_missing_or_stale` | The settled preparation lost an exact projection record. | 240 | 254 |
| `stage_fence_missing_or_stale` | The active stage fence was lost after projecting authority. | 632 | 632 |
| `successor_lineage_or_readiness_unverified` | A successor lost the evidence required for adoption. | 0 | 0 |
| `unacknowledged_request_missing` | An attributed close survived its unacknowledged request. | 252 | 252 |
| `unexpected_nonce_file` | A malformed or unexpected nonce cannot establish registration. | 6 | 6 |
| `unpublished_mapping_unverified` | The unpublished mapping lacks the observed filesystem identity. | 0 | 0 |

## Counterfactuals and evidence envelope

The two H-1 trajectories exercise the exact exchanged identities and the original no-unresolved-taint guard. Four new one-rule source counterfactuals restore the original-placement-only DISPOSE, skip swapped object identity, permit DISPOSE before settled retention, or remove EXCHANGE's taint precondition. The previous 29 one-rule counterfactuals also run. The three prior local predicate probes on bound-taint retirement, host readiness and tainted successor adoption remain predicate-level checks. The short-budget exit and context-sensitive exception checks exercise the M-A oracle directly. The owner-approved restore setting is primary. The untracked setting remains a counterfactual where matching released bytes can serve.

The material results concern bounded protocol recovery, actor and evidence attribution, and the disposable host/owner-tool lifecycle. The generated table retains principal predecessors and edges, decisions, ordinary admission and incident groups. Logs retain module outcomes and exact source digests. The model fixtures provide typed evidence, and the owner-tool stubs approximate the host topology in temporary directories, using file-backed fixture data to make a new backing independent of the deleted one. The run covers neither actual kernel mappings, mount or systemd behavior, real reboot and restart durability, lifetime key erasure and remanence, nor a live supervisor permit, production evidence producers, capacity qualification, physical exchange, migration or a real enrolled workload. The principal schedule does not cover arbitrary role interleaving, fault combinations at every placement, unbounded restart depth, arbitrary restores, multiple post-rescission attempts or concurrent enrollments. The tests ran under an unprivileged account and used no network or privileged host operations. No agents were launched.

These judgments use D3 lifecycle ownership and the Round 4 D4 brief. No consequential judgment relied on accepted D1 or D2 authority, so no D1/D2 tension search was triggered.

## Runs, digests and lineage

Logs reside in `R/.dev/wip/i16c/r26/`. Each module used `PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests <module>`, one at a time. The final protocol run generated the state table at a disposable path and the delivered table is a byte-for-byte copy. The run headers bind the Git base, dirty-path count and subject digests.

| Log | Outcome | SHA-256 |
|---|---|---|
| `gateb_r4_protocol_1.log` | `tests.test_gateb_protocol` exercised 14 tests in 246.455 s, exit 1. One failed check identified the omitted stage-fence-loss reason in the evidence-loss exception list. | `19b2c22f13523f9f02d1ab6c49e288cd918e298120cc564d4c406db6f9bb4cf5` |
| `gateb_r4_protocol_final.log` | `tests.test_gateb_protocol` passed 15 tests in 439.942 s, exit 0. Both restore settings completed and all 33 rule counterfactuals were caught. | `186265e5ee9349962acc5f8a205328951101a30e0dc4bcda67b10a80951a3ecd` |
| `gateb_r4_host_final.log` | `tests.test_gateb_host` passed 62 tests in 489.628 s, exit 0. Stub matrices covered 93 setup, 67 boot and 31 retirement kill placements. Bash syntax exited 0. | `f359495d2fc268404236f683c4af1ef08439d7c49f130463cb7d763ddcc6deb3` |

The successful modules totaled 929.570 seconds under nice 19. The exploratory and final protocol runs together took 686.397 seconds. They exercised one Round 4 model source and two explorer/test snapshots. The first run reached the `restore_via_tool` check and reported that a deliberately deleted stage fence had an unlisted hold reason. The final explorer adds that reason with fault provenance, tracks clean and fault contexts in the command-suffix cache, and checks the source of an exemption directly. It also adds the premature-move counterfactual. The 32 first-run rule mutants are included in the final set of 33. Both runs reuse the same modeled evidence and input families. The final host run exercises one owner-script and fixture revision, including the strict manifest and readiness replay into the model. The protocol changes follow the Round 3 disposition. The explorer fixes follow the reproduced loss and recovery cases. There was no held-out workload, native deployment observation or empirical parameter fit used in selection.

| Candidate path | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `f24818cb117605251c869e6fee66f5bead5ace9dff6d0bc54cbcf5809effe800` |
| `tests/test_gateb_protocol.py` | `0d62b18187086ba9dd2da4f10c858e187bb8d88755570a314b022e5d4e2cfd8d` |
| `src/upms/gateb_host.py` | `f336762eec2788a1ca2287d28d7473ce593ddc1d5e99884cebb18a8d8efb7755` |
| `tests/test_gateb_host.py` | `01ed2c2c7b3acfbc0651119773e296dfbebb9061141d1a72da51f322d6541e34` |
| `ops-draft/upms-luks.sh` | `60d0c0602cce78428bfdb926a511841a4e40a53f2ea76ec9e2ccd029c4ced92a` |
| [Round 4 generated state table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_4_2026-12-16.md) | `48eaf1e9c0dc5255de759db3441c43471902da3224f84caae1e06c164203489a` |
