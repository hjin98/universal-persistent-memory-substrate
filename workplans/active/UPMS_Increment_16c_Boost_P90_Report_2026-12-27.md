# Piece P90: the label of a deleted key, the protection statement, keys in search results

**Author:** Claude (AI, Opus 5.6). This is a builder's report. It accepts nothing. The outside review is still to come.
**Texts:** D4 0.86 and evidence 1.90 (D-242), core 6.34. **Findings:** F-CI-01, F-CI-03 and F-CI-04 of `UPMS_Increment_16c_D4_0_86_Conformity_CI_Claude_2026-12-27.md`. I first tested each on the unchanged tree. All three are right.
**SSDP version:** none is named, so 7.2.1. No contract change, no schema step.

## 1. F-CI-01: the label in the offer (repaired)

**What was wrong.** A key offer stands in a result record. The record listed only the open records that it names. It did not list the record and key that the write then created. So the deletion of both left the label there, while the status said `result_records: complete`. D4 §6.2 says that deleted content leaves the result record too.

**What changed** (`coordination.py`, `committer.py`).

1. A write adds its record and its key to the list of the offer that it used. The existing purge then clears the offer.
2. An offer also lists the keys of the similar records that it names. Before, it listed the records only.
3. An offer reserves two random identities, and its first write takes them. So an archive from between the offer and the write already links the two. After a restore, the replayed deletion clears the offer, though the record and the key never existed there. A later write from the same offer gets new identities.

An offer is cleared as a whole when any record or key on its list is deleted. A repeated offer request then answers without text. A repeated write still answers with its identities.

| Case of the brief | Result |
|---|---|
| several offers and records for one key | all go with the key; each goes with its own record |
| offer that named existing keys and candidates | goes with each of them |
| refused write | changes nothing; the next write links |
| repeated offer request and write | no label after the deletion |
| replay and restore of an older archive | the label goes (test with a real archive and log) |
| offer released to an agent | its release row holds identities only |

**An offer that no write used: not built.** The texts state no end for it. No operation can delete it, and the status does not name it. Its label stays for good, also when a second offer with the same label was used and everything of that was deleted. Proposed words for D4 §12.1 (or §6.2):

> A key offer that no committed write has used ends 24 hours after its request (**initial default**). Its text is then cleared from its result record, and its identity stays. A later write that names it is refused as `not_found_or_unauthorized`. Until then `deletion_status` names unused key offers among the retained exceptions.

**Other cases that stay open.**

- Offers that were used before this change have no link. Existing stores keep those labels. A repair needs a step over old rows, which this piece may not add.
- A second write from one offer, or the reuse of a key that the offer does not name, is linked at the write only. If an archive was cut between, its copy of the offer is reached through the first write's identities or not at all.

## 2. The survey: where else text of a deleted content can stand

Method: I read the schema (all tables of `canonical`, `serving`, `upms_meta`) against `purge._clean_fields` and the status surfaces. I also ran a probe with 14 marker words in one store: notes, a rendering, a correction, three coordination records with their keys, offers and a search. After the deletion of all of it I looked at every row in the clear, at every row sealed under its unit's key, at the recovery log and at the payload files. Two places still held markers: the unused offer and the search plan. The probe held no checkpoint, since its save was refused for my wrong arguments; a checkpoint is an event, and its row goes the same way.

| Place | Holds | Verdict |
|---|---|---|
| `result_record.sealed` (offers) | key text | repaired for used offers; unused ones open (section 1) |
| `result_record.sealed` (previews, receipts, others) | titles of the targets; identities | goes with its targets; existing rule |
| `result_record.receipt`, `deletion_receipt`, `deletion_binding` | identities, states, digests | no text |
| `plan.sealed` | the words of a search | **F-CI-02**, stays; for the owner, not touched |
| `plan.fields` | identities, times, classes; `channels` and `languages` as the caller typed them | no content of a record; part of F-CI-02 if a caller types words there |
| `event`, `span`, `opening`, `declaration`, `context_frame`, `rendering`, `coordination` | text, names, source identities, keyed terms | rows are deleted |
| `key_registry_entry` | label, identifier, system | emptied |
| `record`, `ancestry_edge`, `checkpoint_reference`, `coordination_action`, `control`, `tombstone` | identities, classes, tags, keyed ingestion identity | no text; named as retained in the status |
| `control.sealed`, `open_span` | never written; a view | nothing |
| `release`, `release_right`, `task_allowance` | identities, sizes, keyed task name; rows from before the keyed form hold the plain task name | no text in new rows; old rows see below |
| `retrieval_escalation.state` | arguments from a fixed list, identities and numbers | no text |
| `processing`, `input_manifest` | identities, versions, field names, reasons | no text |
| `deletion`, `deletion_unit` | identities, selection, states | no text |
| `idempotency` | keyed digests | no text |
| `outbox`, `outbox_done`, `hub_change`, `segment` | identities, positions, versions | no text |
| `serving.hub_line` | title of an event, sealed under the scope's key | deleted; surface `hubs` |
| overview lines | built at each read from canonical rows | nothing is stored |
| `serving.e1_body`, `e2_body`, `a_body` | keyed terms, vectors | rewritten or dropped; surfaces `E1`, `E2`, `A` |
| `serving.a_label`, `a_unprocessed`, `index_retry` | vectors of a label; identities and reasons | deleted |
| `upms_meta.lifecycle_stage` | staged correction text | deleted |
| `scope`, `session`, `principal`, `*_config`, `backup_*`, `restore_*`, `unresolved_copy`, `archive_*` | settings, names of targets and services | not content of a record |
| payload files, staging | text, encrypted | removed; surfaces `payload`, `staging` |
| recovery log, `upmsd` standard error | identities, digests, codes | no text found |

