# UPMS Owner Ratification of the D4 Specification 0.16 and Evidence Specification 1.14, with Decision D-144, 6 November 2026

6 November 2026 · ratified and decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification.** The author asked "Ratify D4 0.16 with evidence 1.14, and the narrower KMS claim?" The owner answered **"Ratify both. I will turn /swapfile off later. Make a runtime checker that warns the user regarding /swapfile and any other system settings that may compromise confidentiality that the UPMS have no authority over."** (6 November 2026). Before answering, the owner was told: that the narrower claim means no decrypted copy is used more than 60 s after a KMS revocation, while a response already assembled from a copy before its deadline may still be sent; that Codex is the same, non-blind reviewer; and that no case has run.

## 1. Ratified texts

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_16.md` | `6ebdd77da40fe86798b102114fa9b7851bc762c46cc5becffb329d75a02fb9f1` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.12 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_14.md` | `39286bae2d6258ce589f24a48a86164c45823d075a5aafdac909dd12a4459974` | Accepted executable evidence specification for Slice 1a-core, replacing evidence 1.9 |

They are ratified **as a pair**: D4 0.16's "Bound with" line names evidence 1.13, which 1.14 replaces by four test-design edits reviewed in package 1.16; the evidence for D4 0.16 is 1.14. Their status lines predate this record and the texts are not edited. **The narrower KMS claim is accepted** (D4 0.16 §9.6, reading R-14): after a revocation no decrypted copy is used more than 60 s later, and no deadline is claimed for sending responses already assembled.

## 2. Evidence the owner relied on

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_Gate0_Specification_1_16_Independent_Review.md` | `24baa152158a1a3cc76ee6f0e28557c2aa5987fa47a15b6ed6e960f05daa72d6` | Codex: PASS for evidence 1.14; D4 0.16 PASS retained |
| `workplans/active/UPMS_Gate0_Specification_1_15_Independent_Review.md` | `d28d19934bf42ba3bd218e0fdb04ae76a95ce17e6aedcea7d29e17f7bcd42604` | Codex: PASS for D4 0.16; the narrower claim "honest and sufficient" for core §14.2 |
| `workplans/active/UPMS_Gate0_Specification_1_12_Independent_Review.md` to `_1_14_` | `c616a62d…acd4`, `ffc9156c…2187`, `dedebe23…24bd` | Codex: NO-PASS for the intermediate revisions, findings repaired in the successors |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_13_Change_History.md` to `_0_16_` | `e399e050…ef5`, `ad00eb99…eedd`, `cbd09121…b330`, `dd6ed8d3…32f4` | D4 edits 0.12 → 0.16, reconstructed byte for byte by Codex |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_10_Change_History.md` to `_1_14_` | `9109ed5a…f5`, `ad4e2ebb…caab`, `3d2eb5eb…b611d12`, `e789cc68…b570`, `9889dd0c…4538` | Evidence edits 1.9 → 1.14, likewise |
| `workplans/active/UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md` | `b329b9949a02132220cf81e8bec82bfd49e50b8f14968684ec2b2c2484527e14` | D-143, which these texts realize |

## 3. Decision D-144

| ID | Decision |
| --- | --- |
| **D-144** | **A host confidentiality check.** UPMS checks, and warns the owner about, host settings outside its authority that can expose what it protects: unencrypted swap (the host's `/swapfile` among them), hibernation images, crash-dump capture, process-memory inspection by other processes of the same user, the data directory on a network or cloud-synchronized file system, and plaintext copies kept by external clients such as the agent runtime's own session records. It reports; it never changes a host setting and never blocks UPMS on a host setting the owner may accept (D-143's scope principle). The owner will turn `/swapfile` off later. The author specifies the check in a D4 revision for review and builds it as a standalone tool now. |

## 4. What this does not decide

Gate 0 is not passed: the profile awaits the second machine and OpenBao, and probes P-2, P-3, P-8 and P-10. Owner decisions D-1 to D-143 stand.
