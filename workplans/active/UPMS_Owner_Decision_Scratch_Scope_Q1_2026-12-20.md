# Owner decision · scratch scope Q1 (anchor WAL guarantee)

20 December 2026. Recorded by Claude (Opus 5.5) from the owner's chat answer.

Question put: "Should the anchor's write-ahead log have (a) one cap for the whole database, or (b) its own hard cap?"
Owner answer: **"(a) One cap"**.

Meaning, as put to the owner: one hard project quota covers the whole anchor cluster (2,688 MiB / 93,536 inodes, capacity r6 lines 106–108). WAL keeps a measured 384 MiB / 512-inode sub-budget, enforced by sampling with the retained 288 MiB qualification ceiling and a stop proof, not by a WAL-specific kernel limit. This needs an explicit capacity erratum to line 107, to be drafted, reviewed and ratified with the scope amendment. Option (b) (separate WAL scope via `--waldir`) is not pursued.

This records a direction, not ratification of any text.
