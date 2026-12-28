# UPMS P41R implementation for Claude review

25 December 2026 · SSDP 7.2.1. The review input is `UPMS_Increment_16c_Boost_P41_Claude_Review_2026-12-25.md` (SHA-256 `8d36b2718967d3a2ce88d54ed988209a8a11f89de55951cb44b44785796f3f38`). I matched D4 0.85, evidence 1.89 and Amendments 1–10, 12 and 13 to their owner-bound hashes. Amendments 11 and 14–17 were outside this piece. D4 §§3.2, 6.2, 14.5 and 15 and evidence BK-1, BK-2 and BK-6 govern these repairs.

## Findings and repairs

| Finding | Judgment and repair |
| --- | --- |
| F-RP41-01 | Confirmed. A movable hashless remote now verifies its partial and its final name with one stream each. A comparable provider SHA-256 is decisive, including on mismatch. Direct upload verifies the final name once. Dated retention verifies its survivors and is exercised against an in-memory provider with no local backing path. |
| F-RP41-02 | Confirmed. The writer clears abandoned build directories under the archive lock before estimate, reserve, transfer setup or preflight. It preserves the original archive identity through the attempt receipt and staging row until reconciliation. The reserve refusal leaves the inventory, log and targets intact. Launch, unresolved restore, locking, target selection and cancellation can still refuse before file cleanup. An uninspectable staging path keeps its row and refuses. |
| F-RP41-03 | Confirmed. A complete signature under the configured signing key and a matching full archive identity suffice for a witnessless copy to return or count toward dated retention. Local copies are read in place. The remote worker streams the copy and returns its public signed fields. The writer checks the signature and identity itself under §3.2. New local and hashless publications need no witness. A remote whose final name was verified by comparable digest keeps the private witness for subsequent digest comparison. |
| F-RP41-04 | Confirmed diagnostic gap. The refusal now names the first damaged wrap's kind, key ID and version, or the sealed result's kind and result ID. The missing-scope-key diagnostic also names its reference. The prior archive survives a rejected build. |
| F-RP41-05 | Confirmed. Both failed-attempt receipts are sealed when the receipt scope key works. A correctly sized replacement key can appear usable to a wrap call. When existing wraps are present, the failed-attempt path authenticates one under the current uncached KMS key before sealing. The clear inventory-only form remains available in the existing fallback. |
| F-RP41-06 | Confirmed. I-24, I-68 and I-174 and the damaged-wrap test name describe the repaired behavior. The sealed-result scan uses a PostgreSQL server cursor with a 64-row fetch size in both build and test restore. |

## Open owner questions and costs

**D4 §14.5.** Should a damaged required wrap or sealed result refuse publication, or should the build publish beside the older copy and retain it? Refusal wording is “A required key wrap or sealed result that fails authentication fails the build with `archive_failed{incomplete}`.” Publication wording is “An otherwise complete cut with a damaged key wrap or sealed result may be published as degraded, and the last verified copy must be retained until a healthy replacement is verified.” Existing wrong-key receipts still require an owner disposition.

**F-B33-01 remains a SERIOUS CHALLENGE** to D4 §§6.2 and 15. The existing clear archive outage receipt still needs an owner decision on its states, storage and upgrade handling. Amendment 13 preserves content-free attempt accounting under its own rules and supplies no specific exception for this clear terminal result. If existing wraps all fail authentication, the failed-attempt path cannot distinguish a wrong scope key from damage to every wrap under it. It uses the existing clear fallback.

A movable hashless remote adds one full final-name download. With dated retention of N, publication can reread N−1 older survivors in place or over the network. Crash recovery can verify all N before publication. A usable remote witness avoids the data transfer. Listings, provider hash work, private receipt I/O and a recovery-log scan still cost time. The named cursor bounds client batching by row count. Individual sealed values, the key inventory and opened-key map, payload buffers and log checks still contribute memory. Fetches add database round trips. A failed receipt can scan the existing wraps under the normal commit lock before it can use the key or fall back. The duration of that failure path and its effect on concurrent commits remain unmeasured.

## Evidence and limits

All Python test runs used `nice -n 19`, synthetic fixtures and at most two concurrent test launchers. Unix sockets worked in the exercised fixtures.

