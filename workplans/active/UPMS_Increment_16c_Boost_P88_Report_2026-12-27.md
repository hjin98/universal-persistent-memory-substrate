# P88: input and output of the command line in every language

Author: Claude (Opus 5.6), 27 December 2026. Base: `P88.base`. In force: D4 0.86 (`acb05a04…`) and evidence 1.90 (`98f803a1…`). No contract text and no schema step was changed. This text and the code are not independently reviewed.

## Result

| Point | Result |
| --- | --- |
| F-CH-02, text lost at the prompt | Right, and worse than described. Repaired: the whole text arrives, up to 1 MiB, or it is refused and `--file` is named |
| The same at other prompts | Two more losses found and repaired: JSON typed for `correct`, `redact` and the other JSON commands, and a confirmation that a cut line could satisfy |
| F-CH-07, output that is not UTF-8 | Right. Repaired: every answer is written whole, and a send ends only after a whole write |
| Input that is not UTF-8 | Repaired: read as it was meant, or refused |
| Control characters in a note | No text in force asks for anything. The program escapes them by its own rule on the surfaces tested. Refusal fields printed by `upms` are now escaped too. One question to the owner of D4 is open (below) |

## 1. Text at the prompt

**What was wrong.** The terminal stayed in line mode. There Linux keeps 4,095 bytes of a line and drops the rest without an error. With the base program and a real `upms add` in a pseudo-terminal, a pasted text of two long lines was stored without the end of each line, and `upms` printed a revision and exit code 0. An unmarked paste of two lines was stored as its first line, and the second line stayed in the terminal for the shell to run.

**What changed.** The new module `src/upms/terminal.py` replaces `cli._prompt_input`.

- It turns line mode and echo off while it reads. It does the echo and the keys for backspace, word, line and Ctrl-D itself. Backspace removes a whole character, also a wide one.
- Pasted text is taken byte for byte, control characters included. Exceptions: the keys for interrupt, quit and stop still act, and the terminal's own change of line ends stays.
- The echo escapes control characters, so a paste cannot steer the terminal.
- Refused with `capture_rejected{incomplete_input}`: more text behind the line (a paste that the terminal did not mark), a line of 4,095 bytes or more that was waiting before the prompt, and a terminal that goes away. What still arrives of a refused text is discarded, so no shell runs it.
- The bound now counts the text only. Before, a pasted text of exactly 1 MiB was refused, because its marks and its line end counted (by reading; in the test the base program was still waiting for input after 30 s).

**A fault of my own, found by an existing test.** Ctrl-D typed before the prompt appears is kept by line mode as a null byte. My first reader took that for text and waited for ever. `test_SLICE1_unsupported_kinds_are_refused_by_cli_and_mcp` hung on it. My own tests had missed it. A null byte among the bytes that came before the prompt now counts as the end key, with its own test and mutant.

**The terminal's state.** It is put back after the text, a refusal, Ctrl-C and Ctrl-Z. After a stop it is set again, and the text so far is shown again. If the process is killed, also by SIGKILL, a small second process puts it back. That process does nothing if a shell has already set another state.

**Other prompts.**

| Prompt | What could happen | Now |
| --- | --- | --- |
| JSON for `correct`, `suppress`, `redact`, `set-permissions` and the like, typed at a terminal | A line over 4,095 bytes was cut. By reading: mostly the JSON broke and ended in a traceback. A cut between two members could pass if the closing brace stood on the next line | Read like a note, to Ctrl-D |
| `backup retry`, `restore review --retry-settings` | Long settings could never be entered | Read like a note, one line |
| Restore, upgrade and scope approval ("Type yes to continue"), and the question about a surviving recovery log | `yes`, 4,091 spaces and any other words counted as yes | A line over 255 characters is no answer |
| Deletion, outside copies, continuity | Compared exactly; a cut line could not pass | The same rule |
| Credentials, tokens, codes | A cut one is wrong and is refused | Unchanged (`getpass`) |

## 2. Encodings

**Output.** A character that the terminal does not have is now written as a JSON escape (`\u2705`). Memory text always stands in JSON strings, so it decodes to the same text. Chinese stays readable in a GBK terminal.

**When a send ends.** `end_send` is called only after a whole write. If the write fails (full disk, closed pipe), `upms` says that the answer was not written to its end and exits with 1; `upmsd` then settles the right as §13.2 says. Before, the message was "cannot reach upmsd". If standard output is closed, nothing is sent; before, the answer was recorded as sent although nobody saw it.

