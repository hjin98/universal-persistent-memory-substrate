# Review of increment 16c-6c

- Reviewer: Claude Opus 5.5 (Anthropic). The author is GPT-6.2 Sol (OpenAI), so this is a cross-family review.
- Subject: branch upms-increment-16c6c, `git diff 551e9d0 3fc53ae -- src tools`, with tests/test_increment16c6c.py and tests/test_increment16c6c_db.py.
- Authority: D4 0.77 and evidence 1.79 (D-208). SSDP 7.2.1.
- Verdict: **NO-PASS**. One finding blocks (F-1). It has a small repair.

## Findings

### F-1 (Medium, blocks). Pasted text can be recorded as typed (class A)

- Where: src/upms/cli.py:174-202 (`_prompt_input`).
- Rule broken: D4 §8 capture table, `capture_direct`: "A for typed text; R for pasted ... input ... the client cannot distinguish: R". The code's own comment says an altered control sequence cannot establish direct input.
- Reproduction: a pty feeds the reply `ESC[?2004;1$y`, then a paste whose content holds an end and a start marker: `ESC[200~clip ESC[201~INJECTED ESC[200~more ESC[201~` and a newline. `_prompt_input` returns runs `[0,4,R] [4,12,A] [12,16,R]`. The middle bytes came from the clipboard but are marked A. A paste of `clip ESC[201~INJECTED` and a newline also gives an A run. The rest of the paste stays in the terminal buffer. Script: review6c/paste_probe.py.
- Precondition: the terminal passes ESC through inside a bracketed paste. Some terminals filter it, but not all. The client cannot know which kind it has.
- Effect: clipboard text, for example agent or web output, becomes a durable A span. A is the class for the owner's own typed text. `save-checkpoint` is not affected, because it claims A only when every run is A.
- Smallest repair: after the first paste start, mark every later run R, or mark the whole input R when any paste marker appears. Add the two inputs above to T64.

### F-2 (Low, recorded). The W-12/X29 test does not exercise most of what it names

- Where: src/upms/capture.py:750 (failpoint `commit.mid_canonical_transaction`). Test: tests/test_increment16c6c_db.py:120.
- The failpoint fires after the key_inventory, record and event inserts. Spans, renderings, ancestry edges, the frame, declarations, the epoch and the outbox are written after it. The test's checks that these are absent are therefore vacuous. The evidence mutant for W-12, "spans in a second transaction", would survive if spans moved into a later transaction.
- The ledger's W-12 row claims all of them are absent.
- Repair: fire the failpoint (or a second one) after the outbox write and just before commit.

### F-3 (Low, recorded). Readings drift on the key-cache inventory

- src/upms/README.md I-65 still says `keys.inventory_copies` lists the `upmsd` cache through `KeyCache.held`. This change removed both (keys.py:376, crypto.py). The probe now lives in tests/key_cache_build.py.

## What I checked and found sound

- Migration 0038: UPDATE, DELETE and TRUNCATE on `canonical.release` are revoked from all three service roles. No product code updates or deletes release rows. The cycle trigger checks parents through every edge kind except session exposure, and a self-edge is caught. Only upms_core had UPDATE on ancestry_edge, and that is now revoked.
- authz.py: a malformed permission revision makes `_scope_evaluation` return None. Every caller then denies: `record_rights(None)` gives an empty set, and `require_scope`, `readable` and `explain` refuse. Nothing widens. The DENY-1 test covers four malformed shapes for read and for write.
- logged.py: `require_current` runs inside the authorize step after the durable append. A failure produces a durable void, and a retry keeps the refusal (X10 test).
- Suppression no longer moves the barrier epoch. D4 §13.2 lists only deletion, correction and redaction as barrier commits, so this agrees with D4. The suppression transaction fences every held or committed proactive right. Each commit rechecks `readable`, which refuses suppressed items on the proactive route. The wait covers proactive rights that are sending and committed before the suppression's position. Canonical transactions serialize on the commit lock. My three probes (review6c/review_probe.py) passed: a sending proactive right holds the suppression to `barrier_deadline_failed` and a later proactive right releases nothing; a committed unsent right is fenced, cannot begin sending, and the epoch is unchanged; an explicit sending right does not hold the suppression.
- deletion.py: the reused confirmation token comes from the server's sealed result record, not from the caller.
- Owner resolution: the CLI's literal `resolve:{position}:{choice}` equals the default identity used before. Any other value must be a valid id, so a call without a request_id is now refused.
- Key cache: eviction runs on a timer under the lock. Serving and eviction use the same expiry rule.
- Outbox: a failure with a coverage effect counts as done. `Unfinished` keeps the position pending without recording anything.
- Dependency gate: the lock matches this environment exactly (72 pins, no differences). `verify-build` refuses because age, bao and rclone are missing, as the ledger says. Equality with the lock is checked in both directions. A record whose dependency hashes or configuration revision differ from the build is refused, and so is a record that did not pass.

## Recorded limits

- No product test exercises the suppression wait path (`before_position`). Only my probes do.
- The gate hashes the files that each package's RECORD lists. It skips .pyc files and any file not in a RECORD, such as a `.pth` file or an added module. The Python pin covers only the interpreter executable, not the stdlib or libpython. PostgreSQL extension libraries (btree_gist) and shared libraries are not hashed. Evidence records are not authenticated. Nothing wires the gate into a build. The W-1 to W-3 tests are synthetic and do not change an installed file.
- W-2 treats every dependency as affecting every record. This is conservative.
- The cycle trigger fires on INSERT only and relies on revoked UPDATE. Its locking under concurrent inserts is untested.
- The index consumer records "failed" once every span in the gap has a failed attempt. A later successful retry leaves that coverage effect stale. The purge consumer waits on any deletion that is not in a terminal state, so a long purge delays later acknowledgements.
- The worker and MCP binaries now arm test failpoints from `UPMS_TEST_FAILPOINTS`, as the daemon already did (I-79). The MCP failpoint can write half a frame.
- `bind_evaluation_configuration` uses INTO STRICT. A processing row without a matching manifest and record aborts its insert. This fails closed.
- The AC7 test checks the CLI output by substring.
- A typed checkpoint must fit on one line.
- Not reviewed: the RETRY-1 and §10.8 questions Sol raised for D4, or the round-three restore fixtures in depth.

## What ran and what did not

- Ran: tests.test_increment16c6c and tests.test_increment16c6c_db over PostgreSQL on loopback TCP. 92 tests ran: 69 passed, 21 were skipped (they need Unix sockets, real daemons or strace), and 2 errored at setup (RoundTwoMirror cannot create a Unix socket in the sandbox). My three suppression probes passed. The paste probe ran. The gate's inventory and `verify-build` ran.
- Read but not run: the process, daemon, replica and restore-process tests.
- Not run: test_keys, test_deletion, test_committer, test_logged, the full suite and any mutants.
- Ledger rows I sampled against their tests: DENY-1, X2, H1-anc, X10, X23, W-12, CONF-1, AC7, T10/X29 and T64. Only W-12 overclaims (F-2). T64 passes, but it does not cover F-1.
