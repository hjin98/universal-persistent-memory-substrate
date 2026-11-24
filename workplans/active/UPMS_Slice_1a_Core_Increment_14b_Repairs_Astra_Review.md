# UPMS Slice 1a-core Increment 14b Repairs Review (Astra)

## 1. Reviewer, scope and decision

- **Family/name:** OpenAI; Codex, GPT-6-based. “Astra” identifies the requested review role; the exact backend identifier is not independently exposed.
- **Harness:** Codex, read-only shell inspection and Python static analysis. No subagents.
- **Date:** 23 November 2026, America/Chicago; the request is dated 24 November.
- **Protocol:** SSDP 7.2.1, explicitly assigned by workplan candidate 4. Software-implementation review skill applied.
- **Independence:** This is supplementary **same-family review of Sol’s implementation**, not the required outside-family implementation review. Both first-round reviews were read; this review is not blind.

**Decision: NO-PASS within increment 14b’s stated scope.** The F-3 repair introduces a concrete regression: a failed archive on a permanently unreachable target cannot take the owner-attestation exit required by core §12.7.

No files were created, written, renamed or deleted. No tests, product programs, database operations or mutation executions were run.

## 2. Candidate and checked hashes

The clean worktree was at:

`ac3de1756c576cfa4cd4e8ca44db34c483bcf292`

Its immediate parent is:

`af868abfabd5c578a1d6b15b36d167d9aedd429b`

All **28 round-two package hashes matched**, including a final recheck. Hash verification establishes identity, not complete semantic coverage.

Path abbreviations:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt14b/src/upms/`
- `T/` = `.dev/wt14b/tests/`

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_14b.md` | `64f1ac393ee9a8c643bd82891a4c50929c64069a5eba95442e6a97a9bb33d1c6` |
| `W/UPMS_Slice_1a_Core_Increment_14b_Claude_Review.md` | `4b30940479be84f7412d372f4d5ebf0d0efe02338c50daaebf8822314b364308` |
| `W/UPMS_Slice_1a_Core_Increment_14b_Astra_Review.md` | `052bdb2f86489caa4a9ef357bedfc415481b7277c55a10cbae974d2a891cbf00` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `.dev/runs/s14br1/brief.md` | `319f9dda0dc5959a4fe76119e39a00e5a1ed46633b14aa62e5dfbae768540c67` |
| `.dev/runs/s14br1/report.md` | `c9f540d4c3eb53a3c1c09b92210b16396ac8fc00b840d3079510ca2286ba7c44` |
| `S/README.md` | `ece38a346926e80a449a7492427deeebdbba4cf832ffe052dfa8191175d72f2c` |
| `S/archive_ops.py` | `2271f3cda750864b081ff706e94b4862ad2c7de4e7c862557d190d3837c382b5` |
| `S/backup.py` | `32f6162fe8997b21b7a3e636301393ce44ba328e197f6febbff3daa7345e5b1a` |
| `S/cli.py` | `5aa27864c1878707cd4ba47aa79fcf63ffa61bb196b040d92587f537eb4f1bdc` |
| `S/daemon.py` | `ff19cfb62e07d029c9163ff4e393faaa32fa5bf8e770865063d679d0c64e8361` |
| `S/deletion.py` | `eeb455c7a5758cae955331c812916a6255df87478a5352af975b4ac088137a63` |
| `S/keys.py` | `5d9580e0db316f2721ff56051f96c4b5ec8959fa52f68b07fa7f12bfb7dc61ae` |
| `S/overview.py` | `cf139daf679d0311821897613a96667e4f5822c0c7ad72520267bc5ee2a95448` |
| `S/reconcile.py` | `36232702167a8a173a4205617a4d5c4bf28adf62663e6be83344e3088ee7a15a` |
| `T/README.md` | `ca87f37d0e5f2d90cb51bcc34ba39d1ac8133e9bc4309eeeffab5bfd5ad6a408` |
| `T/review_mutants.py` | `656677509892fe9f7c4dfc3969ef57676940d590f519ad35b1546c3e8685197d` |
| `T/test_archive_ops.py` | `8c423caf79973d6bb954636e8b5a7093a9900e26831c4aecc4d51b8c580c6837` |
| `T/test_overview.py` | `a56ef8b7bc04bf005a3541c3307ac780a59d92aad066467875549d827c345796` |
| `S/archive.py` | `67a274e21a141a0edad0e5ddcbc1d553d8a028bb8633d66e5e393877f2cc8d26` |
| `S/backup_worker.py` | `90ce6e2c70a36688953e23ba1021fcec40b53a5830348b704b986aef0620a223` |
| `S/purge.py` | `8aa36952c4c5c7177e0686ac6366374e374a287bc0cb5ac30b0edca6f531270c` |
| `S/committer.py` | `56ab54af5a3380032197540bf4c19ae5060caea0c56adf5dafd85bbae0f10c87` |
| `S/recovery_log.py` | `fc7970dfbfe12d458da3793fafac3bf6b67a23e8a031736b4217b09dbbca95ee` |
| `S/logged.py` | `ce8f68ea8de9e135a84e1c6e956f946917a3f36388b5d8031ec9573bb0e7c380` |

