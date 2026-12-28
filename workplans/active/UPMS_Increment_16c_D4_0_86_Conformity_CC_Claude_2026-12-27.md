# UPMS increment 16c: D4 0.86 beside the program, piece CC (sections 12, 14, 15)

Date: 27 December 2026. Author: Claude (Opus 5.6). Governing method: SSDP 7.2.1.

**Status.** Reading by an agent of the same model family as the authors of the text and the program. This is not an independent review and accepts nothing.

**Result.** Three proven findings on suppression and coordination records, one proven gap in restore discovery, one note by reading. No Serious Challenge. Large parts of the physical-restore, replica and worker code were not reached (table below).

**Inputs.** D4 0.86 sections 12, 14, 15 (with 4.4, 5.2 and 19 where they are cited), core 6.34 sections 6.6 and 6.9, and the program tree F167, unchanged. The probes are `tests/test_cc_probe.py`, `test_cc_probe2.py` and `test_cc_probe3.py` of this copy. They assert the behavior **as built**, so a repair must turn them red. No product file was changed.

## Findings

### F-CC-01 · must · `correct` reopens a closed coordination record

- **Sentence.** Core 6.9 allows a change of status only from `open` (`open → superseded | fulfilled | released | withdrawn`). D4 12.3: a correction on a coordination record is "a new revision superseding it".
- **Code.** `lifecycle._current` and `lifecycle._coordination` do not look at the target's status. `record_coordination` with `supersedes` and `close_coordination` do, and answer `revision_conflict`.
- **What happens.** A commitment is closed as `fulfilled`. The author then corrects its wording. The answer is `applied`, the fulfilled record becomes `superseded`, and the new revision is `open`. A finished commitment shows as open again. The default rights are enough.
- **Proof.** `Probe.test_c1b_correct_of_a_closed_record`.
- **Smallest repair.** In the coordination branch, refuse with `revision_conflict` when the target's status is not `open`.

### F-CC-02 · must for redaction, should for correction · A suppressed item comes back when it gets a new revision

- **Sentence.** D4 12.4: "suppressed items leave `get_context`, `get_overview`, and `current_state` and `task_continuation` searches". Core 6.6: `active ↔ lifted` "by an authorized scope principal".
- **Code.** `lifecycle.suppressed` accepts only a control that names the exact revision. The commits of a redaction and of a correction do not carry the suppression over.
- **What happens.** The owner puts a note away and later removes a secret from it with `redact`. The rest of the note is again found by a `current_state` search. The same happens after `correct`, and a suppressed checkpoint returns to `get_context`. Nobody lifted the suppression, and no answer says that it ended.
- **Proof.** `Probe2.test_c3_suppressed_text_returns_after_redaction_or_correction` (search) and `Probe.test_c3b_suppressed_checkpoint_returns_after_a_correction` (context).
- **Reading.** `suppress` takes a `target_revision`, so one can read the text as "this revision only". Then the program conforms, and the text should say so. I read "items" as the memory item. The class depends on this reading, which belongs to the D4 owner.
- **Smallest repair.** Carry an active suppression to the replacement in the same commit, on replay too.

### F-CC-03 · should · `correct` supersedes another author's record without `curate`

- **Sentence.** D4 12.1 item 4: "A `supersedes` by anyone other than the superseded record's author or a holder of `curate` is recorded as a conflict and does not supersede". Core 6.9 says the same for closing.
- **Code.** `lifecycle._authorized` asks a session for `w` only. `lifecycle._coordination` then applies the supersession without `coordination._can_close`.
- **What happens.** A session has the owner's grant `write_others` but not `curate`. Its `close_coordination` on another session's record is recorded as a conflict, and the record stays `open`. Its `correct` on the same record answers `applied`, and the record becomes `superseded`. The default grant refuses both, so only an owner who widened the grant sees this.
- **Proof.** `Probe.test_c1_correct_by_a_session_without_curate_supersedes_anothers_record`.
- **Smallest repair.** Ask `_can_close` in the coordination branch and record a conflict where it says no.

### F-CC-04 · should · Restore discovery is not offered

