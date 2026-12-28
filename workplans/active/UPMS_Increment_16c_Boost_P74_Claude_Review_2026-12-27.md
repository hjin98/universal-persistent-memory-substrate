# UPMS increment 16c · P74 (Amendment 28 in code) · Claude review · 27 December 2026

**NO-PASS**, for one finding with a repair of about four lines. SSDP 7.2.1. Codex wrote the code; this review is cross-family. Subject: F157, `daemon.py`. `_accounted` as an attribute is left out as asked.

## Findings

**F-RP74-01 · Must · A database outage in the first reads of six owner changes leaves without its entry.** `daemon.py:963`. `set_permissions`, `set_scope_config`, `add_restriction_tag`, `set_session_grant`, `backup_config_set` and `restore_review` write the log. With the session of their first statement ended on the real server, each answered `payload_unavailable{database}` with 0 entries, also while the ledger was cut. `restore_resolve`, `delete_confirm` and `correct` there gave 1 entry, or `release_unavailable` alone. §13.1 exempts a direct refusal "unless §14.2 governs it"; §14.2 (A14) covers "requests of a log-writing kind, including before an entry"; §18 `database` (A26 C) says "§13.1 accounting". The code before P74 accounted for it, and the C-18-37 test in `test_p47`, now `…names_the_outage_without_an_entry`, was turned to require 0. Nothing is lost. Repair: name the six in the `outage` clause (`restore_review` with a `request_id`), and `deletion_outside_answer`, which I only read. Tried: the six then behave like `restore_resolve`. Restore the old test. An exemption needs the D4 owner.

**F-RP74-02 · Limit · `explain_access` still bypasses the wrapper.** `daemon.py:2068,2076`. A sizing exception other than the envelope limit escapes and `serve` closes the connection; `correct` and `deletion_status` answer `release_unavailable`. It is a read and the counter rarely fails. Repair: use `_acknowledge` and let `EnvelopeTooLarge` pass for this operation. No test covers it.

**F-RP74-03 · Limit · Wrong size in one entry.** `daemon.py:889` adds `copy` to a log-damage refusal of `restore_resolve` after its entry was sized: 18 tokens recorded, 22 sent (27 for a conflict). That is not the reply's `E_ref`, but it needs a damaged log and is older than P74. Repair: apply `log_refusal` before `_refusal` in `op_restore_resolve`.

**F-RP74-04 · Limit · An unknown operation or a malformed name from an agent session** gets `unsupported_in_slice` or `plan_invalid{frame}` without an entry (`daemon.py:947`). The shipped MCP adapter cannot send one. Repair: account for it under the fixed name `unknown`.

## Answers

**1. Points.** 1, 2, 6, 7: no code asked, none changed. 3: done, except F-RP74-01 to -04. 4: `migrate.py:168` admits 45 to 48. 5: `replica.py` `lacking` gives the order, the standby reason while final proof is missing, and no reason without a current observation. 8: `daemon.py:949–969` follows the text; its test needs sockets that my sandbox forbids. 9: the ten controls take no request ID, and the help names them.

**2. Operations** (all 54 outside the index worker, from `OPERATIONS`, with stubbed handlers: success, refusal, replica, log, outage, late; ledger up and cut).

| Group | Success | Refusal | Ledger cut |
| --- | --- | --- | --- |
| Agent session, any known operation | own entry or release record | 1 envelope entry | `release_unavailable` |
| Captured turn, attributed | 1 | 1 | `release_unavailable` |
| Owner, bare receipts, rescan, kit, question, views | 1 | none (exempt); late: 1 | success and late withheld |
| Owner, four logged controls | 1 | §14.2 codes 1, except F-RP74-01 | withheld |
| Owner, envelopes | 1 | 1; early admission: bare | withheld |
| Diagnostics, `ping`, `begin_send`, `end_send` | none | none | answered |

Where a handler accounts for itself I read it. Without the encoding file only the last group reached a handler. Behind the gate the rescan stops, both restore controls answer, and a configuration reply needs a current proof. I found no second entry for a reply.

**3.** The effect stands in each case I read or ran. Bound requests return their result. Rotation, kit, approval, archive run and live preparation act again or refuse, as D-241 allows.

**4.** `explain_access` and its sizing: no (F-RP74-02). Lifetime: yes. `handle` keeps one attempt through the last ledger step; 100 s after the change `backup_config_set` gave the late refusal with its outcome, one entry, and the result on repeat. `restore_review` I only read. Neither carries `receipt_check` into the entry; I found no wrong reply from that.

**5.** I found no disclosure: bare repeats hold identities and states. The one error object I found raised again for other replies is `start_block`: three captured turns, one entry. The new identity must hold the raised object, not its `id()`, and end with the request. `_refusal` can raise another object than it was given.

**6.** Wording, not a contradiction. W-11 speaks of the call's own mutation; point 3 of the same amendment requires the entry. Proposed: "require refusal without committing any effect of the call; a reply entry under §13.1 may commit". The witness checks this.

**7. Can go.** `_outage_reply` (971–972; call `_error_reply(…, outage=True)` at 899); `isinstance(op, str) and` at 958; `inst is not None and` at 858; `transmitter == "mcp" and` at 2700, which `_agent_accounts` repeats.

**8.** Of the 30 `p74_` faults, 29 fail at a fitting assertion, and so does `p74m_`. `p74_direct_capture_refusal_accounted` stopped at my sandbox's socket ban, so it is unproved here. Weakened: the C-18-37 test (F-RP74-01). The other changed P74 tests that I read follow the amendment.

## Basis and limits

I ran synthetic PostgreSQL fixtures. `test_p74`: 17 of 19 passed, two replica tests hit the socket ban. The chosen receipt, outage and restore tests of `test_p47` and `test_contained_restore_db` passed (32). Log damage and sizer faults were injected. Not run: replica tests, whole modules, load. Variants, all from F157: 31 planted faults of the author and lead, one of mine (the `restore_resolve` outage unrecorded, killed), and one repair of F-RP74-01, written after I saw that result. No other agents. No judgment here relied on D1 or D2.
