# UPMS increment 16c: the core 6.34 and D1 1.22 beside the program, piece CI

Date: 27 December 2026. Author: Claude (Opus 5.6). Governing method: SSDP 7.2.1.

**Status.** Written by an agent of the same model family as the authors of the texts and the program. This is not an independent review and accepts nothing.

**Result.** Two findings of class *must*, both proven. Three of class *should*: two proven, one by reading. F-CI-02 and F-CI-05 are routed to the owners of the texts. This piece goes on where CF stopped. The table names what was not reached.

**Inputs.** Core 6.34 with Amendment 1 (draft 6, D-223), D1 1.22, D4 0.86, and the program of this copy. No product file was changed. `tests/test_ci_findings.py` and `tests/test_ci_probe3.py` assert F-CI-01 to F-CI-04 **as built**, so a repair turns them red. `tests/test_ci_probe.py`, `_probe2`, `_probe4`, `_probe5` and `_probe6` mostly print; their results were read by me.

## Findings

### F-CI-01 · must · The label of a deleted coordination key stays in the offer, and nothing says so

- **Sentence.** Core §12.4, "What outlives deletion carries no payload" (DL2): "Every record that survives the deletion of the content it refers to (… tombstones, markers and receipts) holds identities, kinds, times and reason classes only: no payload text, names of the deleted content …". Core §12.3: deletion covers "every content-bearing representation".
- **Place.** `coordination._offer` stores the proposed key in the offer's result record. `purge._clean_fields` clears a result record only if `related_revisions` names a deleted revision. The offer's row names neither the record nor the key that came from it.
- **What happens.** A record is entered under the new key "Dismissal of Ms Zanzibar". (a) The owner deletes the record. The key entry with this label stays. Neither the preview nor `deletion_status` names the key. The key alone can be deleted too, but only by its identity, which no answer after the deletion of its last record gave in my probe. (b) The owner deletes the key as well. Both deletions reach `managed_complete` and report the surface `result_records` as `complete`. The offer still holds the label under a live key. No operation deletes an offer.
- **Proof.** `test_F_CI_01…`: the sealed rows were opened after both purges. `result_record` still held the label.
- **Smallest repair.** When a write uses an offer, add the new record and its key to the `related_revisions` of the offer. Clear the text of an offer that no write used after a stated time. Let the preview of a record name a key that would be left without a record.

### F-CI-02 · should, routed to D3 and D4 · The words of a search outlive the note they repeat, and cannot be deleted

- **Sentences.** Core §12.4 as above, for "release and processing records", and §5: query text is "not presumed public". Against them: annex R3 and D4 §5.2, §9.2 and reading R-43: "The plan keeps its query text" with "its ordinary protection and lifecycle". No text gives a plan a way to end.
- **Place.** `search.py`, the sealed `plan`; `purge._clean_fields` does not touch it; `deletion.KINDS` does not hold it.
- **What happens.** The owner searches for words of a note and then deletes the note. The deletion is `managed_complete`. The plan still holds the words, and `search{plan_ref}` sends them again. The plan cannot be a target of a deletion. The retained exceptions of `deletion_status` do not name plans.
- **Proof.** `test_F_CI_02…`.
- **Smallest repair.** A decision first: is a plan among the records that must hold no payload? If yes, purge clears the text of the plans whose releases carried a deleted revision. If no, D4 §12.6 and `deletion_status` name "the text of your own searches" among what stays.

### F-CI-03 · must · Enabling and disabling backup does not say what the owner is to be told

- **Sentences.** Core §12.7: "Without the recovery key no archive under it can be restored; with it, every such archive can be read. Both facts are stated to the owner when the method is enabled." And: the protection statement "is shown on the administrators' status surface, with every enable or disable, and before every restore". Core §13, recovery key lost: "as stated at enablement".
- **Place.** `archive.Kit.dumps`; `cli._backup` and `_set_backup`; `daemon.op_backup_config_set`; `restore_command._confirmed_selection`.
- **What happens.** The kit says that it opens every record of an archive, and to keep it offline. It does not say that archives cannot be restored without it. `upms backup enable`, `disable` and `disable-replica` print only a control identity and a revision number. An owner who turns off the last method is not told that nothing survives the loss of the machine. By reading: a restore shows the archive's dates and a warning, not the protection statement.
- **Proof.** `test_ci_probe3.py`: the command's own functions against a running service, all output kept.
- **Smallest repair.** One line in the kit: "Without this key, no archive made under it can be restored." Return the protection statement in the answer of `backup_config_set` and print it. Print it before a restore over a readable live instance.

### F-CI-04 · should · A coordination record found by its key does not show the key

- **Sentence.** Core §10.4.2 item 1, the layer `index`: per item "its handle, a short exact excerpt around the match, source class, attribution, status, why it matched".
- **Place.** `search.py`: `_coordination_population` matches key labels, identifier and value; the item carries only the value.
- **What happens.** The search `harbour gate` finds the commitment "closed until May". Data and text, in all three layers, show neither the label nor the key's identity, only "via original; matched lexical". The agent cannot see why the record matched or which subject it is about. `expand` gives the key in its data from `excerpt` on, but not in its text.
- **Proof.** `test_F_CI_04…`, and `test_ci_probe6.py` for the other reads. The overview shows the key.
- **Smallest repair.** Give the item the readable key (`Key.public()`), as the overview does, in data and text, counted as memory text. I-208 records the excerpt as built and not the missing key.

### F-CI-05 · should, by reading, routed to D4 · No access record for a restore, and D4 says two things

