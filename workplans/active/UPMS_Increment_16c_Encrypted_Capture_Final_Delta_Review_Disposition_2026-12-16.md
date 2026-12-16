# UPMS 16c staged capture: disposition of the final delta review

16 December 2026 · Claude (Anthropic, AI, Opus 5.5), integrating under the owner's delegation of routine technical decisions (D-147) and the hand-off of 16 December · SSDP 7.2.1.

The tool-free Claude Opus 5.5 review of the Codex-written delta `3b45d80` → `1da942f` gave a **PASS for a narrowed staged claim** and **NO-PASS for two statements as worded** (C1, C2). It found no new High. The review is cross-family: Codex wrote the code, and the reviewer saw only the packet.

| Input or result | SHA-256 |
|---|---|
| Packet `.dev/runs/claude-16cm30/bundle.md` (checked before the run) | `ece631cf8481734bd43ee9f3f8c90e3fabae7ab34390cee0d84628913e576aac` |
| CLI result `.dev/runs/claude-16cm30/attempt-0048.json` | see the run directory |
| `UPMS_Increment_16c_Encrypted_Capture_Claude_Opus_5_5_Final_Delta_Review_2026-12-16.md`, verbatim | `38f58fe352ff8ffe6eef3edc596977ed85450c1b04f6b09e5c033355426e562d` |

**Run:** `claude -p --model claude-opus-5-5 --effort high --tools "" --strict-mcp-config --no-session-persistence --output-format json`, from an empty temporary directory so that no project instructions or memory reached the reviewer. One turn, no tool calls. `modelUsage` lists `claude-opus-5-5` and also `claude-haiku-5-5`; the second is the CLI's own auxiliary call, not the review.

## Decisions (proposed by the integrator; routine under D-147)

| Finding | Decision |
|---|---|
| **C1** role/database reference has no independent derivation | **Narrow now, repair in Gate A.** Until repaired, the claim reads: "detects drift between the source and a caller-supplied anchor cluster; the anchor's DDL provenance and its global role state are caller obligations." Gate A owes a code-held reference: the anchor built by `capture_prepared` itself from manifest-pinned migrations, and a pinned role/database projection of the qualified schema-44 provisioning. |
| **C2** `FileBinding` binds the validated path, not the inventoried archive | **Repair.** The selected archive must be the inventoried one under the configured archive location, checked by identity, or its path built from the configuration. Add the foreign-directory negative. |
| **C3** object ownership and privileges | **Settle and test.** Show whether `_catalog_digest` covers ACLs and owners; add pre-archive negatives for a `GRANT`, an owner change or default privileges, and an object outside `canonical` (event trigger or another schema). Narrow the claim if any is not covered. |
| **C4** re-proofs without discriminating evidence | **Add.** Negatives for archive mutation after launch and after capture, and stage role drift during load; pin the pre-launch re-proof; counterfactuals removing the N1 check, each `require_current` call and the marker names. |
| **C5** sibling channels | **Add or exclude explicitly.** Password presence and file-sourced settings are cheap to observe and are added; `pg_hba.conf`, shared comments and labels, and tablespaces are listed as excluded. |
| **C6, C7** Lows | Fix where cheap (the destroyed-key positive control, the `lifecycle_stage` negative); record the rest as limits. |
| Correction to the prior review (N2) | Accepted: the pre-archive test documents behaviour that existed at `3b45d80`. |

The repairs go in new commits over `1da942f`; this record and the review stay unchanged. The repaired delta goes to a new tool-free Claude review, since Codex writes it.