- `backup-final.log` passed 16 tests, including BK-2 reserve and remote crash points and the separate transfer process. `provider-final.log` passed the standalone in-memory provider case before the §3.2 correction. The earlier full `test_backup` run had 131 passes and four failures. The four cases passed in the focused reruns after the fixture and assertion corrections.
- `integration.log` passed 74 tests across committer, keys, upgrade-source, the surviving-log restore, and restore reconciliation. `p41-control.log` rejected the supplied P41 source on all nine focused cases, with subtest failures covering the same causes. `text-gates.log` passed the final README and test-name assertions and rejected all four P41 values and individual reversions.
- Ten `p41r_*` mutants challenged streaming, staging order, witnessless verification, identity, the worker boundary, diagnostics, receipts and cursor batching. Four inherited mutants exercised wrong-key receipt poisoning, final-name loss, pruning by inventory state and witness MAC validation. All fourteen failed their intended cases. All 26 P41 and P41R registry definitions had valid anchors.
- `signature-boundary.log` passed 12 tests after the §3.2 correction, including the worker socket, an isolated in-memory provider, local returns, and surviving-log restore. The socket mutant failed the IPC assertion. The three provider mutants and the isolated P41 provider control also reproduced the intended failures after fixture isolation.
- Variant lineage comprises the supplied P41 control, four successive P41R source states through the final transfer-boundary correction, and fourteen single-fault overlays of the intermediate or final P41R source. The four text-only reversions were separate checks. The fixture comparisons reused synthetic data and selected paths named in the review. No held-out data or production variant selection was involved.

I produced, ran and read synthetic PostgreSQL, filesystem, rclone-local, in-memory provider, socket and fault-injection results. The witness-loss fixture models the relevant restored state by removing the private witness from otherwise valid copies. Material findings from tools are the defects and costs above. The original environment path did not resolve, and the fixture environment was one directory higher. Intermediate fixture corrections included the log result reference, archive identity, remote retention metadata and the provider fixture’s shared tenant history. One inherited mutant needed a syntactically valid replacement before rerun. No agents ran. The null envelope excludes owner data and credentials, a real provider, production recovery and capacity qualification, and memory at the 100,000-record BK-1 envelope. The 600-capture BK-2 timing case remains open. The observed shared-host load remained around 14–18, and the launcher had one CPU available. The available F57 timing control was not run.

I checked the D1 1.22 and D2 1.18 hashes against the 9 November ratification and D-208. No repair decision required using a D1 or D2 rule to settle the storage behavior. I searched W22 and W22 r2, W26, P34R, the P37R3 review, the P41 report and semantic history by D1 1.22 F-43–F-46 and F-49/F-50, D2 1.18 §§3–4, 7.4, 9.4 and 10.8, and by recovery, availability, pruning and hidden coverage. The registers carry SC-16C8C-01/F-080-01 (Claude/Sol, D1 F-46.3, D-209), F-A4-14 (Sol, D1 F-46.2, successor passed and D-214), SC-D205-R3-01 (Astra, D2 study rule, D-207/D-208) and F-CT5A-02 (Claude, W-23, D-221). They also carry F-B33-07 (Sol, D1 F-46/F-49), F-B21-02/F-P34R-1 (Sol/Claude, D1 F-46), F-W26-01 (Claude, D1 marker, routed by D-220), P14/F-RP14-01 (Claude, D1 F-46.2, P24 answer), the one-span limit (D-216), F-D122-01 (Claude/Astra, D1 F-39), F-FS7-04 (Claude, D2 §9.4 fixture) and F-D207-R3-01 (Astra, D2 §10.8, carried by D-208). None supplies a backup-publication rule. Hosted issues, private discussions and exhaustive predecessor branches were outside reach.

## Changed files and SHA-256

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `fc425026ba37d14c5124ecb444e86a2f285738b572747462ed1a702e22c00a55` |
| `src/upms/archive.py` | `3b3496b44f35463ae3194666687eea0bd798e57aa9b8a1103ba752108d58cea7` |
| `src/upms/backup.py` | `97254eb44fa27e6392d94be965a57945064a5d8cedf870ca25d9e4afc4d61a0c` |
| `src/upms/backup_worker.py` | `224bc4f1452c379a522eb016bb97feb9c386442576f14cdd4f54b4613bcdc491` |
| `src/upms/committer.py` | `2b14b27a01e06337ecff8d8601b00b12ab56a767e0bf7c4bb75ab3eac8a134f0` |
| `tests/review_mutants.py` | `78a0e12e4c287ce04f19f34be3e4c95c4071ed41a52076c87aeccf802d8c8e49` |
| `tests/test_archive_ops.py` | `69ca2b23e8abd27b42f7ff4f3b195553534afa9a3de0e5dd0da4a63b818e69dc` |
| `tests/test_backup.py` | `07aa842af38fb8288c4166f0d035b4a7a6d5b281efdfea2e45b2244b52595753` |
