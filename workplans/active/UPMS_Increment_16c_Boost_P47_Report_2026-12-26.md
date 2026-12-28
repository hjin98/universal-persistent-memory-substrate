# UPMS Increment 16c Boost P47 — Amendment 14

26 December 2026 · SSDP 7.2.1 · D4 implementation candidate for Claude review

D-226 binds Amendment 14 draft 11 at `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`. The D4 0.85 and evidence 1.89 hashes matched the amendment's input table. The implementation starts from the supplied F75 tree. Qualification and code acceptance remain open.

## Changes and material findings

- **F-B33-01 and F-B39-06.** F75 committed archive transitions with a clear result on a sealing outage and stored both deletion result fields in the clear. Archive transitions now need a sealed result in the canonical transaction. Their authenticated entry can still survive an outage and resolve on retry. The renamed archive result-key check remains necessary for failed attempts. A successful wrap alone cannot establish that a replaced scope key is the key that opens the tenant's existing records.
- **Deletion result.** Only a barrier this request actually applies can commit on a typed KMS outage at sealing. The existing JSONB field stores only `true`, atomically with the restriction and the bound result and outcome. A verifier checks the authenticated operation and durable decision against the canonical binding and restriction. A retry under current authority or the purge controller can then seal the original `deletion_id` and `status: requested`. The KMS delivery refusal uses that original status and carries the request ID, outcome, and `result_available: false`. Earlier clear objects are refused on open and never converted to markers. No schema migration is needed for the existing JSONB column or the undeployed F75 fixtures. Use fresh fixtures. The established upgrade-source refusal still applies to old unsealed publication results.
- **Live decision order.** F75 stopped a barrier behind an unrelated open entry. The resolver can now pass independent grants, cancellations, schedules and archive inventory transitions during a typed KMS outage, after the required log prefix is durable. It keeps dependencies ahead of the barrier and rechecks its plan and authority. A stored void whose receipt cannot open wraps the KMS error with outcome information, so the resolver checks the typed code and reason as well as the operation dependency. Other operation kinds retain priority where independence cannot be established from these entry facts.

## Evidence and limits

- `baseline.log` and `baseline-order.log` reproduce the F75 faults. `void-before-and-restore.log` isolates the wrapped KMS reason before its repair and records the ordered restore witness. The expanded F75 replay in `f75-expanded.log` separated 11 failing checks from five controls that already passed there.
- `p47-final.log` ran 20 checks with 17 passes and the three expected failures below. It covers field-free and lost markers, withheld or mismatched proof, authority withdrawal, durable decision with the KMS down, controller settlement, missing scope key, prefix and prerequisite order, an open archive transition, restart, and archive restore with the earlier cancellation held. The recorded archive kept the deletion at `purged_live`. `control-final.log` ran 21 with three expected failures, including the KMS-1 and BK-2 controls. `core.log` ran 84 with three expected failures in an earlier regression run.
- `unix-controls.log` passed five socket controls. `replica-controls.log` passed three physical-standby controls for RL-1(a), RL-1(b), and BK-6.
- `mutants-new.log` and `mutants-final.log` caught all 14 distinct P47 mutants, including two rechecks. `mutants-reanchored.log` and `mutants-reanchored-remaining.log` caught all nine re-anchored mutants. I corrected a mutant edit's indentation before running the last four. Final anchor check in `anchors.log` gave 3,294 definitions and zero invalid anchors. Runs used disposable stores, with TCP for initial runs and Unix sockets for later controls and mutants. Fixture sentinels recorded zero real-host probes. Log trace paths were shortened for the handoff.

I produced, ran and reviewed realized synthetic service replies, canonical rows, log order, restart and archive-restore results, and mutant outcomes. No agents contributed. The null envelope covers production custody, real KMS and network timing, full W-66 and W-67 fault combinations, process-kill variants, representative load, and independent review. I evaluated two product variants in one lineage, F75 and its direct P47 repair, with intermediate debug runs. The counterfactual variants came from local single-fault mutations of the P47 code and re-anchored earlier review definitions.

I searched accepted D1 1.22 (P2, F-3b, F-46.3 and F-53) for changes to the meaning of a committed act, withdrawal, unavailable coverage or confirmation. I searched accepted D2 1.18 (§§3.4–3.5, 7.4, 9.4, 10.5 and 10.8) for implications for deletion summaries, coverage, errors and paired evaluation. I checked the recorded D1 F-D122-01 and D2 F-D207-R3-01 residues and the disposition of SC-D205-R3-01. No material D1 or D2 tension was found in this scope. Realized retrieval and scientific coverage effects and external issue records were outside reach.

## Stop boundary and remaining design

Items 1 and 2 are the implementation scope at 134 net product lines. I judged that independent deadline observation during a held append, shared reply proofs and accounting across entry points, and serialized cancellation admission would take the full change past the brief's roughly 400-line limit. The three expected-failure probes retain the F75 reproductions for an unproved pending pair, unaccounted capture refusals and late canonical cancellation.

- **Replies.** Establish current authorization and the restore gate first. Carry admission proof, required decision durability and delivery availability separately, by binding. Observe both fences from the persisted barrier time independently of log I/O, then use the existing release or size-only accounting before sending. Carry confirmed replica durability through decisions and keep restore resolution and reissue child bindings separate. Route the four capture refusals through size-only accounting.
- **Cancellation.** Use the same database clock as `execute_at` under serialization immediately before the complete local append. Bind the sample in authenticated entry metadata, including for multipart requests. Resolve uncertain admission before controller execution and use the proved sample on retry. The due-time test currently protects an unresolved prerequisite during the outage. Its eventual timely outcome after the cutoff still needs this change.
- **Evidence.** W-66 and W-67 remain open. The remaining cuts include deadline precedence while the append is held, release-accounting failure, combined dependencies, surviving sealed versus missing result copies, and confirmed versus unconfirmed standby durability. SC-P36R-01, F-B29-01 and F-B11-05 remain outside this piece's implementation.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `effeb0bc6ce8245623ea20f8f51fe414b815e65998b5a25f2f93f6d277d96696` |
| `src/upms/committer.py` | `7ce4e322c9dcda9c1a5be68cb9ac494d2f9b2673f61c80f3c3c76f97f50b75fb` |
| `src/upms/daemon.py` | `f8f94b5b8a85f3241f6465d5921fbb4b4a63172adb3fe0e576156b8215d25825` |
| `src/upms/deletion.py` | `f76565412edf789bf562e6cf6e9e54d90300c2c95031acd2f49ccef25363526b` |
| `src/upms/logged.py` | `f9d569b6986f8d52d8e096e5779b4295b9321976075ffffe5151ac8c3d743a1e` |
| `src/upms/purge.py` | `b9fd25076e460df6bb744ab65898a449d33da611e9ab58d7060d17b3e610b7bd` |
| `tests/review_mutants.py` | `6a0deaee6cd5727565c5d497c655f7c62a80bb5f7e0242040fabc3e92b655032` |
| `tests/test_backup.py` | `0f62b6d9ab29fd77c264d8431a4ba4e8ac0e40ba0eb1b795ba2fbc88947c3120` |
| `tests/test_deletion.py` | `48d4f1d6a4d9f58f24876dd75d659a86c4f801672edc8fa437125ace3146227d` |
| `tests/test_p47.py` | `c02365d5042ad3da8af98f6db28553eebddf13e5d1a12de9bf77e58eb7a6665d` |
