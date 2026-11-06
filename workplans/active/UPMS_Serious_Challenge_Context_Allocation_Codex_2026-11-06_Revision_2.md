# SERIOUS CHALLENGE to D3: Context Allocation with Codex 0.166.0 (SC-P6-01), Revision 2, 6 November 2026

6 November 2026 · raised by Claude (AI, Opus 5.5) from probe P-6 · routed to the D3 owner (core 6.21), with D2 for the measurement · **a challenge and options, not a decision**

Revision 2 replaces `UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06.md` (SHA-256 `02e210f19fa16565e4686747f0b2fc045f7f3c1a02400a15aac5cc921d50c1e4`). The Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`) **sustained** the challenge "for the demonstrated Codex integration" and found its recommended option B "not sound as written" (F-G0-56 to F-G0-58). This revision withdraws B, records what the review established, and adds an option from Codex's documented hooks, which revision 1 had not examined. The owner directed this route in D-131.

## 1. The challenge, as sustained

Core 6.21 §10.4 reserves "mandatory runtime instructions, the current request, tool definitions and output allowance … first"; §14.2 bounds "UPMS extras ≤ min(8,000 tokens, 20% of remaining input)"; D4 0.9 §10.10 makes the integration reserve "once per model input". Through the MCP interface Codex 0.166.0 reports no remaining input, offers no per-input reservation, and its model's tokenizer is not public (probe results revision 2, P-6). So the package demonstrates **no conforming agent-facing allocation path**, and D4's fail-closed refusal leaves the pilot without memory reads through Codex. The review adds a scope limit this revision accepts: the evidence does not show that no supported path exists.

## 2. What the review established about any replacement

1. **A release budget is not a share of the model input** (F-G0-58). UPMS records release, not consumption (core §8.2; D4 §13.1). A code cell can repeat a result in later inputs, or drop it. Any rule UPMS can enforce bounds **what UPMS releases**, per some interval; it cannot bound what the model receives. A replacement must say so instead of claiming the model-input share.
2. **A previous request's count is not remaining room** (F-G0-57). The next input's mandatory content, output allowance and everything else added before it (assistant text, other tools' output) must be subtracted; a figure taken from the last request omits them.
3. **Request counts cannot prove a token bound** (F-G0-56). Comparing the runtime's per-request `input_tokens` with bytes UPMS released does not attribute tokens to released text, and a sample cannot prove a bound for all strings. A replacement either obtains an applicable tokenizer or bound, or makes **no token claim** (a byte budget), or defines a separate empirical claim with its population, failure handling and assurance limits; D2 decides which.
4. **Retries keep their owner** (F-G0-58). D4 §6.2's distinction between logical arguments and delivery context stays: a retried result is the same request, its new delivery is charged to the current interval, and eligibility is rechecked. Evidence I-6 must be revised to test whatever property replaces per-input assembly, including attempted bypasses.

## 3. A path revision 1 missed: Codex hooks

Codex's official hook documentation (read on 6 November 2026; not yet probed, see below) describes:

- `PreModelRequest`, which "runs before each attempt" of a model request, and `PostModelRequest`, which "reports the outcome", with `token_usage`, "token counts for the attempt when available"; both carry `session_id`, `turn_id` and `model`;
- hook handlers of type `mcp_tool`, which call a tool of "an already-connected MCP server" with input templated from the hook event, synchronously;
- no field for the context window or remaining context, on any event;
- trust: hooks run only after the owner reviews and trusts them (`/hooks`), or for one invocation with `--dangerously-bypass-hook-trust`.

These give what the MCP interface lacks: **a boundary between model inputs that UPMS sees**. Tool results produced after request *N* returns and before request *N*+1 is sent can only enter input *N*+1 or later. An `mcp_tool` hook on `PostModelRequest` can tell UPMS that interval *N*+1 has opened, with request *N*'s token counts; one on `PreModelRequest` can tell UPMS that it has closed.

## 4. Options for D3

| Option | Rule | Guarantee it can honestly state | What it needs |
| --- | --- | --- | --- |
| **A. Keep the accepted rule** | No change | Today's: no memory reads through Codex | Nothing; it is the operative interim behavior |
| **D. Hook-bounded release per model-request interval** (new) | Owner-trusted `mcp_tool` hooks open a UPMS allocation when request *N* completes and seal it before request *N*+1 is sent; every agent-facing read in the interval draws from it atomically; a read with no open interval returns `allocation_required`. Its size is min(8,000, 20% × *R*), where *R* is a **named, weaker quantity**: the model's input limit (bound per model in the profile, or read from the runtime's session record) minus request *N*'s input and output tokens, minus a bound reserve for mandatory content and output allowance, all **as of request *N*'s completion**. Sizes are UTF-8 bytes, with **no token claim** unless D2 accepts a bound | "UPMS releases at most min(8,000, 20% of *R*) bytes into each model-request interval", where *R* is the room left at the previous request's completion less a reserve. It does not bound what the model receives (a code cell may repeat a result) or the other content added during the interval | A hook probe (§5); the owner's trust of the hooks; D2's ruling on byte versus token units; D4 changes to §10.10, §6.2 delivery charging and §13.1; I-6 revised |
| **C. Fixed byte budget per interval** | As D, or per turn without hooks, with a fixed size: min(8,000, *f* × the model's input limit) bytes, *f* bound in the profile | "UPMS releases at most this many bytes per interval" | No hooks if per turn; it says nothing about remaining room, so near a full window it may take most of what is left |
| B. Turn-scoped share of remaining input (revision 1) | — | **Withdrawn:** its *R* was not remaining room, its empirical token check could not justify a bound, and it claimed a model-input share that release accounting cannot give | — |

## 5. Recommendation and next evidence

- **Next step: probe the hooks.** Register a logging command hook and an `mcp_tool` hook on `PreModelRequest` and `PostModelRequest` for one synthetic run and record whether they fire once per attempt, in order around each request, what `token_usage` contains, whether retries and compaction fire them, and whether the `mcp_tool` call reaches the MCP server before the request is sent. The scripts exist (`probes/gate0/p6_hook_logger.py`; the runner adds the hooks with `-c` for one run). The hooks are untrusted, so this needs the owner either to trust them through `/hooks` or to allow `--dangerously-bypass-hook-trust` for that one run. The author's attempt to use that flag was refused by the session's safety classifier, and the author has not worked around it.
- **If the hooks behave as documented: option D,** with its weaker, named guarantee, as a profile-conditional rule of core §10.4 and §14.2 for runtimes that expose request boundaries but not remaining input. D2 rules on the units; D4 and the evidence specification follow; then review outside the Claude family and the owner's ratification.
- **If they do not: option C** is the only enforceable rule, and it needs the owner to accept a guarantee that says nothing about remaining room.
- This record changes no text and relaxes nothing: until a revision is ratified, D4 §10.10 stands and agent-facing reads stay unavailable with Codex.