The statement rests on reading for the rows with scope keys (hubs, E1, E2, A, label vectors): my probe store had none of them. Their removal is checked by the existing test of the live surfaces in `test_contained_restore_db`.

**Small finding.** `delivery.allowance` still reads release and allowance rows under the old plain name `task:<name>`. A store from before the keyed form keeps such task names in the clear, and no deletion reaches them. This is by reading only. It belongs to the owner's question about F-CI-02.

## 3. A key that is left without a record (not built)

The texts do not ask for it. Core §12.3 and D4 §12.6 list what a preview shows: the targets, authored descendants, records whose basis cites them, the fixed line and the token. A key is none of these. So I built nothing. Proposed words for D4 §12.6, Preview:

> For each coordination record among the targets whose key no other undeleted record uses, the preview names that key by identity and label, where the caller may read it, and says that the key stays unless it is deleted too.

## 4. F-CI-03: the protection statement (repaired)

- **The kit** has a new line: "Without it no archive under its recovery key can be restored." The other fact stood there already. A kit from before says only that it opens every record. It still reads, since the reader takes three named lines and passes over the rest. Both are tested.
- **Every command that changes the backup configuration** prints the server's answer with one more field, `protection`. It is the answer of `upms backup status`, asked after the change. If that second question fails, the command says that the change is saved and how to read the statement, and it ends with 0. The server's answer itself is unchanged, because a repeated request must return the saved one.
- **A restore over an instance** prints `{"protection": …}`. With `upmsd` running, this comes after the archive is confirmed and before the owner's credential is asked. With `upmsd` stopped, it comes after the credential, when the instance is open, and before the safety archive. If it cannot be read, the command says so and goes on, because a damaged instance must stay replaceable.

**Weak points.** With `upmsd` stopped there is no question between the statement and the work; the owner can only interrupt. A restore from a physical base backup (`physical_restore.py`) does not show the statement: it demands a stopped database, and starting it there is a larger change. Core §12.7 says "before every restore", so this part of F-CI-03 stays open.

## 5. F-CI-04: the key in a search result (repaired)

An item for a coordination record has a new field `key`, with the key's identity, labels, system and identifier. The text has a line `Key: …` with the same, without the identity. Records whose key the caller may not read are left out of the search, as before. The answer's release names the key, so a deletion of the key also stops an answer that was not yet sent.

**The bounds.** D4 §10.10 says that the memory text of a search answer "is each item's excerpt". So the key is in the structure part, under the class's structure limit and the task allowance. A label, an identifier and a system name have at most 256 characters each. **The cost:** the structure of a one-item answer measured about 2,350 to 2,400 of the 2,500 tokens that orientation allows, before this change. A key adds 40 to 170. So an orientation answer to an item with a long key can now come without the item, and offers the call with the class `recall` instead, as D4 §10.10 says. With labels of 256 characters this happens; with labels of 60 it still fitted, with little room. Under recall all records come. The tests check this.

**A tension for the owner.** D2 1.18 §2 defines content as the size of the memory text, and a label is text of memory. D4's sentence is narrower. So `max_content`, which bounds the memory text only, does not bound the shown key. I first counted the key as memory text. The existing test `test_TE_02` reads D4 word for word and refused that, rightly. If the owner wants the key under `max_content`, D4 §10.10 needs these words: "is each item's excerpt and, for a coordination record, its key".

**The same gap elsewhere.** A coordination hit in `get_context` has a fixed list of fields without the key. I read this in the code and left it alone, as the brief limits me to the search result.

## 6. Tests and planted faults

New: `tests/test_p90.py` and 19 planted faults with the prefix `p90_` in `tests/review_mutants.py`. One older planted fault (`c16c6c_offer_reference_ignored`) got a new anchor, since its line changed; its meaning is the same. The anchor check finds no invalid anchor.

All 19 planted faults fail, each at an assertion that the test was written for. In the first run one survived and five failed by an error instead of an assertion. I added one test (a reused key without open records), repaired two planted faults and made three assertions sharper, and ran those six again.

