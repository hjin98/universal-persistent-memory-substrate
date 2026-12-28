# Review of P105 · What a reader is shown

28 December 2026 · Claude (built by Codex) · SSDP 7.2.1, D4. Read against D4 0.86 with Amendment 7 draft 3 (D-249).

**Verdict: PASS with limits. No must.** F-RP105-01 leaves two tests red, so repair it before the merge.

The diff for 01 to 04, 06 and 07 is in `scratch/rp105-probes/proposed-repairs.diff`. It is not applied.

## Findings

**F-RP105-01 · limit · two older tests now fail.** `tests.test_deletion.PureDeletion` passes 6 of 6 on the base and gives two errors here: `test_X30_cli_sends_preview_before_prompt_and_declines` and `test_p62_cli_prints_each_question_before_prompting`. They replace `isatty` and `input`, but `answer_line` asks for the terminal's name. The builder's report does not name them. The repair of 02 makes both pass.

**F-RP105-02 · limit · no question can be answered at a terminal that the user may not open by name**, as can happen after `su`. The base used the open input. P105 raises `PermissionError`, and by reading, the command then says untruly that it cannot reach `upmsd`. Nothing is lost. Repair: `answer_line` falls back to `input(prompt)` on `OSError`.

**F-RP105-03 · limit · the end key no longer counts as end of input.** The base raised `EOFError`. P105 returns an empty line, so by reading, the callers' `except EOFError: return 1` is dead at a terminal, and an abandoned delete, attestation or tag command ends with status 0. Nothing is confirmed. Repair: raise `EOFError` when the end key ends an empty line.

**F-RP105-04 · limit · an undecodable answer can escape.** With a Latin-1 locale and UTF-8 bytes the reader raises `UnicodeError`, but `answer` and `restore._question` catch only `UnicodeDecodeError`. Repair: catch `UnicodeError`.

**F-RP105-05 · limit · a support mark where no text is served.** `expand` of a coordination record at `index`, or with its payload unavailable, marks the first source `unassessed`. Point 12 speaks of citations of served text. W-126 now asserts this at `index`. The second source, the key record whose labels are shown, has no mark. Repair: set the mark only when the line carries its body, and correct the test; or let the owner widen the sentence.

**F-RP105-06 · limit · an upper bound still counts raw text.** `_cut` now counts the escaped form, but `overview.shorter` starts its search from the raw count, so an excerpt can be shorter than what fits. Found by reading. Repair: `sizer.count(render(original)) - 1`.

**F-RP105-07 · limit · `upms hostcheck` prints findings raw.** A mount name with U+202E reached the output in my probe. Older than P105, but within point 14. Repair in `cli.py`; the frozen host-check file stays.

**F-RP105-08 · limit · parts of the change have no test that I could find.** These faults of mine survived `test_p105` and the nearest older tests I chose: search excerpts counted raw; task name counted raw; argument-error text raw; `init` path raw; tag question raw; no `refs` mark on an unavailable checkpoint. Raw names in attributions and raw text on the MCP wire survived `test_p105` only; the wire fault changes no decoded value. The whole suite may catch some. One short assertion each would do.

**F-RP105-09 · wish · two texts can look alike in the echo.** A typed `\u061c` and the real control show the same six characters in echoes, file names and argument errors. Saved text and replies are right.

## The questions

1. **Point 7 holds.** With no, readable, hidden and deleted references, history gave the same text, length, claim status and mark at every detail, for MCP and CLI. The base told of a readable reference at `full`. Hidden and absent revisions got the same refusal, apart from the random release identity. History now says "claimed by" for every entry. I found no promise lost.
2. **Point 12 holds** for excerpt, full, locator and later pages, except 05.
3. **Point 13 holds.** One function serves both places.
4. **Point 14 holds** in replies. The base passed U+061C, U+200E and U+200F raw in five of the six read operations I called; P105 in none. A 9,000-character text of controls came back whole in 15 pages, none over 4,000. Escapes make some search excerpts shorter: 40 tokens hold 92 characters of a code sample instead of 125, and 27 instead of 139 of Hebrew with many marks.
5. **Prompts** work at a real terminal and with output to a file, except 02 to 04. I did not try stderr piped.
6. **Older tests** that were changed follow the new sentences. The change is small; the terminal echo needs the prompt reader.

## Evidence and closing statements

- **Runs:** probes on both trees; 39 older tests on checkpoints, history and prompts, and 13 on excerpts, passed. With the repairs, `PureDeletion` and 8 excerpt and context tests passed. Of 39 terminal and P105 tests the interrupt test failed; it passes in the foreground, and fails in the background on unrepaired P105 too.
- **Material findings:** 01 to 08.
- **Realized results:** none scientific; software tests only. Not examined: whole modules, the bound sizer, real `su`, stderr piped, the builder's faults (logs read, not rerun).
- **Variants:** ten faults of mine, chosen by reading for untested lines; two killed, eight survived as stated. One set of repairs.
- **Recorded tensions:** the verdict rests on D4. For D1 F-46, F-49, Definition 16.10 and D2 1.18 I searched the active workplans by name. Found: F-I10AC3-01, recorded as resolved, and F-CJ-06, taken up in Amendment 7. Archives were not searched.
