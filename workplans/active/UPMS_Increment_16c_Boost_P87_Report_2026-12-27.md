# P87 · references that vanished, the warning for tags, the server's log · 2026-12-27

Author: Claude (Opus 5.6), as implementer. A reviewer of another model family reads it. This is a report, not an acceptance.
Method: SSDP 7.2.1; no task version is assigned. Texts: D4 0.86 and evidence 1.90 (D-242), core 6.34. No contract, migration
or stored format changed. I first reproduced F-CF-01 and F-CF-02 on the unchanged tree; both hold.

## 1. F-CF-02 · References that name no record

**Wrong.** A checkpoint may cite `src/pump.py`, a commit, "ADR-7" or "CI run 812". `checkpoint._shown` dropped each of these.
No count and no word told the reader. History left out all reference lists and said so (`not_served_in_slice`).

**Now.**

- `get_context`, `get_overview` (L0 and L1) and history show them, in JSON and in text. In text each stands in its own
  quotation marks, like every other authored text. An identity stands without marks.
- They prove nothing. Work that cites only such words, or such words beside a readable record, stays "claimed by ⟨author⟩".
- They stay within the present bounds (2,048 characters of excerpt; the page limit). When they do not fit, they give way
  first, from the end of the reading order: evidence, decisions, obligations, artifacts. Objective, steps and record
  identities stay. The line then says `references_omitted: n`; the text says "References omitted: n".
- An unreadable or unknown identity still disappears without a word, as D4 §11.2 demands. A deleted one still shows "input
  deleted". The choice rests on the form of the string alone, so it tells nothing about a record.
- An own text that reads exactly `input deleted` is shown as `"input deleted"`, with the marks in JSON too. So no text passes
  for the mark of UPMS.

**Screening, bounds, language.** Nothing to repair. The never-store check and the language spans cover these fields; a test
now says so. Their only bound on entry is the size of the whole payload.

`tests/reference_overview.py` follows by its own reading: an own regular expression for identities, no product code.

**Weak points.**

- An own text with exactly the form of an identity (26 characters of `a-z2-7`) still vanishes silently. To name it would show
  that an identity was hidden. This follows from §11.2.
- JSON keeps own words and identities in one list. A program tells them apart by form.
- Many references can fill the first page of a context and move search hits to later pages. Nothing is lost.
- One early, very long reference can push out all later ones. They are counted.

## 2. F-CF-01 · The warning only

The help of `upms add-restriction-tag` and its row in the README now say: "Nobody, the owner included, can then read, correct
or delete the record, and the tag cannot be taken back." The rule is unchanged.

**The command does not ask.** It reads JSON from standard input and commits at once.
**Proposal, not built.** D4 §18 names a confirmation prompt for `delete` and none for this command, and forbids none. The
command could show the target and the sentence above, then ask at the terminal; a run without a terminal would need `--yes`.
That changes scripts that use the command today, so I propose one sentence for it in D4 §18 beside the owner's decision on
F-CF-01.

## 3. F-CF-05 · The log of the database server

**What reached it.** I ran PostgreSQL 16 with synthetic text and the old options. The log then held:

| Case | What stood in the log |
| --- | --- |
| A refused row or key | The whole row, or the key with its value (`DETAIL`) |
| Bad JSON | A piece of the JSON (`DETAIL`, `CONTEXT`) |
| An error, a cancelled or a long statement | The full statement; bound values as `$1`, literals in full |
| A crash of a server process | "Failed process was running:" with its statement |

D4 §12.6 calls this log free of content "by configuration". No configuration did that. This is a second defect beside the
missing end. I did not look at the log of a real installation.

**Now.** The server starts with `log_error_verbosity=terse`, `log_min_error_statement=panic` and `log_timezone=UTC`. The same
holds for the server of an upgrade. `DETAIL`, `CONTEXT` and `STATEMENT` are gone in every case above.

**What can still reach it.** The first line of an error can quote a value (`invalid input syntax for type integer: "…"`,
`syntax error in tsquery: "…"`) or a path of the server. By search I found no product statement that casts a user's text this
way. That search was not exhaustive.

**14 days.** `daemon.trim_pg_log` runs before each start and every five minutes while the service runs. It acts when the
first line is more than 15 days old and then cuts to 14 days, so it writes at most about once a day. It shortens the same
file in place. The reason: Gate B's layout check admits exactly the name `pg.log` in the live folder, so a second log file
would stop a start. The server appends, so it goes on writing correctly after the cut (tested on a real server).

**A judgment about a stop.** Only a failed start in a restore reads this log: its last 64 KiB, and only first lines of messages.
The cut comes before the start and takes only old lines from the front.