| Tests (sandbox, PostgreSQL over TCP) | Result |
|---|---|
| `test_p90` (final tree) | 16, OK |
| `test_coordination`, `test_deletion`, `test_archive_ops`, `test_backup` | 24, 99, 43, 148, OK |
| `test_increment10b_db`, `test_increment11e_repair_db`, `test_hidden_changes`, `test_increment16b_db`, `test_increment16c6a_db` | 61, 19, 55, 25, 84, OK |
| `test_search_waiting_db`, `test_gateb_routing` | 72 (1 skipped), 71, OK |
| `test_upgrade_serving`, `test_restore_assembly`, `test_cli` | 17 (5 skipped), 72 (34 skipped), 14 (8 skipped), OK |
| `test_increment11a_db`, `test_increment11e_db`, `test_p82`, `ArchiveRoundTrip` of `test_contained_restore_db` (again after the last code change) | 91, 19, 14, 1, OK |
| `test_contained_restore_db`, whole | 17, one failure (`test_TE_02`) with the first way to count; that test passes now, the other 16 passed |
| `test_p74`, `test_increment16c8a_db` | 19 and 47; 2 and 1 errors, all three "Operation not permitted" for a Unix socket |

Only the four suites in the row "again" and `test_p90` ran on the final `search.py`. The others ran while its last lines changed (the count, then the text line).

**To run outside, because the sandbox refuses Unix sockets:** `tests.test_cli.OwnerCLI` (it reads the output of a real `backup disable` and `backup retry`), `tests.test_p74.CaptureCuts`, and the 34 skipped tests of `tests.test_restore_assembly` (restores over a running and a stopped instance; some read single lines of the output). My own test of the restore order replaces the client, the instance and the safety archive by stand-ins. So the real path is not proved until those run.

## 7. Findings, limits and open points

**Material findings.** (a) An offer that no write used keeps its text for good; the texts say nothing. (b) Offers used before this change stay unlinked in existing stores. (c) A restore from a physical base backup shows no statement. (d) `get_context` hits show no key. (e) D2 §2 and D4 §10.10 define the memory text of a search answer with different width. (f) Old plain task names in release rows, by reading only. None is a SERIOUS CHALLENGE in my judgment; (a) and (e) need the owner's words.

**Null envelope.** Examined: used and unused offers, both deletion orders, repeated requests, one archive with a replayed log, the kit text, the configuration commands, the order of a restore's steps, search answers at three layers and two classes, sizes of a few answers. Not examined: a store with a replica, stores made by older code, the real restore over a running instance, the effect of the longer answers on agents, and speed. No scientific result was produced.

**Variants.** Two ways to count the key in a search answer (memory text, structure part). Lineage: both mine, one after the other, no earlier search known to me. Criterion: the ratified sentence of D4 §10.10, after an existing test failed on the first. For the other parts one variant each. The text line for the key was also shortened once, after I measured the sizes in section 5 (4 key lengths, 2 classes, old and new code, synthetic records).

**Accepted D1/D2 authority.** I relied on D2 1.18 §2 only for the tension in section 5. I searched D2 1.18, D4 0.86 (§§5.2, 10.5, 10.10 and its readings R-18 and R-33) and the owner's list for the next draft of D4. I found D-186 with R-33, which records that other operations still count whole texts; its asserter is the D4 author, under the owner's decision D-186. I did not search the older review records or other branches. No recorded tension names keys.

## 8. Changed files

| File | SHA-256 |
|---|---|
| `src/upms/README.md` | `8a3ea58f702737dd948fc6703ae324c82673f0b40ea6ecd6e24b410e09c6db5e` |
| `src/upms/archive.py` | `f5fafbb2adf5d7077e2789de01197507ce69b24cc57f0d31bacf798709ec818d` |
| `src/upms/cli.py` | `0367b7e4dea42e360186005930352bf6e0cfd9a5c0c5914256bbe89ecd2012f2` |
| `src/upms/committer.py` | `ee27ac180e475b0aee5e1f23aa7b1a3dbfe9437c4a6114a7b879542c7c64413f` |
| `src/upms/coordination.py` | `ed4406b37d137cff6b0314e3324ad0e8069c8f5aeab82e50adb9c5083f1d6617` |
| `src/upms/restore_command.py` | `5137ec7d9bcb367b79610b75c86e9534235788aae4979eebcff9846e43b6aec8` |
| `src/upms/search.py` | `54f49a97638370aa8c0d1207114f9923674c4a69d41f8eae16119620c7c08c76` |
| `tests/review_mutants.py` | `eb0342afe36997549cc690136da2dc657c51f6930c45461c5c012943d005331c` |
| `tests/test_p90.py` | `b3abbb9f11960a5cc49603c35529a4cb9e65bf7f50d9c5aaeb50eb09a67197ed` |
