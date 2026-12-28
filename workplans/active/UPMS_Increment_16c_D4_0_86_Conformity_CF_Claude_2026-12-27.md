# UPMS increment 16c: the core 6.34 and D1 1.22 beside the program, piece CF

Date: 27 December 2026. Author: Claude (Opus 5.6). Governing method: SSDP 7.2.1.

**Status.** Written by an agent of the same model family as the authors of the texts and the program. This is not an independent review and accepts nothing.

**Result.** Two findings of class *must*, both proven. One of them is a SERIOUS CHALLENGE between D4 and the core. Three findings of class *should*: one proven, two by reading. The table below names what was not reached.

**Inputs.** Core 6.34 with Amendment 1 (draft 6, D-223), D1 1.22, D2 1.18 §7.3, D4 0.86, evidence 1.90 where cited, and the program of this copy (with P80, P81, P83 and P84). I looked at sentences that bind slice 1a-core and that D4 does not repeat, or repeats more narrowly. No product file was changed. The probes are in `tests/test_cf_probe.py`. They assert the behavior **as built**, so a repair turns them red. Three tests ran, all passed.

## Findings

### F-CF-01 · must · SERIOUS CHALLENGE to D4 · An owner who tags a record can never delete it

- **Sentence.** Core §12.3: "**Who may delete.** The owner of an item, with `write`". D4 §7.1 item 3 applies to every right: "the reader must satisfy every tag; unknown tag semantics deny".
- **Code.** `authz.TAG_SEMANTICS` is empty, so every tag denies everyone. `authz.rights_on` then returns no rights at all, `w` included. `deletion._confirmation_rights` and `lifecycle._authorized` rest on the same test. No operation removes a tag.
- **What happens.** The owner tags an own note with `add-restriction-tag`, for example `embargo`. From then on `delete_preview`, `redact`, `correct` and `suppress` answer the owner `not_found_or_unauthorized`, also on the direct route. A deletion by the tag is refused `plan_invalid{deletion_tag}`. A deletion of the whole scope leaves the note out and does not name it; the preview has only its fixed line "records you cannot see may depend on this". The text stays stored for good. The command says nothing of this beforehand.
- **Proof.** `test_f1_the_owner_cannot_delete_an_own_tagged_record`. Its control: the same preview is granted before the tag.
- **What is not challenged.** That the owner cannot *read* the note agrees with core §7.4 ("every reader … must satisfy"). But Amendment 1, question 5, told the owner "You can mark a record so that an agent may not read it". It did not say that the owner loses the record too.
- **Route.** D4 §7.1 and §12.6. The program follows D4, so it must not be patched first. If the owner is to read a tagged record or take a tag back, that is a question for D3 (core §7.4; §14.2: "no record-level declassification").
- **Smallest repair.** D4 §7.1: a tag does not take from the owner, on the direct route, the right to delete an own record. The preview names it by identity and kind, without text. Then the same exception in `delete_preview` and `delete_confirm`. Until then, a warning in the help of `add-restriction-tag` and in the README.
- **Known before?** The README and the reviews say that every tag denies (SC-I10B-04 for the processor). I found no record of the consequence for deletion.

### F-CF-02 · must · A continued task silently loses the references that are not record identities

- **Sentence.** Core §10.5.1, task checkpoints: "Objective, confirmed work with evidence, decisions, open questions, obligations, blockers, artifacts, next steps". Core §10.5.2: exact projections "faithfully show recorded state". D4 §12.2 names `artifact_refs[]` and the other lists and does not limit them to record identities.
- **Code.** `checkpoint._shown`, inner function `shown`: a reference that is neither a readable nor a deleted record is dropped. `checkpoint.prefix` accepts any text.
- **What happens.** An agent saves `artifact_refs: ["src/pump/controller.py", "commit 3d58c86"]`, `decision_refs: ["ADR-7"]` and the evidence `"CI run 812"`. The save succeeds without a hint. `get_context` then shows empty lists, to the agent and to the owner, and says nothing of an omission. The next session does not learn which files the work is about. `expand` of the checkpoint still shows the references, but nothing points there. The tool schema does not say that only record identities count.
- **Proof.** `test_f2_references_that_name_no_record_leave_the_continuation`.
- **Smallest repair.** In `shown`, keep a reference that does not have the form of a record identity, as the author's own text, rendered like the other authored fields. The reader can read the checkpoint, so nothing new is disclosed. An unreadable or unknown identity stays left out, as D4 §11.2 asks. `confirmed_work` with only such evidence stays "claimed by". The model `tests/reference_overview.py` has the same function and must follow.

### F-CF-03 · should · Nothing happens when the store passes the size for which it is qualified

- **Sentence.** Core §14.2, corpus envelope: "100,000 live event revisions; 1 million live canonical records; 10 GiB protected payloads; beyond this, backpressure, archive review and requalification".
- **Code.** `resources.live_inventory` is the only use of the two limits, for the status. The third, 1 million records, appears nowhere. D4 §16 has no row for the envelope, and D4 §20 asks only for the number "beside its bound".
- **What happens.** With the limits lowered to 1, notes are still taken, and the status shows 4 beside 1 without a warning.
- **Proof.** `test_f3_a_store_beyond_the_envelope_takes_more_and_does_not_warn`.
- **Smallest repair.** Route to D4 §16: say what "backpressure" means here. I propose a warning in the status from the bound on, and the count of live records. To refuse saves would need the owner's word.

