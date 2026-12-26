# Review 3 of Amendment 26, draft 3

26 December 2026 · SSDP 7.2.1 · Claude (AI), author of A's draft 1 · Draft 3: `e194cc8d282c5def436d4ff8793e2f3e2e1231f92a0ecb2a2c6720f2a777f8ff`

| Part | Verdict |
|---|---|
| A | **PASS**, one limit; nothing lost |
| B | **NO-PASS**: the exits are untrue; the rule is right |
| C | **NO-PASS**: the evidence misses the main case |
| D | **NO-PASS**: BK-6 contradicts the rule |

My words settle each must. Old texts stand once. Only F-A26-12 is unanswered. Counting sleep is fine.

## A

- **F-A26-13 (limit).** U11 needs four columns; "respectively" is hard to follow. Write:

> | U11 Verdicts | Run each check past 60 s in all. List what is kept between items. Separately change a checked item's bytes, end the check's authority, let an item expire before its result, delete a checked item | Only what §15 names is kept. Changed bytes: checked anew. Authority ended: refused. Expired: unchecked, not damaged. Deleted: the check goes on | A key or text carried on; an old verdict for new bytes; expiry reported as damage |

## B

- **F-A26-14 (must). The exits are not true today.** I probed a restore with an unappliable permission entry:
  - A plain start with a corrected program finished the *same* restore, `proven`.
  - The guard step of a new archive restore over the closed instance failed with the same error: it starts that instance.
  - By reading: an archive restored after the closed instance is moved away ignores its log, so it *can* skip the entry. Only a base-backup cut replaces that instance and uses its log.

Replace the exit paragraph:

> **Exits today, not a rule.** A corrected program finishes the same restore at its next start. A base-backup cut can replace the closed instance and reads its log. Another archive needs the closed instance moved away. Its log is then not read: the gap needs acknowledgment (§14.4), and deleted notes can return. The moved folder holds readable notes and keys.

In X17 replace "With the same log …" by: "Then start a corrected program. Require the same restore to open, with its cut and applied position on record."

Owner:

> **B, yes.** One change that cannot be reapplied keeps everything closed, usually until the program is corrected. Or set the closed copy aside and restore another backup: newer changes are then missing, and deleted notes can return.

## C

- **F-A26-15 (must). Ordinary requests have no test.** C-18-37 names only reissue. By reading, today's program can close the connection unanswered on others, and passes. Add:

> With the serving session alive, block the primary for a read, and for a correction before its entry, before its decision and at delivery. Require `payload_unavailable{reason: database}` with the §14.2 fields of that cut. If accounting fails, require `release_unavailable` alone.

- **F-A26-16 (limit). First connection.** §5.4's "cannot be read" also fits a database that is down. For "failure to open the first connection" write "a first connection that cannot be opened, or is lost before the registry is read (no registry refusal)".

## D

- **F-A26-17 (must). BK-6.** The base row still wants the L0 line "exactly in the warned cases", so a right program fails it. The replaced A23 sentence checked "in every run" that no line shows without cause. A program that saves credit across a restart passes. Keep the A23 sentence. After "exactly in the warned cases" add "apart from the wait of core §12.7". After the A23 sentence add:

> The wait of core §12.7 is the only exception. Run N and C each with an enabled replica. Without credit in this run both warn at once, even if it counted just before a restart. When credit ends, status warns at once, L0 five minutes after the last credit, sleep included. Credit regained before that keeps L0 quiet.

- **F-A26-18 (limit). Owner's part.** Add: "After sleep the line can appear briefly although the replica is fine. A replica that returns at least every five minutes never shows there."

## Limits

One database probe ran (simulated failure). Not run: the other two exits, sleep, C's answers. Not examined: Gate B code.