**Weak points.**

- The log holds 14 to 15 days, not exactly 14. The bound is in days, not in bytes.
- A line that the server writes between the last read and the cut can be lost. A crash during the cut can leave lines twice.
- A first line dated in the future stops the cutting until that date is 15 days past. A foreign `log_line_prefix` stops it.
- Lines from before this version may be in local time, so they can go up to 14 hours early or late. They may also still hold
  values and statements until they age out.
- Without `DETAIL` and `HINT`, faults of the server are harder to explain.
- The servers of source capture in an upgrade and of Gate B B3 set `log_error_verbosity` themselves. I left them alone; a
  `DETAIL` can still stand in the log there.
- **Not run here: the upgrade's server with the new options.** It needs Unix sockets. I checked by hand that the options
  leave no error in PostgreSQL's view of its configuration file, which the capture reads.

## 4. Other silent losses

Read: the projections of overview, context, search, `expand`, evidence, history, coordination, deletion preview and
status. A probe checked the cases marked P (`scratch/survey_probe.py`).

| Place | What is missing | Verdict |
| --- | --- | --- |
| Recent events in overview and context (P) | The text is cut at 240 bytes. No mark; the reader cannot tell it from a whole text. Coordination values have `value_truncated` for this | **Finding, should. Not repaired:** the mark enters stored lines, their version and every page size. I propose the same field |
| `basis_records` of a decision (P) | `expand`, `get_evidence` and `get_history` of the decision neither show the basis nor say that it is left out | **Finding, should. Not repaired:** D4 names the field but no answer that shows it. It needs a sentence in §10.8 or §12.1 |
| `expand` of a checkpoint that cites a deleted record (P) | Nothing is lost, but the raw identity stands there without "input deleted", which §12.6 asks of links | **Finding, to judge.** `expand` gives the text as written; D4 does not say which rule wins |
| Excerpts of search and context | Cut to a number of tokens without a mark | Conforms: §10.8 defines them as short excerpts, and each cites its span |
| An unreadable identity in a checkpoint | No mark | Conforms: §11.2 demands it |
| History of checkpoints | Cited records | Said: `not_served_in_slice`. Own words are now shown (part 1) |
| Conflicts, duplicates, sources, values, ancestry, waiting spans, next calls, restore gaps | Lists with a bound | Each has a count or a word; restore gaps are given in full |

## 5. Checks

New: `tests/test_p87.py`, 15 tests. Changed: the replay test has a checkpoint with own words and checks them.
**One old expectation changed:** `test_lifecycle…test_N3_full_history_marks_withheld_bodies_and_checkpoint_refs` failed after
my change. It asked that history show no `decision_refs` and `obligation_refs`; its values there are "d1" and "o1", which are own
words. No sentence of D4 asks for that. The test now demands exactly these words, and still demands that the cited record is
absent and that `not_served_in_slice` stands there.

**Runs** in the sandbox (TCP; tests that need Unix sockets are skipped or fail there):

| Modules | Result |
| --- | --- |
| `test_p87` | 15, one skipped |
| `test_overview`, `test_overview_replay_db`, `test_hidden_changes`, `test_coordination`, `test_session_capture`, `test_deletion`, `test_logged` | 99, 2, 55, 24, 55, 99, 41: pass |
| `test_lifecycle` | 35: one failure, the old expectation above; its class passes after the change |
| `test_skeleton`, `test_daemon`, `test_cli`, `test_migrate`, `test_log_custody`, `test_p47`, `test_p83` | pass |
| `test_increment11a_db`, `11c_db`, `16c6c`, `16c8a`, `16c8b`, `16c8b_db`, `16c8d_db` | pass |
| `test_gateb_layout`, `test_gateb_routing`, `test_gateb_upgrade`, `test_gateb_recovery` | pass |
| `test_upgrade_serving`, `test_restore_assembly`, `test_replica` | pass; 5, 34 and 54 skipped |
| `test_p74`, `test_increment16c8a_db` | 2 and 1 errors: the sandbox refuses their Unix socket |
| `test_upgrade_image` | 25 errors of 46. Three of these I ran on the unchanged base too: the same errors |
| `test_migration_contract` | 40 errors of 46: the sandbox refuses its folder |
| `test_gateb_owner` | Not finished: my limit of 40 minutes stopped it; no failure until then |
| `test_large_capture_db` | 44, two skipped: pass (the 1 MiB form) |

**To run outside, before acceptance:** `test_p87.StartedServerLog`, `test_upgrade_image`, `test_migration_contract`,
`test_upgrade_serving`, `test_restore_assembly`, `test_replica`, `test_p74`, `test_gateb_owner`. Of these, `test_upgrade_image` and
`test_migration_contract` matter most: they start the upgrade's server with the new options.

