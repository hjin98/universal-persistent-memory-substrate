# UPMS 16c staged capture second repairs: disposition of the Claude review

16 December 2026 · Claude (Anthropic, AI, Opus 5.5), integrating under D-147 · SSDP 7.2.1.

The tool-free Claude Opus 5.5 review of Codex's second repair (`b5406ea`, reviewed as the uncommitted delta over `bb6c9f9`; packet `.dev/runs/claude-16cm32/bundle.md`, SHA-256 `ec17b8885b8a8c60f08e495a8c2a5ae08a00436b77b1edc179692220d344eb97`, checked before the run) gave **PASS for the narrowed staged claim, now including C5's file-settings statement**. No High; S1 to S4 resolved, S5 resolved for the named classes. Review verbatim: `UPMS_Increment_16c_Capture_Second_Repairs_Claude_Opus_5_5_Review_2026-12-16.md`, SHA-256 `84328ab4369e548d239d085d4005b9cf4d1cf1295fe270647321ea5642ac93c0`. Claude's own re-run of the image suite at the committed tree: 36 OK in 137.3 s.

This closes the review loop on the staged capture. The PASS is a staged-only verdict: it authorizes no attempt, gate, allocation, migration or exchange, and accepts no increment.

## Remaining Lows (routine under D-147): carried into the next implementation round

| Finding | Decision |
|---|---|
| **N1** source network, auth and path file values now required on the anchor and stage | Before import, refuse a stage whose effective `listen_addresses` is not empty or qualified loopback, with a negative; state in the claim and in the D4 operator procedure that anchor and stage must override network, auth and path parameters on their own command lines. |
| **N2** anchor may share the source's system identifier | Refuse it in `capture_prepared` and `verify_prepared`, with a negative. C1 stays a caller obligation. |
| **N3** anchor/stage parser branch untested; locality obligation | Positive restart-pending test (`max_connections = 101`); add the locality obligation to the claim. |
| **N4** forged-locator test confounded by row shape | Change only `locator.path` on the real row; same for the target-ID negative. |
| **N5** parser-discrimination limits | Precise mutants for the old `WHERE applied` filter and the context and message clauses; record the rest (parse scope only, mixed-case names, `lc_messages` outside a transaction) as Gate A limits. Event-trigger positive control. |

These go into the next Codex round together with the first owner-free Gate B step (allocation probe, durable enrollment record and its refusal witnesses; `.dev/wip/i16c/gateb-research-2026-12-16.md`). A fresh cross-family review covers that round.
