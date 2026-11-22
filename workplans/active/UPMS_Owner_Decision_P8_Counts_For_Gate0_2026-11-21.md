# UPMS Owner Decision D-175: The Library-Level P-8 Run Counts for Gate 0, 21 November 2026

21 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**This is an owner decision.** It answers the question Claude put to the owner on 21 November 2026, after the P-8 run: does this library-level P-8 run count as P-8's evidence for Gate 0?

The run:
- **Record:** `workplans/active/UPMS_Gate0_Probe_P8_KMS_2026-11-21.md`, SHA-256 `726524944f334d8242f16c645cfee32b4bf12f79b918aaa7b319198727f73888`.
- **Result:** `probes/gate0/results/p8.json`, SHA-256 `971c11d3d3ef8dc7bf447eaa1e3d1d60b4e2e67f4bde81819d0196731edb60a0`.
- **Outcome:** passed at library level under the ratified profile 0.60 §6, all 13 checks, within the limits saved with the result. It ran on the bound key store of archive mode (`LocalKeyStore`, not a qualifying KMS) and on increment 7 at commit `5182a48`, with an rclone `local` stand-in for Google Drive. There was no daemon, socket or front end.

## 1. What the owner said

> "Yes, it counts"

## 2. Decision

| ID | Decision |
| --- | --- |
| **D-175** | **The P-8 run of 21 November 2026 counts as P-8's evidence for Gate 0, at library level.** Gate 0 does not require P-8 to be repeated through a daemon, socket or front end, or against Google Drive itself. The limits of the run's record (its §4) stay attached to this evidence. In particular, "none is missing from the search" excludes the 420 provider-held remote copies, which were listed but could not be searched. |

**Not decided here:**
- **Gate 0 passage.** Core 6.29 §16 also requires evidence of MCP principal, session and capture-path feasibility for the bound Codex build. Profile 0.60 §6 records that evidence as incomplete: P-4 and P-5 are supported only in part, and SC-P6-01's operational evidence is still to run. Passing Gate 0 remains the owner's decision.
- **F-I7-02 (medium).** No exit from `provider_held` is implemented, so key versions held in remote archives stay deferred. The choice between retention-policy expiry and owner attestation, and whether to establish a Google Drive retention bound, stay open.
- **Other open findings.** These include F-I7-01 (low; multi-tenant archives carry one tenant's keys), F-P13S1-RUN-01 and F-D451-01. D-175 neither closes nor accepts them.
- **P-13 applicability.** Increment 7 changed the archive writer (staging records) and the schema (migration `0005_scope_keys.sql`) after the P-13 run that D-174 counts (commit `f6de58c`). D-174's revisit condition names a change to §14 that invalidates the code that run exercised. Whether these changes trigger it is not decided here. The P-13 probe tests (6 OK) were rerun after the change.
- **Acceptance.** D-175 accepts no implementation and authorizes no deployment.

## 3. What this means

- For Gate 0, P-8 (D-175) and P-13 (D-174) are met at library level, and P-14 and P-15 have run and passed. What Gate 0 still requires is listed under "Not decided here".
- **Revisit:** if a ratified revision changes P-8's oracle, the bound key store changes (for example to OpenBao with the replica), or a change to §15 or §5.2 invalidates the code this run exercised (commit `5182a48`).
- **Unchanged:** every accepted text, and owner decisions D-1 to D-174.
