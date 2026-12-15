# UPMS 16c recovery image 0.3 review disposition

14 December 2026 · Codex (OpenAI, AI) · SSDP 7.2.1

**Recommend owner ratification of exact D3 proposal 0.3.** Claude Opus 5.5 gave the exact candidate a PASS for presentation to the owner. The owner authorized the design work and cross-family review. Ratification and admitting a working upgrade profile remain distinct decisions. The present 0.13 upgrade path continues to refuse pending migrations before any write.

## Bound inputs

| Artifact | SHA-256 |
|---|---|
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md`, frozen at `222fe8f` | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| `UPMS_Increment_16c_Recovery_Image_D3_0_3_Claude_Opus_5_5_Review.md`, verbatim result | `92717216ee96513a5a579220f642fadb9224f3ef203b782a0e9d8600146891c2` |
| Tool-free delta packet, local `.dev/runs/claude-16cm21/bundle.md` | `403ed586bbaed8de206334837058eb204829833dd710df638300b65e025dcba4` |
| `UPMS_Increment_16c_Recovery_Image_D3_0_2_Claude_Opus_5_5_Review.md` | `8c8bdc52e20740833ad7e7d307721bc7f8a9edc6012af5738f2c9fa638409989` |
| Local logical-cut fixture log, `.dev/wip/i16c/recovery-image-d3/logical-cut.log` | `254a102db20fd3968de27885632a8df6a5a253a342d12c268fddc64d685c22a9` |

The baseline is accepted-current D-208 core 6.34 and D4 0.77, with 0.13 as the unratified migration contract. The Claude CLI reported only `claude-opus-5-5` for the review. The reviewed candidate's bytes were compared to the Git blob and bound packet. Claude reviewed a focused delta against its prior review. It executed no tests, had no repository tools and did not independently recompute the hashes. Different model families provide independent review under the project rule while still relying on the same supplied evidence.

## Findings and interpretation for ratification

R2-01 and R2-02 are closed at design level. The corrected private allocation inherits existing live storage protection and host-managed unlock. The image and non-serving scratch use separate encryption. Database format exclusions, payload selection and verification of erasure in the original log are distinct requirements. R2-03 through R2-08 introduced no contradiction that weakens safety in the reviewed delta.

Record these interpretations with the exact-candidate ratification. They resolve the review's two fail-closed readings without editing the frozen text.

- **N3-01.** The plaintext exception applies to allocations created by the attempt. The original and any retained original keep their existing at-rest protection and remain under the applicable custody and accounting. A new corrected allocation can persist plaintext only when this protection already permits it.
- **N3-02.** External custody registration and decisions never advance the captured canonical or log cut. After a successful migration or corrected recovery, the authorized terminal accounting mirror is a new publication record made under the fence. It preserves the historical cut. No-write abandonment uses the read-only projection and makes no canonical write.

Owner ratification covers a supervised same-host, archives-only attempt with a verified ordinary archive and separate failed-source forensic guard. The owner supplies the archive recovery key on the trusted host for verification and recovery. It can read ordinary archives protected by the same key during that session. The service can stay fenced while copy custody is uncertain. A retained original prevents another in-place replacement until qualified retirement is separately authorized. After image retirement, the ordinary archive is the fallback for a later failure. Until a new verified ordinary archive covers the new state, ordinary restore may deliver receipt-level recovery for protected results that the attempted upgrade image had preserved fully. Include prompt ordinary archive verification in the D4 operator procedure.

## D4 and increment gates

- **N3-03.** Check for a pending payload or log purge before freezing, and recheck under the writer fence before admitting an image. Waiting or remediation uses the ordinary authorized procedure before a new attempt. Unexpected payload purge work in recovery is a capture/admission inconsistency and fails closed. The bounded qualified tombstone purge in 0.3 cannot repair an inconsistent capture.
- **N3-04.** Measure terminal-decision-to-row coverage for the intended pilot. A required absent row refuses before first write. A profile that admits no real pilot workload remains unavailable. No historical row recreation is authorized by the proposal.
- Qualify the complete schema and role reconstruction, signed and encrypted custody, original-log proof, forensic read and guard, stage protection and unlock parity, corrected build and exchange, retirement, credential activation and fault recovery. Complete MIG-6, the applicable campaigns, the S-9 write tap and assembly before 16c acceptance.

The logical fixture reproduced the original cut and time, all 72 non-system base table digests, one identity sequence, ten complete result reads, four decrypted payloads and twelve original authenticated frames in a fresh PostgreSQL cluster. It excluded owners and ACLs, used a synthetic payload tree and did not exercise production selection, erasure, encryption custody, credential activation or failure and restart. This is evidence of representability for one fixture. It leaves the production profile unqualified. The source and test trees have no changes in this design series.
