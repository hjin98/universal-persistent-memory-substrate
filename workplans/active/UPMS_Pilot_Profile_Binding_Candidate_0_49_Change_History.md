# UPMS Pilot Profile Binding, Change Map (Candidate 0.48 → 0.49)

15 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.49 repairs F-D442-09 of `UPMS_D4_0_42_Optional_Backup_Astra_Review.md`, and it names D4 0.43 and evidence 1.45. The repairs:
- the egress allowlist admits the chosen provider's endpoints through `upms-backup` only;
- §2's recovery row is stated per mode;
- §6 no longer says that P-8 needs the secondary node;
- P-13's 4 h restore time is marked as a proposed instance target;
- P-14 records visibility only, and a retention bound comes only from the provider's own account-applicable statement, otherwise staying `unknown`.

Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_48.md` | `6141a4de2f0e7aa8a31c896d368bc1f29af940e544117b3e3321c69299146312` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_49.md` | `59e0128af58cc21e209955d11c221e6f13952f6db81d9b98bf11633d87b7b947` |

## Edits

### 0.49.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.48
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.49
````

### 0.49.2 kind

Was:

````text
conditional on the owner's ratification of core 6.29 and annex 6.28. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_48_Change_History.md`.
````

Now:

````text
conditional on the owner's ratification of core 6.29 and annex 6.28; revision 0.49 names D4 0.43 and evidence 1.45 and repairs F-D442-09 of `UPMS_D4_0_42_Optional_Backup_Astra_Review.md`. Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_49_Change_History.md`.
````

### 0.49.3 companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_42.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_44.md`
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_43.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_45.md`
````

### 0.49.4 §2 recovery row

Was:

````text
| Recovery | Core §14.2 promises three things: no loss of acknowledged commits for **process** failure and for **single-node** failure, and a site-loss RPO of 15 minutes for the canonical store and 0 for the recovery log, with an RTO of 4 h. On a one-workstation instance, single-node failure loses the only copy, so the second promise needs a **secondary node** with synchronous copies (§3.5; D4 §14.3, reading R-10) | Core §12.4, §14.2, D-65, D-84 |
````

Now:

````text
| Recovery | Core 6.29 §14.2 states recovery by the protection statement (§12.7). Always: no loss of acknowledged commits for **process** failure. **With the online replica**: no loss for single-node failure; a site-loss RPO of 15 minutes for the canonical store and 0 for the recovery log; an RTO of 4 h. **With archives only**, the pilot's mode (§3.5): recovery from machine loss up to the newest verified off-machine archive. **With neither**: no recovery from machine loss. A one-workstation instance claims the replica rows only with a secondary node (§3.5; D4 §14.3, reading R-10) | Core 6.29 §12.4, §12.7, §14.2; D-163 |
````

### 0.49.5 §3.1 egress

Was:

````text
| Network exposure | No network listener. The core serves a Unix-domain socket readable only by the owner's operating-system account, under a short path (a socket path is limited to 107 bytes; for example `$XDG_RUNTIME_DIR/upms/`), and PostgreSQL listens on a socket only. The only outbound connections are to the secondary node (§3.5) and the KMS (§3.6). Every process runs with `ORT_DISABLE_TELEMETRY=1`, since ONNX Runtime otherwise connects to `mobile.events.data.microsoft.com` (P-7); a qualification case denies all other egress and fails on any attempt | Proposed |
````

Now:

````text
| Network exposure | No network listener. The core serves a Unix-domain socket readable only by the owner's operating-system account, under a short path (a socket path is limited to 107 bytes; for example `$XDG_RUNTIME_DIR/upms/`), and PostgreSQL listens on a socket only. The only outbound connections are: from `upms-backup` only, to the chosen cloud provider's API endpoints that rclone uses for the bound remote (named here once the owner chooses the provider, §3.5); and, only with the online replica, to the secondary node (§3.5) and the KMS (§3.6). Every process runs with `ORT_DISABLE_TELEMETRY=1`, since ONNX Runtime otherwise connects to `mobile.events.data.microsoft.com` (P-7); a qualification case denies all other egress and fails on any attempt | Proposed |
````

### 0.49.6 §3.5 retention row

Was:

````text
`unknown` until probe P-14 measures what the provider keeps after a hard-deleted replacement.
````

Now:

````text
`unknown`, unless the provider's own documentation states a retention bound that applies to the owner's account, and the owner confirms it applies. Probe P-14 records what remains visible after a hard-deleted replacement; it does not establish a bound.
````

### 0.49.7 §6 not run

Was:

````text
**Not run:** P-2, P-3, P-8 and P-10, which need the secondary node and the KMS made concrete (D-125, D-126).
````

Now:

````text
**Not run:** P-2, P-3 and P-10, which qualify the optional online replica (D-163) and need the secondary node; P-8, which can now run on the local key store (§3.6); and P-13 and P-14, which wait for the owner's provider choice and sign-in.
````

### 0.49.8 P-13 RTO

Was:

````text
Total restore time is within the 4 h RTO
````

Now:

````text
Total restore time is within 4 h, a **proposed instance target** for archive mode (core 6.29's 4 h RTO row is conditional on the online replica)
````

### 0.49.9 P-14 retention

Was:

````text
is recorded and becomes the target's retention statement (§3.5)
````

Now:

````text
is recorded as **observed visibility** only. It does not establish a retention bound or physical erasure; the target's statement stays `unknown` unless the provider states an account-applicable bound (§3.5)
````