**Input.** A text from a terminal, a pipe or an argument is read as UTF-8, or in the encoding of the locale if that is another one. If the bytes are valid in both, nothing shows which was meant, and the text is refused. So UTF-8 text under Latin-1 is refused instead of being saved as other letters. The price: a UTF-8 file piped in under a GBK locale is refused, and so are a few short GBK words, such as 模式. `--file` always works.

**Names.** `--file` takes any file name, also one that is not valid UTF-8. A name that must be sent to `upmsd` and is not UTF-8 is refused; before, it ended in a traceback. `upms init` now refuses a path that the configuration cannot hold before it makes a folder. Before, it left folders, and the next `init` failed on them. Such paths allow only ASCII letters, digits and a few signs. That is an older rule, and a home folder with a Chinese name still needs explicit paths.

**`upmsd`, `upms-worker`, `upms-mcp`.** No defect found. Their logs go to standard error, which escapes what it cannot write, and `upms-mcp` writes UTF-8 bytes whatever the locale is. I started each with odd names under UTF-8, GBK and Latin-1: no traceback.

## 3. Control and invisible characters

**The texts in force.** D4 0.86 has no sentence about control characters on a terminal. The program's own rule (F-B1-01) escapes C0, DEL, C1, U+2028, U+2029 and the overriding direction marks.

**The program.** A note with escape sequences, carriage return, backspace, C1 and direction overrides was shown by `expand`, `history`, `overview`, `evidence` and the deletion preview at a terminal. No such character arrived. A note cannot repaint the deletion question. The base program passes this test too.

**Question to the owner of D4 (Q-P88-1).** Still shown as they are: U+200E, U+200F, U+061C, zero-width characters, U+FEFF and tag characters. They cannot repaint a prompt, but they can hide text or swap the order of neighbours. Zero-width joiners are normal in Persian, Hindi and emoji, so escaping all would harm those texts. The missing sentence is one that says which characters a rendering escapes.

## Checks

**New tests.** `tests/test_terminal.py` has 28 tests: 27 pass, one needs a Unix socket. They use real pseudo-terminals. The end-to-end class starts the real `upms` as a child, connects it to a real daemon object over a socket pair, and compares the stored, decrypted bytes with the entered ones: 4,200 typed bytes, a paste of 27,922 bytes, and a paste of exactly 1 MiB. It uses real GBK and Latin-1 locales built by `localedef`. With the base program, 6 of its 7 tests fail; the seventh is the one about control characters.

**Two existing tests changed.** `test_increment16c6c` calls `terminal.read` instead of `cli._prompt_input`. The p75 test in `test_cli` gives its settings through standard input instead of a patched `input`. What they expect is unchanged.

**Mutants.** 30 new ones (`p88_`), each killed at the intended assertion. In the first run one survived, five ended in an error instead of an assertion, and one failed at a wait instead of at the stored text. I made the tests stricter and ran those seven again. After the early Ctrl-D repair I ran the three nearest to it, not all 30. Five older mutants lost their anchors; four are moved, and for `p29_unasked_yes` I put the code back so that its anchor holds. These five and `p75_review_uses_current_restore` were run and are killed. 4,604 definitions, no invalid anchor. Other older mutants of the changed files were not run again.

**Regression.** Passed after the last change of the code: `test_cli`, `test_increment16c6c`, `test_increment16c8d_db`, `test_increment16c8e_db`, `test_increment16c5_db`, `test_increment16c5_round2`, `test_restore`, `test_restore_assembly`, `test_contained_restore_db`, `test_archive_ops`, `test_backup`, `test_upgrade_serving`, `test_gateb_routing`, `test_daemon`, `test_capture`, `test_skeleton`, `test_opening`, `test_p83`, `test_bulk_delay_db`, `test_large_capture_db`, `test_structure`. Passed before the early Ctrl-D repair and not run again: `test_credentials`, `test_deletion`, `test_increment16b_db`. The full suite was not run.

**Failures from the sandbox.** `test_increment16b` (4), `test_increment16c6c_db` (2 of 85) and `test_p74` (2 of 19). In the last two modules every one is a refused Unix socket. In `test_increment16b` three are refused sockets and one is the 32-bit system call check; the base gives the same four.