**Planted faults:** 28 with the prefix `p87_`, all killed in `tests.test_p87` by the intended test. The first run
killed five of them through a `KeyError` or `PermissionError`. I made those tests assert, added one fault (a shortened line
that stays in the view), and ran the changed ones again. In three of the four parts of the fitting test a planted fault can
still end in a missing key as well as in the assertion. Two older anchors no longer matched my changed lines
(`p10_checkpoint_lists_unquoted`, `p54s_check_behind_the_clean_up`); I moved them. Both are
killed by their own tests. The anchor check passes.

**Time** (host under load, processor time ≈ wall time). Building a page: 2 to 3 ms without own references, at most 7 ms
with 60 to 1,500 of them (real tokenizer, 15 runs each, median). Cutting 99 MB of log to 46 MB: 2.8 s; a look that finds nothing to cut:
1 ms.

## 6. Answers asked for

- **Material findings:** the lost references, the values and statements in the log, the endless log (repaired); the three
  findings of part 4 (open); F-CF-01 (with the owner).
- **Null envelope.** Examined: the paths named above, one synthetic tenant, small data, one PostgreSQL 16 on this
  host. Not examined: a real installation's log, a full disk during the cut, a power loss during the cut, Gate B's servers, a
  replica's own log, the pages of the command line for each answer. There are no scientific results.
- **Variants.** Two designs for the bound of references, one after the other: first only the 2,048 characters, then also the
  page limit. The criterion was D4 §10.8 (a leading checkpoint stays whole when it fits). The first failed my own test with 60
  references. For the log, two sets of options (old, new) in one experiment. No held-out data.
- **D1 and D2 authority.** Part 1 leans lightly on D1 1.22 F-1 (attribution stays recoverable) and F-49 (no limit is left out
  that could change the use). I searched the active workplans and the history by these two names. Found: SC-R2-01 (hidden
  counts), which its reviewers record as closed by D-110 and an unconditional notice; Sol's review of Amendment 4 on F-1, about
  a list of cases in a draft; Sol's F-A20-14 and F-A20-23 on F-49, about repeated key offers, the latter recorded as open.
  None concerns references. These entries are bound to D1 1.22 and asserted by the named AI reviewers. Not reached: the
  archive and records outside the repository. D2 is not used.
- **A small point.** Comments in `delivery.render` and older tests give D1 F-49 as the source for quotation marks. F-49 of D1
  1.22 does not speak of them; F-1 is nearer. I changed no old comment.

## 7. Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/checkpoint.py` | `bb761b657a9502f8725b9e8dbcc09d8c8029b8bc98937d06075197d3b8cc4fb1` |
| `src/upms/overview.py` | `1af5e85d2b16c8abf4c010774a7d097faccebfb0891429b13d4590ff725a72a2` |
| `src/upms/history.py` | `76da92c5e16c0181b24fd17be4467701292bd448997b7efc81c9a071c6979c0b` |
| `src/upms/daemon.py` | `2a4ed7ce4aada9399e9502815833297073fa74f5311dfefbecf1d051d5dabef6` |
| `src/upms/upgrade.py` | `f8dda4400b5af24a9a70f164ff7c497e3c42c2641f5ea96406bd2c0ba81759c9` |
| `src/upms/cli.py` | `5eff8d9d0c5e374aaddfe3e1cf53e519daf996504308e3411cb5908d9283cbb9` |
| `src/upms/README.md` | `cb1213c99c5fe046c0dd5e0bd7bab01805ddbdf94eb59d703d41f709ff887b2b` |
| `tests/test_p87.py` | `3d6d7482d93f0d6961d6b64c635fddf4971661a1e0eda5fec9d02cff1dd57fb4` |
| `tests/reference_overview.py` | `f9414e6fda184639065ffb889893822319f75c2178476451bac838ea9a53432f` |
| `tests/test_overview_replay_db.py` | `194c84af01142130fe1c2638bd3f45721d2592e42c8cf6fe7ed40b4387b6c007` |
| `tests/test_lifecycle.py` | `6cc9debe4fbe076e1c66bc75935455501e115f5063144ac44029990dc03f43cf` |
| `tests/review_mutants.py` | `4f15942eda738771dfe1bf61ba2335370ec156458701e6db94e70deff3bb1068` |
| `tests/README.md` | `904b3955b2c138f03a6fc116a371326d3693323ffbdd4daf87a6f18457036cb3` |

Scratch, not for the merge: `scratch/` (the probes and their output).
