# SERIOUS CHALLENGE to D3: Context Allocation Cannot Be Realized with Codex 0.166.0 (SC-P6-01), 6 November 2026

6 November 2026 · raised by Claude (AI, Opus 5.5) from probe P-6 · routed to the D3 owner (core 6.21), with D2 for the measurement · **a challenge and a proposal, not a decision**

**Directed by the owner.** D-131 (`UPMS_Owner_Decisions_Gate0_2026-11-06.md`): if P-6 shows that Codex cannot report remaining input or reserve one allocation per model input, "the author asks D3 (with D2) for a different context rule under the memory-service profile rather than accepting that every agent-facing read is unavailable." P-6 showed both (`UPMS_Gate0_Probe_Results_2026-11-06.md` §2).

## 1. The accepted rule and why it cannot be met

Core 6.21 §10.4: "Assembly uses the actual model tokenizer and input limit and accounts for non-text and tool-schema costs. Mandatory runtime instructions, the current request, tool definitions and output allowance are reserved first; … retrieval fills the rest." Core 6.21 §14.2, "Context allocation": "Mandatory content and output first; UPMS extras ≤ min(8,000 tokens, 20% of remaining input)". The D4 specification 0.9 §10.10 realizes this with `reserve_context{remaining_input_tokens}` called by the integration once per model input.

The rule presumes that someone on the UPMS side **assembles** the model input, or is told what remains. Under the bound integration (core §14.1: Codex with UPMS as an MCP server) neither holds:

| Observation (P-6, Codex 0.166.0) | Consequence |
| --- | --- |
| Codex sends no remaining-input figure; `_meta` carries session, thread, window, turn, item and call identities and turn settings only | `reserve_context` cannot be called with `remaining_input_tokens`; every agent-facing read returns `capacity_unknown` |
| Codex offers no hook to reserve before a model input is assembled; the agent calls tools from a code cell, three sequential reads in one model output | "One allocation per model input" cannot be honored by the integration; UPMS cannot observe the assembly (D4 §10.10 already says so) |
| The bound model's tokenizer is not public; "actual model tokenizer" is unavailable | Sizes can only be bounded, by UTF-8 bytes, whose premise (every token covers at least one byte) cannot be documented for this model |

**Consequence under the accepted texts:** UPMS can serve no memory content to Codex. Slice 1a-core's recall, continuity and coordination cases through Codex (core §16) cannot run. This is not a defect of the D4 specification, which follows the core; it is a premise of D3 that the bound runtime does not satisfy.

## 2. What the runtime does provide

- On every tool call, `_meta.sessionId`, `threadId`, `windowId` and `x-codex-turn-metadata.turn_id`, from the Codex process over the server's private stdio pipe.
- In Codex's local session record for that session: `model_context_window` and, for every model request, `input_tokens` (and cached and output tokens), written as the turn proceeds (P-5).
- Codex compacts its own context when the window fills (15 `compacted` records were seen in P-5), so overflow of the model input is Codex's to manage; what UPMS controls is **its own share**.

## 3. Options for D3

| Option | Rule | What it keeps | What it gives up |
| --- | --- | --- | --- |
| **A. Accept unavailability** | No change; agent-facing reads unavailable with Codex | The accepted text | Every agent-facing read in the pilot; the owner declined this (D-131) |
| **B. Turn-scoped allocation enforced by UPMS** (author's recommendation) | For a runtime that reports neither remaining input nor per-input reservation, the UPMS integration itself opens **one allocation per runtime turn** (keyed by the turn identity the runtime sends) at that turn's first agent-facing read. Its size is min(8,000 tokens, 20% of *R*), where *R* = the model's input limit minus the input tokens of the session's latest model request, both read from the runtime's own session record; if that record is unreadable or older than the turn, the read returns `capacity_unknown`. Every agent-facing read in the turn draws from it atomically. Sizes are measured in UTF-8 bytes, treated as an upper bound on tokens; qualification checks the bound empirically from the per-request `input_tokens` the runtime records against the bytes UPMS released | The 20%-of-remaining share, evaluated once per turn; no read without a measured remaining input; enforcement on the UPMS side instead of trust in the integration | Exactness per model input: within a turn, later model inputs have less remaining room than at the turn's first read, so UPMS's share of each later input can exceed 20%, though the turn's total stays within 20% of what remained when it began. Earlier turns' extras are already counted in *R*. It also needs read access to the runtime's session records, the same access as the session-log capture adapter (D-129) |
| **C. Fixed per-turn budget** | Per turn, min(8,000 tokens, *f* × the model's input limit), with *f* bound in the profile, measured in UTF-8 bytes; no remaining-input input | Simplicity; no dependence on the runtime's records | Any relation to remaining room: near a full window, UPMS can take a large share of what is left until the runtime compacts |

## 4. The author's recommendation

**Option B**, as a profile-conditional rule of core §10.4 and §14.2 for runtimes that do not report remaining input. Option C is not recommended even as a fallback, because it can take most of a nearly full window. B keeps the accepted intent (UPMS takes a bounded share of what is left, measured, never assumed) and moves enforcement to the side that can enforce it. Its one weakening, a per-turn rather than per-input share, is stated, bounded and measurable. The tokenizer question needs D2: whether a bound checked empirically in qualification, against the runtime's own token counts, may stand in for the documented byte-level premise that D4 §10.10 now requires.

## 5. Routing and what this does not do

- **Owner of the fix:** D3 (core 6.21 §10.4 and §14.2), with D2 on the measurement. A revision needs review outside the Claude family and the owner's ratification; the D4 specification §10.10 and the evidence cases built on it (I-6) follow it.
- **Open evidence the revision needs:** whether `windowId` changes on compaction and whether the agent's code can set `_meta` (P-4 residuals); whether the session record is written before the next model request of the turn, so that *R* is fresh.
- This record changes no text, accepts nothing and does not relax D4 §10.10, under which agent-facing reads stay unavailable with Codex until a revision is ratified.
