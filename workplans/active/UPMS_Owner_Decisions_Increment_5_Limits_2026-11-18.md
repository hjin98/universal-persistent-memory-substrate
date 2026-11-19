# UPMS Owner Decisions on Increment 5's Claim Limits, 18 November 2026 (D-168 to D-172)

18 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**These are owner decisions.** They answer the five questions Claude put to the owner in the session on 18 November 2026, after Astra's closure check (`UPMS_Slice_1a_Core_Increment_5_Ninth_Repairs_Astra_Closure_Check.md`, SHA-256 `c5c102509a6674a0155c23bcad33b1485f9fb7213eddb88a447c12afd4a68097`) confirmed that Astra's PASS for increment 5 within its stated scope stands. Each question stated what the code does and recommended an answer. The readings cited are those of `src/upms/README.md` at commit `3d74ec5`.

## 1. What the owner said

> "Yes, as recommended"

## 2. Decisions

| ID | Question (reading) | Decision |
| --- | --- | --- |
| **D-168** | Disk reserve (I-31): the run checks that the observed free space and the allocation keep the reserve, but it does not hold that space. | **Accepted for the pilot** (one host, one writer): the reserve is observed, not reserved. An enforced budget is required only if a later need appears. |
| **D-169** | The 2 h bound of a build (I-20): it is checked at the build's boundaries, not inside a blocking step, so one long step can run past it. | **Accepted** as stated in I-20. |
| **D-170** | One remote target per provider type (I-33): a second target of the same provider type is refused while the first may hold copies. | **Accepted for the pilot**, which has one Google Drive target (D-166). |
| **D-171** | Profile 0.55 §3.5's exclusive folder (I-21): the target folder holds only this instance's archive names, and the writer applies the same rule to local target folders. | **Ratified as a binding of the pilot**, for remote and local target folders alike. Profile 0.55 states it for remote folders only; the next profile revision states it for both and cites D-171. |
| **D-172** | Claim limits I-36, I-37 and I-38. **I-36:** writers of one tenant on one host, and transfers that outlive a killed writer. **I-37:** a provider backend is taken to be off the machine, and a repoint between runs to another provider account, folder or local directory is not detected. **I-38:** credentials rclone refreshes during a run go to the run's copy, which assumes the provider does not replace its refresh token on use (not probed); the configuration's directory being private is a deployment precondition, not checked; removal of the run's copy is attempted, not assured, and a persistent failure leaves a private copy holding credentials. | **Accepted as claim limits of the pilot**, with Google Drive's refresh-token behaviour to be tested later. Until it is, the assumption in I-38 stays unprobed. |

## 3. What this means

- **Not decided here:** owner acceptance of increment 5's implementation, Gate 0, deployment, and the rest of profile 0.55. Astra's PASS is a review result, not acceptance.
- **Still open,** as the reviews state: no process-kill or power-loss tests, P-14 exercised direct uploads only, record-for-record restore equality, completeness to the live cut, BK-8's whole-instance scan and its configuration authorization (I-27), P-1 for schema version 2, rows whose ownership is unproven needing a reconciliation path, and `r5_11` killed only incidentally.
- **Follow-up:** a probe of Google Drive's refresh-token behaviour under the per-run copy (D-172), before deployment qualification relies on I-38.
- **The profile is unchanged.** The next profile revision records D-168 to D-172.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-167.
