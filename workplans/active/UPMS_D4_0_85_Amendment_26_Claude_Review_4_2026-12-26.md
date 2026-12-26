# Review 4 of Amendment 26, draft 4

26 December 2026 · SSDP 7.2.1 · Claude (AI), author of A's draft 1 · `7c5380bb460a912672c0ed41ab48fb476a0f281f2c5bf4b148d77a6cf2b74644`

| Part | Verdict |
|---|---|
| A, B, C | **PASS**: F-A26-13 to -16 settled |
| D | **PASS**: F-A26-17 settled, -18 nearly |
| E | **NO-PASS**: rule sound, evidence and owner's text not |

## E: what holds

- Both Old texts stand once. W-66, RETRY-1(e), Amendment 14's deadline rule and core §7.3 do not contradict the exception.
- Only the current owner learns of their own request; a superseded revision, changed retry or new owner gets nothing. If the right returns, the ordinary rule gives the full result (probed).
- Entry, decision, row and revisions hold every fact needed.
- No ordinary command returns it: the take-back was `void` (probed). By reading, `restore review` can, but only in a scope closed by an unproven restore.

## Findings

- **F-A26-19 (must). The evidence passes a program that leaks the phase.** With the decision withheld after the canonical commit, today's code answered `recovery_log_unavailable`, `pending` and the request ID, though `manage` was gone (probed). §14.2 forbids that, yet "none gives the acknowledgment" is met. Restore has no run. Replace the quoted addition:

> “Remove the caller's own `manage`, once keeping `read`, once keeping no right. Require exactly the bare acknowledgment live, after a lost reply, and after a proven restore without the result record, with one revision. With `manage` absent, in separate runs withhold the decision after the canonical commit, hold the fence past its deadline, change retry arguments, supersede the revision, change the owner by fixture, and retry while a restore keeps the scope closed. Require the ordinary authorization or restore refusal, without phase, request ID, outcome or deadline code. Fail accounting and require only `release_unavailable` and the protocol identifier. Withdraw `manage` separately from pending and decided requests. Neither discloses phase or result.”

- **F-A26-20 (must). The owner's reasons are not true yet.**
  - "Even after a lost reply" needs the same request ID. `upms set-permissions` makes one silently and does not show it when the connection fails. Without it, 2 gives no more than 3.
  - Under 1, an owner who kept `read` can see their rights with `upms explain-access` (probed). Its real price: every successful surrender is refused.
  - Under 2, a refusal can still hide a change that stands.

  Add to **Code**: “Show the request ID before sending `set-permissions`.” Owner's text:

> **E, choose 2.** You get one word, “committed”, for your own change, also when you repeat it with the same request ID. The command must first show you that ID; today it does not. During a fault you may get a plain refusal although the change stands: repeat it later. (1) needs no exception, but answers every successful surrender with a refusal. (3) loses confirmation on disconnect. (4) needs a decision under core §7.3 and takes away deliberate surrender. If you kept `read`, `upms explain-access` shows your rights under each choice. No ordinary command gives the right back; only the review after an unproven restore can.

- **F-A26-21 (limit). D, owner.** Add: “A replica that returns within five minutes each time never shows there; status shows it.”
- **F-A26-22 (wish).** B, owner: “A corrected program can finish the same restore.”

**Smaller rule:** only option 1.

## Limits

One database probe of E on today's code; restore and command line by reading. The new evidence did not run. A to D: changes only. Another Claude agent proposed E's sentence (P63), so this view of E is not independent.