**To be run outside the sandbox:** `tests.test_terminal.OverTheSocket`, `tests.test_cli` (8 skipped here), `tests.test_increment16b`, `tests.test_increment16c6c_db`, `tests.test_p74`.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/terminal.py` | `0c883a8478f85fec8994d6216be3d1d44d0549490cefe0daafebb1e32c315ff5` |
| `src/upms/cli.py` | `28e6f47ebed73feea6ef1a86fca5131cdfd518b87d6bedfc1472ffdf15ab7328` |
| `src/upms/restore.py` | `98933036a68522e43851aa0b21d801b747f64b05067d920a25ca589d3f92549f` |
| `src/upms/restore_command.py` | `8c3451d97ce9635b4ba7623a3354b51741809a400e5ea9e5573fab954e4d2706` |
| `src/upms/README.md` | `0d264968c81c75b6f39a4fc4b79f67071b4aec062eec9b771ad3ec6d0382a4cd` |
| `tests/test_terminal.py` | `f99575c8fd3166b6fd19e8436a357b22555b7b231db1a5e124fd1f426fe41b67` |
| `tests/test_increment16c6c.py` | `3c5f0cafbd6a362bd1e0116fe3e9548b8212b515e1ba506bf73b8d773df1d01b` |
| `tests/test_cli.py` | `53f0cc31f24bd96d17dbec5809fc63e0fa54a684e6ff77ddedaeb787110d763b` |
| `tests/review_mutants.py` | `31d69b42d1a20a5be27e6b945edb624439925a0b7cd2625e016c1d6cb5e5271c` |
| `tests/README.md` | `b998b3254ceab60ea169819beec0ea0a16ba9b79f96e22a126dbcb609ce4c5c9` |

## Weak points and open

- `incomplete_input` is a new reason. D4 §8.2 names the cases for `capture_rejected{reason}` but lists no reason names. The refusal happens in `upms`, before any call. The owner of D4 should confirm the name.
- A terminal that does not mark a paste and sends its lines more than 0.1 s apart (a slow connection) can still end the text at the first line; the rest then goes to the shell. No program can see this from the bytes.
- Who types the next shell command before the note is read gets a refusal and must enter the note again. This is loud, and I chose it over a silent loss.
- "yes" typed before the question appears still answers it, as before. Discarding early input would close this. I did not do it, because no text asks for it.
- A kill by signal during a hidden prompt (`getpass`) leaves the terminal without echo, as before.
- The guard process costs one small Python start for each prompt (8 ms, median of 10, on this busy host). A terminal that does not mark pastes also waits 0.1 s after the line end.
- Line editing has no arrow keys, as before. An arrow key enters its escape sequence, and the text is then class R.
- Ctrl-V and Ctrl-R no longer have their line-mode meaning at this prompt; they enter a visible control character.
- Tested on Linux only.

## Required answers

- **Material findings.** Those above: the loss in F-CH-02 with exit code 0, the rest of a paste left to the shell, the cut "yes", F-CH-07 with real GBK and Latin-1 locales, and Q-P88-1. No agents were launched.
- **Realized results.** I ran and read tests on synthetic data. Null envelope: apart from the findings, nothing else was seen in the prompts, the outputs and the names listed here. **Not examined:** other operating systems, a real terminal program or SSH connection, screen readers, the owner tools of Gate B, and the restore dialog end to end in another locale.
- **Variants.** One design. I weighed staying in line mode and refusing full lines, and rejected it without building it: a line that was cut and then shortened by backspace cannot be recognized. After first results I changed the reader three times (signals blocked while the state changes; a lost terminal refuses; an early Ctrl-D ends the text) and took back one restructuring in `restore._ask`. I also corrected my own tests after seeing them fail: at least five wrong inputs or waits, then six assertions that let a planted fault pass or end in an error. The six do not change what is expected. The criterion was the brief's rule of no silent loss. No held-out data exists.
- **D1 and D2 authority.** No judgment relies on D1 or D2. For D4 §§8.2 and 13.2 I searched the active workplans of the merged tree, the program's README and the history by keyword (4,095, line mode, bracketed paste, zero-width, `UnicodeEncodeError`). I found no earlier record of these defects apart from the CH report. Not reached: issue homes outside the repository and the unmerged trees of other pieces.
