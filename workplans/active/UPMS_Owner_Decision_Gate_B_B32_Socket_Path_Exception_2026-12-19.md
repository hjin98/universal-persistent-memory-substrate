# UPMS Gate B: owner decision on the 0.42 §B3.2 socket-path challenge

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

## The challenge

GPT-6.2 Sol raised it while drafting the B-3 glue amendment r2. Its record is the stop report, uncommitted at the time of this decision:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r2_2026-12-19.md` | `b9703c0d2b7c9186bb3e051a39dce0551bff302cd767cbee7cd6d8953671e372` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (ratified 0.42) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

0.42 §B3.2, "Continuity before first access", says each child "receives only paths relative to pinned directories". E24 uses a private, file-backed Unix socket directory. The pinned PostgreSQL 16.15 client library treats a socket location as a Unix socket only when it is an absolute path (or an abstract name starting with `@`). A relative value is read as a host name. As written, the rule cannot be met with the pinned PostgreSQL.

## Decision

The owner's words, in reply to "Allow the narrow socket-path exception to 0.42 §B3.2?": **"Yes, allow it"**.

## The exception

This amends 0.42 §B3.2 only as stated here. Every other path a child receives stays relative to pinned directories.

1. **Scope.** Only the private Unix socket directory, or the socket path inside it, may be passed to a child as an absolute path. That covers the server's `unix_socket_directories` and each client's `host`. Nothing else may be absolute.
2. **Derivation.** The absolute path must be derived from the same verified, held pin of the allocation that contains the socket directory. It must not come from configuration text or the environment.
3. **Recheck.** The supervisor rechecks the pin's identity (device and mount ID) under its retained exclusion immediately before the child starts. A mismatch refuses before the child is created.
4. **Peer identity.** Every client connection binds the server's identity with libpq's `requirepeer`, naming the expected service account. A connection to a socket owned by any other account fails.
5. **No alternatives.** Abstract-namespace sockets and TCP ports are not allowed for E24.

## Effect

- The B-3 glue amendment r2 implements this exception, with tests for each of the five points, and binds it by hash.
- The exception becomes part of the ratified contract with the owner's ratification of B-3 r2 and B-0d r3.
- The next revision of the 0.42 text, or of the D4 witness table and R13, should carry this wording. Until then this record governs.