### F-CF-04 · should, by reading · No daily processing limit exists

- **Sentence.** Core §14.2: "100 model calls and 1 million input+output tokens per principal per day". D2 1.18 §7.3: internal tokens "also stay within the principal's daily processing limits". Core §13: processing budget exhausted means backpressure.
- **Code.** A search over the program finds no daily count of calls or tokens. `search._query_vector` checks only the cap of the one request. D4 0.86 does not name the limit.
- **What happens.** Queries and embedding jobs run without a daily bound. With only local processors bound (profile 0.60), this costs computing time, not money.
- **Smallest repair.** Route to D3 and D2, not to the code: a limit of 100 calls a day, taken literally, would stop ordinary search and indexing. The likely repair is to say that the row binds external or paid processors only.

### F-CF-05 · should, by reading · The database log has no end

- **Sentence.** Core §14.2: "Content-free operational logs | 14 days".
- **Code.** `daemon.pg_start` starts PostgreSQL with `-l` and the file `pg.log` in the data folder. No option turns on rotation, and nothing in the program shortens or removes the file. D4 and profile 0.60 do not name the 14 days.
- **What happens.** The file grows for the life of the instance and counts against its allocation. I did not check whether PostgreSQL can write content there.
- **Smallest repair.** Rotate at start and daily, keep 14 days; or state in D4 that the host's log service owns this.

## What was looked at

| Place | State | How |
| --- | --- | --- |
| Core §4.3, T25(a): forged `source_class`, `source_classes`, `owner`, `author`, `admission`, `home_scope` | conforms | probe on `save_note` only: `plan_invalid` |
| Core §5.9: share of `und` and spread of confidence in the coverage | conforms | probe: `und_share`, `confidence_range` |
| Core §6.6: suppression | conforms with D4 §12.4 | reading; F-CC-02 not repeated |
| Core §6.9, §10.5.1: the sentence on conflict detection | conforms | reading: L0, and every overview or context page with coordination rows |
| Core §6.9: two open ownership claims; claimed and shown completion | conforms | reading |
| Core §7.3.3: a session with `write` and without `read` | conforms for eight operations | probe: no text of others in any reply |
| Core §7.4: tags | F-CF-01 | probe |
| Core §8.2, F5: exposure of later writes | conforms | reading: capture, coordination, correction, controls |
| Core §8.4: manifest before a model call | conforms with D4 §9.2, which exempts the text of a request | reading |
| Core §8.6: growth and quota | conforms | reading |
| Core §10.5.1 to 10.5.3, 10.5.5: checkpoint, "input deleted" | F-CF-02; "input deleted" conforms | probe; existing test T84 |
| Core §12.3: who may delete, the fixed line of the preview | F-CF-01; the line conforms | probe |
| Core §13: failure rows | partly | reading against D4; no fault was injected |
| Core §14.2: limits | F-CF-03 to -05 | probe and reading |
| Amendment 1, questions 1 to 5 | text read; not compared with the program rule by rule | not reached |
| Core §§10.1, 10.3 (each field), 10.4.2 items 2, 4 and 6 | not reached | |
| Core §12.4: what remains after a deletion, access records for a restore; §12.7 as amended | not reached | CD covers D4's side |
| Core §7.3.4, AC7 with several principals | not reached | the slice has one owner |
| D1 F-1, P2, F-43 to F-46, F-49 to F-51, F-53, F-54, Definition 16.10 | text read; not tested against the program | not reached |

A cited record that the reader may no longer read also leaves the checkpoint's lists without a mark (probe, not kept as a test). D4 §11.2 asks for this ("equals the same assembly without the other sources"). Core §10.3 allows "private source" there but does not demand it. I do not count it as a finding.

## Accepted D1 and D2 authority

- **D2.** Only F-CF-04 rests on it. I searched the decision and review records for the daily limit. Found: an early review of core 6.1 (R-11) asks who is charged in an anonymous session; nothing on local processors. Also found: SC-I10B-02, on model calls for the text of a request, which D4 §9.2 settles.
- **D1.** No finding rests on it. Found: D-209, the reading of F-46.3 for unprocessed spans; Amendment 1, question 5, against F-46.2. Neither changes a finding.
- **Not reached:** the review records of Gate B, and files outside the active workplans.
- For the tag: SC-I10B-04 and D-205 A8 (processors and index entries), SC-I13A-A01 (hidden keys). None treats the owner's deletion.

## Null envelope and variants

"No finding" in the table holds only for the operation and the way of checking named there: one synthetic tenant, one owner, small data, no model bound, no faults, no replica, no restore. It does not cover the parts marked as not reached. No variants were evaluated: the probes were first run as printing scripts and then written as assertions of the same behavior.
