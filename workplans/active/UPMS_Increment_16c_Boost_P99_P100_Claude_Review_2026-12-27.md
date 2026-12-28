# Review of P99 and P100: repairs of P96 and B78

27 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Built by Codex. Judged against D4 0.86 with Amendments 1, 2, 3, 4 and 6.

**Verdict: NO-PASS.** Three musts. Their repairs are in `scratch/rp100-probes` as `F-RP100-01.diff` to `-03.diff`, not applied.

## Must

**F-RP100-01. A pasted text of several lines is stored with other line ends.** Terminals send a pasted line end as the Enter key does, as CR. Pasting `one`, `two` stores `one\rtwo`, without a word. Before P100 it stored `one\ntwo`. P100 introduced this with the repair of F-B78-04. The test hid it: its paste fixture used to send CR "as terminals send it" and now sends the clipboard's bytes. The fault `p100_paste_input_translates_cr` and the lone-CR assertion of `test_p100_a_marked_paste_is_stored_byte_for_byte_or_refused` demand the wrong result. Repair: a CR without LF becomes LF, and CR LF stays. The fixture must send CR again and that assertion must expect LF. With the repair, `test_terminal` fails only there. Evidence: a pseudo-terminal, and bash and prompt_toolkit, which both make this conversion. No real terminal window could be opened here; `vte_paste.py` is ready.

**F-RP100-02. The deletion preview and status tell that a checkpoint cites a hidden record.** Both list the checkpoint's stored spans, and these depend on the stored reference lists. For one text and one visible citation, the answer was spans 0–3 without further citations and 0–10 with three hidden ones, for the agent's preview and for the owner's preview and status. In 288 of 400 made-up checkpoints the number depends on unseen citations. P100 withholds these spans in the hub and in evidence, but not here. Breaks D4 §11.2 and D1 F-46.2. Older than P99. Repair: no spans for checkpoints.

**F-RP100-03. The status of a deletion silently drops a record that the owner tags after confirming.** Status listed a surviving dependent. The owner tagged it, and status then named it nowhere. The same happens to a target tagged during the hour of a scheduled deletion. D4 §12.6 says that status "names every record that only tags withhold". Cause: status names only what was restricted at confirmation. This is F-RP96-02 in a nearby form, older than P99. Repair: look again at each status. Tested in the one personal scope only.

With -02 and -03 applied, `test_p96` and `test_deletion` pass (126 tests).

## Limits

- **F-RP100-04.** In search, `confidence_range` also changes with hidden citations (0.14 against 0.105). Same cause as the open F-B78-03; Amendment 7, point 1, ends it.
- **F-RP100-05.** Inside a paste whose end mark never comes, Ctrl-C and Ctrl-D are text, so only a signal ends the command. Two pastes in one text are now refused; they were accepted before.

**Wish, F-RP100-06.** Ctrl-Z stops only this process, not a wrapper around it.

## Answers

1. **Repaired findings.** My own cases for F-RP96-01, -02, -05, -08 and F-B78-01, -02, -04, -05, -06 found the original failure only as above. F-RP96-03 was checked for equal answers, not timed again. F-RP96-09 and the send deadline of F-B78-05 were only read.
2. **Checkpoints.** Expand, history, evidence, access explanation, discover, overview, context and refusals were compared for six citation variants, as agent and as owner. Hidden, absent and unreadably deleted citations are equal byte for byte once random identities, times, tokens and the sizes that depend on them are masked. Search differs (F-RP100-04), and so do preview and status with a suitable text (F-RP100-02).
3. **History continuation.** Refused for another revision, principal, kind or tenant, for an agent session and after an hour; also after a tag, deletion, purge or redaction of the old text. It opens only what full history then shows the owner. Containment does not stop the owner's direct entry, as elsewhere.
4. **Terminal.** Apart from F-RP100-01 and -05, stored bytes and refusals were as stated. The terminal was restored after normal end, refusal, Ctrl-C, Ctrl-\\, Ctrl-Z with resume, and TERM, HUP, INT, QUIT and KILL.
5. **Status.** The batch equals the slow path at every size from 0 to 25. Time as a tell was not measured.
6. **The one check in `release._commit`.** No difference in 1,140,480 comparisons (113,451 readable) over 120 random states. They covered chained and circular renderings, tags, tombstones, corrections, redactions, containment, grants, four routes, own deletion and deleted links. Grants have no expiry in this schema.
7. **Faults and tests.** All 4,940 anchors match. I ran four faults and each failed at its assertion. The changed work labels in the session tests and the scan time in T55 are right; the paste fixture is wrong.

**Amendment 7 (draft 3).** Nothing here blocks it. Once spans come from the visible fields (point 1), the separate checkpoint count in `discover.py` can go. Point 11 needs the effect of each tagged record, which the stored `shown_restricted` rows lack.

## Scope

**Variants.** Three sources: as delivered, with my repairs, and with P99's change to `deletion.py` taken back. Six citation variants, ten losses of right, five kinds of preceding turn, two random seeds. All were chosen from the questions before running, except the checkpoint text of F-RP100-02, which I searched for.

**Not examined.** Whole modules beyond those named, a real terminal window, timing, restores, search ranking, and 33 of the 37 new faults.

**Recorded tensions.** Searched D1 1.22 (F-46, F-49, F-53), D2 1.18, the semantic history and the amendments. Found D-205 B8, D-209 and D-214; none changes a finding. Hosted discussions were unreached.