Additional files hashed during authority, implementation and evidence inspection:

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_14b_Repairs.md` | `e7b35d87374305705c1176cb56d5715d3f8e1d85e16472352f9e4ea00d4395ca` |
| `W/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `W/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` |
| `S/reads.py` | `e0f3c122eac7132d83f6b2bc62895a6d95b75acaccdd1d970f92d6578b7ea2e1` |
| `S/restore.py` | `93c1a917e87633c408be93b4136afc40877457ac23933ffd214d62ecc6f4525c` |
| `S/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `.dev/logs/wt14b_mod3.log` | `01d95e5f57b087e83d7b9ce687769a31da7d2bec231737316f4dd740496d60eb` |

## 3. SERIOUS CHALLENGE

**No new upstream SERIOUS CHALLENGE is established.**

**SC-I14AR-C01 remains open:** subsequent archives include pending wrapped keys, so continued archiving can prevent destruction. I-150 now correctly distinguishes the localized dump policy from its four companion copy-accounting sites. This closes the documentation finding, not the challenge.

SC-I12C-01, SC-I14A-A01 and SC-I13A-A01 retain their pending status. This review does not adjudicate them.

The new finding below is a D4 implementation defect under a coherent core requirement.

## 4. First-round dispositions

“Closed” below means the identified defect is repaired in the inspected source and appropriately targeted by the inspected tests. It does not mean that outstanding execution or qualification evidence has passed.

| Finding | Disposition | Basis |
| --- | --- | --- |
| **F-1** | **Closed within the requested repair paths** | Both reconciliation forms and `attest_copy` enter `_backup_reauthenticate`; CLI paths prompt and require a reason. Named-set, scan and closing reconciliation entries use the owner principal. Copy attestation retains the owner binding. Restore applies committed entries using their recorded bindings without requiring obsolete credentials. Negative authorization and positive attribution tests target these claims. |
| **F-I14B-A01** | **Closed** | All 14 `Writer._conn()` call sites use scoped connections. `read_snapshot` supplies a separate read-only, repeatable-read transaction. The maintenance loop catches ordinary unexpected exceptions and records their class. The coordinated transaction/rollback test exercises the original visibility defect. |
| **F-I14B-A02** | **Closed** | The configuration-existence gate is removed. The new never-configured fixture follows continuations and checks rendered content against the release ledger and L0 budget. |
| **F-2** | **Closed** | Same repair and evidence as A02; I-147 is corrected. |
| **F-3** | **Partly closed** | Managed `staged`, `verified` and `current` copies cannot be attested away; archive inventory now controls archive holds. However, the broader rejection also removes the exit for failed copies on unreachable targets: F-I14BR-A01 below. |
| **F-4** | **Closed as documentation** | I-150 names `keys._archive_copies_holding`, `inventory_copies`, `destroy_retired` and `deletion._copies` alongside the dump policy. |
| **F-5** | **Closed** | Timeout handling uses the active attempt identity, waits for an admitted record operation, and skips copies with terminal attempt outcomes. The two-target test distinguishes successful publication from the stalled target. |
| **F-6** | **Partly closed** | I-154 and the outstanding-work list disclose tenant-wide over-conservative holds. Filtering to pre-restore content remains unimplemented. This is the expressly retained limit, not a repaired behavior. |
| **F-7** | **Partly closed** | The transactional-interruption test now checks exact-read refusal and real E1 evaluation with a surviving positive control. Mutant claims are narrowed. Both unrecorded refusal reasons receive bounded backoff. The transient `unreachable` behavior remains explicitly limited by I-155; assembled signal/provider and pilot-scale evidence remain open. |

## 5. New finding

### F-I14BR-A01 — Medium, blocking: failed copies on unreachable targets have no attestation exit

**Exact locations**

- [deletion.py:850](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt14b/src/upms/deletion.py:850): the new whitelist rejects `failed` as `forbidden{copy_not_attestable}`.
- [deletion.py:868](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt14b/src/upms/deletion.py:868): replayable attestation updates only `unreachable` and unknown-retention `provider_held` inventory rows.
- [archive_ops.py:319](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt14b/src/upms/archive_ops.py:319): timeout legitimately produces `failed` while preserving `may_exist=True`.
- [backup.py:1200](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt14b/src/upms/backup.py:1200): `mark_unreachable` handles only `current` copies. The transition table likewise provides no `failed → unreachable` transition.
- [keys.py:495](/home/samjin/agent-skills/universal-persistent-memory-substrate/.dev/wt14b/src/upms/keys.py:495) and `deletion.py:667`: that remaining inventory copy continues holding key destruction and deletion completion.

**Requirement**

Core 6.29 §12.7 gives a copy on a target UPMS can no longer reach an exit through the owner’s attestation that it is destroyed. D4 §12.6 carries that exit into deletion accounting. The repair brief requested refusal for `staged`, `verified` and `current` managed copies.

**Concrete counterexample — statically derived, not executed**

1. Archive A, whose cut includes X, starts publication to a removable target.
2. Shutdown expires after the copy has been claimed or verified but before its terminal publication record. `_record_timeout` records A as `failed`, with its claims and `may_exist=True` preserved.
3. The target becomes permanently unavailable. The owner subsequently destroys the medium and can truthfully attest its destruction.
4. X reaches `purged_live`. Other copies and staging holds have been discharged.
5. The owner supplies valid fresh credentials and a reason to `attest-copy` for A. The new whitelist refuses it because A’s inventory state is `failed`.
6. Scanning cannot turn that row into `unreachable`: `mark_unreachable` considers only `current`. Recovery cannot verify removal from the unavailable target, and provider expiry does not apply to this failed local copy.

A therefore continues blocking completion and key destruction despite the contractually permitted owner attestation. The repair’s inventory-authoritative accounting also means that merely restoring the old per-deletion attestation overlay would be insufficient and would reintroduce inconsistent custody reporting.

**Bounded repair**

Preserve the managed-copy refusal. Give failed copies whose target is unavailable a durable path into the existing unreachable-copy/owner-attestation mechanism, preserving their attempt outcome, claims and closure. The attestation must update canonical inventory, and replay must reproduce that exit.

Add a regression through timeout or failed publication, target unavailability, authenticated owner attestation, inventory exit, and deletion/key-hold release. Retain the three managed-state refusal assertions and add a mutant that removes the failed-copy exit.

**Why this needs repair now**

This is not I-155’s disclosed temporary protection degradation: that limitation concerns copies already classified `unreachable`, which retain an attestation exit. Here the repair rejects the exit altogether for an ordinary failed-publication/lost-target trajectory. No cited limit scopes that trajectory out.

## 6. Regression, tests and retained limits

**Read consistency.** The scheduler’s configuration and inventory queries share one committed snapshot per `trigger_status` call. I found no reproduction of A01’s provisional-row trajectory. Separate read scopes can observe successive committed states; they are not one global snapshot. In the inspected trigger path, a target removed between due-selection and `Writer.run` is rejected by the latter’s current configuration check, and maintenance continues.

**Backoff.** The one-minute deadline defers automatic attempts without recording a completed attempt or clearing the underlying due condition. At expiry, due targets are recomputed. Policy expiry still runs during backoff; manual runs use a separate path. I found no permanent suppression of a due archive in these paths. The fixture-clock test covers both refusal reasons and the exact retry boundary.

**Authentication and replay.** Reauthentication is enforced at live command admission. Committed replay uses the recorded owner identity rather than prompting for a credential that restore may have replaced. The reconciliation replay test checks owner-bound idempotency rows. This does not retroactively reattribute historical service-attributed entries.

**Tests and mutants.** Read-only AST/literal inspection independently found:

- **626 mutant definitions**
- **40 `c14b_` definitions**
- **0 invalid anchors**
- **0 missing intended test methods** among the `c14b_` mappings

No mutant was executed. Anchor validity and method existence establish neither a kill nor its cause.

The new tests generally target their stated repairs. The F-3 test covers rejection of the three managed states but lacks a positive exit case for failed/unavailable copies. The shutdown test itself establishes the precursor state for F-I14BR-A01, but does not follow it through deletion accounting.

The renamed expiry mutants now claim deadline equality, and the transfer mutant claims explicit collision refusal. The E1 mutant targets the tombstone filter rather than merely the interruption hook. The T168 fixture remains transactional rollback evidence, not process-crash or pilot-scale qualification.

**Execution evidence.** The inspected module log records **338 tests in 506.633 seconds, OK, 2 skipped**. Its launch provenance was not independently reconstructed. At final inspection, `wt14b_suite2.log` and `wt14b_unix2.log` contained no terminal test summaries. Complete intended-test kills remain unverified.

**Retained readings.**

- I-145’s attestation-only exit for untracked listed names is an explicit conservative limit.
- I-154’s tenant-wide holds remain disclosed behavioral debt.
- I-155 honestly describes the transient-unreachable limitation, but does not cover F-I14BR-A01.
- I-149 correctly identifies 365 days as an implementer-chosen proposed D4 §22 default.
- I-150 preserves the pending owner ruling.
- P-9 sizing, aggregate T168, real signal/stalled-provider behavior and other assembled branches remain open under the workplan.

These statements are technical review dispositions, not ratification of the readings.

## 7. Decision and closing disclosures

**NO-PASS for increment 14b at `ac3de1756c576cfa4cd4e8ca44db34c483bcf292`.**

F-I14BR-A01 supplies the concrete counterexample. Passing the outstanding suites and all intended-test mutant checks would not close it without repairing and exercising that trajectory.

**Material findings.** One new material D4 finding, F-I14BR-A01; the carried Serious Challenge and evidence limitations above. No new scientific or numerical finding is asserted.

**Realized results and null envelope.** I reviewed reported development results and the completed module-log summary. I produced hash and static-analysis results and this review record; I ran no product experiments. Examination covered the repair diff, relevant D3/D4 requirements, authentication and replay routing, connection ownership, scheduler/backoff, timeout accounting, copy exits, tests and mutation definitions. Materially unexamined were live concurrency reproduction, real signal/provider shutdown, complete regression and mutant execution, pilot-scale timing, replica/deferred restore branches and erasure qualification. Materiality was judged against truthful custody, authorized exits, operational continuity and the required inspection surfaces.

**Variants.** I compared two source revisions—the base and repaired candidate—and inspected 40 proposed increment-specific mutant variants without executing them. The structural anchor analysis covered 626 definitions. No experimental survivor or parameter configuration was selected, and no held-out data was used. The implementation’s complete earlier trial history was not reconstructed.

**D1/D2 tension search.** The decision relies on D3/D4 custody and lifecycle contracts, not a new judgment about D1 formulation or D2 retrieval validity. For context, I searched the local D1 1.22/D2 1.11 ratifications, their named reviews, semantic history and current owner questions using revision names and finding identifiers. The records retain:

- **F-D122-01:** D1 1.22 §0.1’s historical predecessor-label defect; recorded as nonblocking editorial debt by the OpenAI/Codex reviewer and carried forward by the owner ratification recorded by Claude.
- **F625-01:** D2 1.11 §2’s `X_mod` unit-cell omission; recorded as nonblocking editorial debt by the OpenAI/Codex reviewer and carried in subsequent ratification records.

I do not close or extend either finding. External native issues and the complete predecessor history were not searched; this is not comprehensive D1/D2 tension clearance.

Prior memory supplied review-boundary guidance only; current candidate and authority identities were checked locally. This final message is the review artifact. Repository persistence is left to the caller under the explicit read-only instruction. It grants no implementation acceptance, case closure, merge or deployment authority.

