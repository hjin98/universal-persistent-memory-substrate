# Gate B allocation amendment: review convergence and the owner's choice

16 December 2026 · Claude (Anthropic, AI, Opus 5.5) · SSDP 7.2.1 · Proposed; the choice below belongs to the owner.

## Where four rounds stand

| Round | Author → reviewer | Verdict | Closed | Opened or carried |
|---|---|---|---|---|
| 0.16 | Claude → Sol | NO-PASS | — | SC on scratch-key retirement; Highs on identity, protection, scratch, capacity, enrollment |
| 0.17 | Claude → Sol | NO-PASS | retirement order | SC on trust scope and recovery-key persistence; erase proof |
| 0.18 | Claude → Sol | NO-PASS | erase problem (ephemeral keys), trust scope, recovery key | SC on restart resolution and first enrollment; prefixes, handoff, host interval, nonce |
| 0.19 | Claude → Sol | NO-PASS | restart resolution (SC1), first enrollment (SC2), retirement handoff (G4) | SC on an accidental container restore with matching records; prefix tables; nonce replay during registration; process-level dump protection |

Reviews: `UPMS_Migration_Contract_0_1{6,7,8,9}_Gate_B_Sol_Review_2026-12-16.md`. Each round closes the previous blockers and finds finer interleavings. Two of the remaining four are not prose problems:

1. **Durable prefixes (G6).** Hand-written tables of crash states keep missing combinations (rescission after rescission, release with partial fences, retirement before the request is published, pending first enrollment). This is a state-space enumeration problem; prose is the wrong tool.
2. **Accidental restore of only the instance container after release (SC).** With the ledger and manifest untouched and no freshness witness that advances with ordinary writes, a restored container matches every record. Detecting it needs either a freshness fact outside the container that ordinary service advances (a change to ordinary service, beyond Gate B), or a rule that restores go only through the owner's tool, which records them and forces a hold — which narrows the fault model and so needs the owner's D3 interpretation.

The other two (nonce replay onto a recreated directory while registering; dump protection at every secret-bearing process, including the privileged scratch open and post-`exec` children) are bounded text repairs.

## Options

- **A. Model, narrow, then implement (recommended).** Replace the prose prefix tables with an executable state model of the ledger, authority, journal, manifest and request records, and an exhaustive crash-prefix test over it (every durable step, a crash at each, and crashes during reconciliation); 0.20 requires that every reachable state is held or has a defined continuation, as the model enumerates. Codex builds the model and its tests as the first Gate B code, together with the owner-free pieces the reviews already treat as implementation work (allocation identity `aid-1`, the device and mount chain, host-policy sampling, capacity accounting, readiness checks) and their refusal witnesses. The owner decides the restore question (OD-4). Sol reviews 0.20 with the model.
- **B. Ratify 0.19 now with the open items recorded,** and let implementation and its review settle them. Fastest, but the owner would ratify text a cross-family reviewer rejects.
- **C. Keep revising the prose.** Likely more rounds of the same kind.

## OD-4 (owner, D3 interpretation)

Restoring a container or replacing its backing file is supported only through the owner's provisioning tool, which records the restore in the manifest and forces a durable hold until the owner establishes provenance; a restore done any other way is excluded from detection, like deliberate root fabrication. The alternative — a freshness witness advanced by ordinary service — is a change to ordinary service and would be routed to D3.