- **Sentence.** Core §12.4, "Backups": "restore access is protected and produces access records".
- **Place.** `recovery_log.py` reserves the kind `access_record`; no code writes it. `restore_record` holds times, positions and the class of fault, not who restored. A test restore reads the whole archive and leaves no record.
- **What happens.** D4 §1.2 leaves out access-record surfaces "beyond what restore needs", so something should be built. D4 §14.1 says that access records "do not occur in this slice". Core §16 gives access records to Slice 1a-team.
- **Smallest repair.** One sentence in D4 §14.1: the restore record stands for the access record in this slice, or it does not. With one owner the loss is small.

## Notes, not counted

- **N-CI-1.** Amendment 1, question 1: "While opening is blocked, show the elapsed wait and an authorized reason". Search and history show both. `upms status` shows the number and the reasons, as D4 §12.5 asks, without the time (`opening.status`; by reading).
- **N-CI-2.** The preview for a corrected text's replacement does not mention that the earlier wording stays in the history. A selection by `logical_id` takes every revision, as core §12.5 asks.
- **N-CI-3.** `barrier_epoch` of core §10.3 is always `null` in the answers of `search` and `expand`, with no word on why.
- **N-CI-4, before a second human.** `upms status` shows a second human the identities of all scopes and the total of waiting spans of others. A second human with `write` on a scope of another owner is refused (`capture._authorize`), although core §7.3.3 allows it. The database admits one human (`principal_one_human`), so neither can occur in this slice.

## Sections

| Section | State | How checked |
| --- | --- | --- |
| Core §12.4: what remains after a deletion | F-CI-01, F-CI-02 | probe: every table searched for marker words in plain rows; plans, results, keys and controls opened. The recovery log held none |
| Core §12.4: access records of a restore | F-CI-05 | reading; no restore was run |
| Core §12.5: every revision of an event | conforms; N-CI-2 | probe |
| Core §12.7 as amended | F-CI-03; triggers, targets, copies and unproven restore not compared again | probe; CD covers D4's side |
| Amendment 1, question 1 | conforms; N-CI-1 | reading; the existing module `test_opening` (W93) passed |
| Amendment 1, question 2 (changed by Amendment 11) | not reached | text read only |
| Amendment 1, questions 3 and 4 | not in use by the index of authority; not compared | – |
| Amendment 1, question 5: hidden changes, the two sentences, the refusal of a write | conforms | the existing module `test_hidden_changes` (W64, W75 to W77) passed; both sentences or one seen as asked in own probes |
| Core §7.3.4, AC1, AC7: a second human in one tenant | conforms for reads and refusals; N-CI-4 | probe: see below |
| Core §7.3.4: an agent principal, an agent of another user as principal, groups | not reached | the slice has no such principal; the second human's agent session was probed |
| Core §10.1 | conforms for eligibility, equal refusals and opaque tokens; cache identity not reached | probe |
| Core §10.3, each field | every field is present in `search` and `expand`; N-CI-3 | probe. History, overview and discover have forms of their own in D4 |
| Core §10.4.2 item 2 | three parts present; bounds and zero allowance not tested again (CB) | probe of the form |
| Core §10.4.2 item 4: writes echo nothing | conforms | probe: 14 accepted and refused writes, none repeats the marker word |
| Core §10.4.2 item 6: the procedure | conforms in content; it is well under 1,000 tokens | reading |
| Core §13 | recovery key lost: F-CI-03; the other rows not reached beyond CF | no fault injected |
| D1 F-1, F-43, F-46.2, F-50, F-52, Definition 16.10 | conforms in the cases probed | probe: a reported decision keeps "reported"; a rendering stands with its original and "unconfirmed"; two equal notes are two items |
| D1 F-45 | no false absence seen; a stated absence was not produced | probe: no absence is stated while similarity is not evaluated, which is narrower than F-45 asks and allowed by it |
| D1 F-53 | conforms for the target set of the preview | probe; CD |
| D1 F-44, F-49, F-51, F-54, P2 | not reached | text read (P2 not) |

**The second human.** The probe dropped the database's rule of one human and added a second one with a scope and a session. The first human then saved, corrected, deleted, coordinated and saved a checkpoint. The second human's overview, context, discovery and search did not change, times and opaque tokens aside. With eight kinds of real identities of the first human, 31 calls gave the same answers as with an invented one, for the command line and the agent. A record of the second human in the first one's scope was readable to its owner without `read`; the neighbours were not. The first human, with an empty owner entry, still read their own records (AC7). Reply times were not measured.

## Accepted D1 and D2 authority

- No finding rests on a consequential judgment from D1 or D2. F-CI-04 is near Definition 16.2 (route match), F-CI-02 near annex R3.
- **Searched** by keyword: the README's readings and limits, the semantic history, the reviews of December 2026, the reports CA to CH. **Found:** I-120 (what a refused duplicate key tells; settled by D-205 A10), SC-I10B-02 and R-43 (request text; near F-CI-02), D-209 (F-46.3), Amendment 1 question 5 against F-46.2. None records F-CI-01 to F-CI-04.
- **Not reached:** Gate B's records, older reviews beyond the keywords, files outside the active workplans.

## Null envelope and variants

"Conforms" holds only for the operation and the way named: synthetic data, one tenant, a stand-in for the token counter, no embedding model bound, no replica, no restore, no fault. The two existing modules ran together: 88 tests, one skipped, the rest passed. No variants of a method were evaluated. The probes were corrected several times for mistakes of their own (arguments, normalizing of times and tokens); each was then run again, and no differing result was dropped.