- **Sentence.** D4 14.5, Discovery: "Restore discovery lists a target's archives and applies the complete validation … to each candidate". "It offers the newest valid candidate and shows its cut and creation time before confirmation."
- **Code.** `backup.discover` does this, but no command calls it; only tests do. `restore_command._archive_source` takes one named file or one remote name.
- **What happens.** After the loss of a machine the owner must find the newest archive by hand. A folder or target in place of a file gets `archive_failed{reason: target_unavailable}`, which reads as if the target could not be reached. The validation, the cut and the time are shown for the named archive only.
- **Proof.** `Discovery.test_a_target_folder_is_refused_and_never_listed` for a local folder. That a remote folder is refused, and that there is no other caller, is by reading and by search over the source.
- **Smallest repair.** Let `--archive` accept a folder or a remote folder, and call `backup.discover` there. Section 19 names only the form with one path, so the text may need one word too.

### F-CC-05 · note, by reading · The provider-held sentence is not shown

- **Sentence.** D4 14.5, `reconciled`: a residual copy entry ("earlier versions on ⟨target⟩ after ⟨archive time⟩ may be held by the provider").
- **Code.** The entry carries `target`, `archive_time` and the state `provider_held`. The words occur nowhere in the source.
- **Smallest repair.** Add the sentence to the entry in `deletion_status`, as `exit_notice` already does for the exit by policy.

## Sections

"Conforms" means: no deviation found by reading the code named here. It does not mean that every sentence was tested. No existing regression test was run for this piece.

| Section | State | How checked |
| --- | --- | --- |
| 12.1 Coordination records | F-CC-03 | `coordination.py` read in full; probe |
| 12.2 Checkpoints | conforms | `checkpoint.py` read in full |
| 12.3 Correction | F-CC-01, F-CC-03 | `lifecycle.py` read in full; probes. The rule for `zh-Hant` on a span recorded as `Hans` was not settled |
| 12.4 Suppression | F-CC-02 | `lifecycle.py`; probes over search and context |
| 12.5 Redaction | F-CC-02; the rest conforms | `lifecycle.py`, `opening.py` read in full |
| 12.6 Deletion | conforms | `deletion.py` read in full |
| 12.7 Purge | conforms | `purge.py` read in full |
| 14.1, 14.2 Log and log-first operations | conforms | `recovery_log.py`, `logged.py` read in full; `committer.py` only in part |
| 14.3 Fault classes | **not reached** | the replica, promotion and physical-restore modules were not read |
| 14.4 Restore | conforms for the archive branch | most of `restore_command.py` (from line 255) and `restore.py` (not lines 1 to 321, 851 to 903 and part of 1600 to 1740) read; the warning text compared by script. Physical branches, `restore_coverage.py`, `disable_marker.py` and `mirror.py` not read |
| 14.5 Backup, archives, targets | F-CC-04, F-CC-05; the rest conforms | `backup.py`, `archive_looks.py`, `reconcile.py`, `archive_ops.py` read in full; `archive.py` in part (the body of the complete validation and the test restore not read); the backup worker modules not read |
| 14.6 Containment | conforms | the containment rule in `authz.py`, the review in `restore.py`, and a search for the containment condition at the processor gates. Not every route was followed |
| 14.7 Credential replacement | conforms | `credentials.py` read in full; its calls in `restore_command.py` |
| 15 Keys and encryption | conforms for custody, rotation and the key cache; **the rest not reached** | `keys.py`, `crypto.py` read in full. The clock and removal rules at the holders (search, index jobs, workers, renderings, upgrade), the rewrite before a base backup and the age and signing details were not followed |

## Required answers

- **Material findings.** F-CC-01 to F-CC-04. No tools or agents were launched that could add others.
- **Realized results.** Five small local tests on a throw-away database, one last run, all passed in 5.8 s. A pass here confirms the deviation. Null envelope: beyond the findings, nothing else was seen in the parts marked as read. The parts marked as not reached carry no statement.
- **Variants.** None was evaluated or selected. The probes were corrected twice for errors of their own (a grant given to the wrong session; a missing index and a wrong key name) and then turned from printed to asserted results.
- **D1 and D2 authority.** No judgment here relies on it. The piece reports, the reviews and the program's README were searched by keyword for earlier reports of F-CC-01 to F-CC-04, and none was found. The project history and outside issue homes were not searched.
