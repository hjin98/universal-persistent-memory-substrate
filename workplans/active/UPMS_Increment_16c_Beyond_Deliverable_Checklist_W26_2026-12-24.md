# UPMS increment 16c · Checklist of surfaces beyond the deliverable (case W-26)

24 December 2026 · SSDP 7.2.1 · D4 evidence · **Prepared by Claude (AI, Opus 5.6); not reviewed; closes no case**

W-26 asks that every surface that D1 §11 marks as beyond the deliverable is not built, apart from the three that the owner accepted. The code is that of commit `c3a776c`.

## 1. Result

D1 §11 names 16 surfaces, counted as in section 4. All 16 carry the mark "beyond the requested deliverable".

| Result | Count | Surfaces |
| --- | --- | --- |
| Accepted by D-123 and built | 3 | 7 (only `reported` and `recorded`), 11, 14 |
| Not built, no trace in the product | 6 | 6, 9, 10, 13, 15, 16 |
| Not built, but the product has a neighbouring field or name | 6 | 1, 2, 3, 4, 5, 12 |
| Not built in the form the core defines, but **the product shows something close to it** | 1 | 8, deletion and withdrawal markers (F-W26-01) |

**I found no surface that is built without acceptance, if a reviewer agrees with my reading of surface 8.** The parts of surface 7 that the owner did not accept are not built.

## 2. Findings

| ID | Finding | Owner |
| --- | --- | --- |
| **F-W26-01** | **The product tells a reader that a record was deleted.** `get_history` gives a deleted revision the status `deleted`, with the state and time of the deletion. Notes, checkpoints, evidence links and decisions show "input deleted". This is not the marker of core §12.3, which stands in place of another person's record and names the kind, author, curator, date and reason. No code writes such a marker, and D4 §1.2 leaves deletion markers to Slice 1a-team. D4 §§10.8, 12.6 and 21 and core T03(a) call for what is built. But D1 §11 says only "deletion and withdrawal markers", and D-123 does not name them. A reviewer should confirm the reading; the owner may want one sentence that draws the line | D1 text owner; owner |
| **F-W26-02** | **The answer format has fields for surfaces that are not built.** `standing_ref`, `applicable_objection_refs`, `review_obligation_refs`, `impact_pending` and `objection_coverage` are always empty, `null` or "not evaluated". Core §10.3 and annex R4 define these fields, and D4 §10.5 fixes `objection_coverage` as `null`. One value is firmer than its basis: `expand` reports `deletion_markers` as exactly 0, while `search` reports "not evaluated". No code counts markers. The 0 is true today, because no marker can exist. Low | Implementation |
| **F-W26-03** | **Restore texts name objections.** The restore warning, one restore coverage line and the backup statement say that "restrictive controls and objections" may be lost. This slice has no objections. The words come from core §12.7. They state no objection coverage, so I do not count them as surface 12. Low | D4 owner |
| **F-W26-04** | **The existing test is weak.** `Structural.test_S8_W26_unaccepted_d1_inspection_surfaces_have_no_product_fields` (`tests/test_increment16c8a.py`) looks for 14 exact strings in the Python files. It would miss the same surface under another name. It does not look at the SQL files. It has no string for participant-visible fields, for the shared-copy form or for deletion markers. It cannot replace this checklist | Implementation |
| **F-W26-05** | **A stale citation.** Evidence S-8 cites "D1 1.20 §11". The binding text is D1 1.22. The paragraph is the same, byte for byte, in D1 1.20, 1.21 and 1.22, so nothing changes | Evidence owner, next revision |

## 3. Texts and places

### 3.1 Texts used

I computed each SHA-256. The first five agree with their owner records. The last is an owner record itself.

| Text | SHA-256 | Owner record |
| --- | --- | --- |
| D1 formulation 1.22, §11 (line 610) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | ratification of 9 November 2026 |
| D3 architecture core 6.34, §§12.3, 17.2 | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | D-208 |
| Retrieval-and-scale annex 6.32, R4 | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` | D-206 |
| D4 specification 0.85, §§1.2, 10.5, 12.1, 12.6, 21 | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | D-209 |
| Evidence specification 1.89, S-8 and W-26 | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | D-209 |
| `UPMS_Owner_Decisions_Gate0_2026-11-06.md`, D-123 | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` | itself |

Amendments 1 to 6 add none of the surfaces of D1 §11.

D-123 accepts, for this slice: the restore coverage line; decision status limited to `reported` and `recorded` with their labels; and the "cites a withdrawn record" label. It says that the `validated` states, signatures and the late-objection delta stay unaccepted.

### 3.2 Where I looked

Run each command from the root of the repository, with GNU `grep`. In the tables, `\|` stands for a plain `|`.

| Key | Place | Command | Found |
| --- | --- | --- | --- |
| K1 | MCP tools | `PYTHONPATH=src python -c "from upms import mcp; print(sorted(t['name'] for t in mcp.TOOLS))"` (Python 3.12 with the project's packages) | 21 tools: `add_rendering`, `cancel_deletion`, `close_coordination`, `correct`, `delete_confirm`, `delete_preview`, `deletion_status`, `discover`, `expand`, `explain_access`, `get_context`, `get_evidence`, `get_history`, `get_overview`, `lift_suppression`, `record_coordination`, `redact`, `save_checkpoint`, `save_note`, `search`, `suppress`, each with the prefix `upms_` |
| K2 | MCP methods | `grep -n 'method == ' src/upms/mcp.py` | `initialize`, `ping`, `tools/list`, `prompts/list`, `prompts/get`, `tools/call`. No resources. One prompt, `upms_procedure` |
| K3 | Command line | `grep -nE 'for (command\|action) in\|add_parser\(' src/upms/cli.py` | `init`, `upgrade`, `add`, `save-checkpoint`, `record-coordination`, `close-coordination`, `correct`, `suppress`, `lift-suppression`, `redact`, `delete`, `cancel-deletion`, `deletion-status`, `deletion`, `overview`, `context`, `history`, `evidence`, `expand`, `search`, `discover`, `approve`, `set-session-grant`, `set-permissions`, `set-scope-config`, `add-restriction-tag`, `explain-access`, `config`, `ping`, `status`, `explain-capture`, `hostcheck`, `backup`, `restore`, `keys`, `rebuild` |
| K4 | Daemon operations | `sed -n '/^OPERATIONS = {/,/^}/p' src/upms/daemon.py` | 60 operations: those behind K1 and K3, and internal ones for indexing, sending and restore. An unknown one is refused with `unsupported_in_slice` |
| K5 | Stored tables | `grep -rhoE 'CREATE TABLE (canonical\|serving\|upms_meta\|upms_migration)\.[a-z0-9_]+' src/upms/db/migrations \| sort -u` | 71 tables. None for claims, questions, judgments, objections, assessments, fact checks, reviews, appointments or markers |
| K6 | Stored kinds | `grep -rnE -A4 'control_kind_check\|kind  *text NOT NULL CHECK' src/upms/db/migrations` | Record kinds: `event`, `rendering`, `coordination`, `key_registry_entry`, `control`, `processing`, `release`. Coordination kinds: `decision`, `commitment`, `blocker`, `ownership_claim`, `interface_agreement`. `decision_status` allows `reported` and `recorded` only |
| K7 | Configuration | `sed -n '/^_TOP = /,/^_PATHS/p' src/upms/config.py` | Paths, tenant, session binding, sizes, budgets, model folder, retrieval configuration and ordering. No switch for any surface |
| K8 | Words in the code | `grep -rniE 'TERM' src/upms --include=*.py --include=*.sql \| grep -v 'src/upms/gateb_'`, with the term of section 4 | see section 4 |

I left the `gateb_` files out of K8, because they manage the host installation and no memory. The folders `tools`, `probes` and `ops-draft` are not in the installed package (`pyproject.toml` packages `src` only).

## 4. The surfaces of D1 §11

Every surface has the mark "beyond the requested deliverable". K1 to K7 were checked for each. The table names what is special to it.

| No. | Surface (D1 §11) | What building it would look like | Term for K8 | What I found | Built? |
| --- | --- | --- | --- | --- | --- |
| 1 | Question pages and the understanding section | A tool or command that opens a question; question records; a page that lists positions and support | `question\|understanding` | Only the checkpoint's own text list `open_questions` (`checkpoint.py`, `overview.py`). The writer types it; it leads to no page | **No** |
| 2 | Standing report with its basis | A report or a field with the support state of a claim; claim and judgment records | `standing` | `standing_ref`, always `None` (`search.py`, `reads.py`). `record_coordination` refuses the kinds `claim`, `judgment` and `objection` | **No** |
| 3 | Fact-check results | A check operation; stored results; a verdict on an item | `fact.?check\|supported_by\|refuted` | Nothing. `assessments` is an empty list everywhere, and `answer_support` reports 0 assessed | **No** |
| 4 | Retraction impact view | An operation that lists what depends on a retracted item; review obligations | `impact\|review_obligation` | `impact_pending: not_evaluated` and an empty `review_obligation_refs`. A correction can be a retraction, and history shows it. No view lists its dependants. The deletion preview lists what a **deletion** affects; core §12.3 requires that, and it is another surface | **No** |
| 5 | Retention recommendation queue | A stored recommendation; a list to confirm; an archive act | `recommend` | Nothing. The column `archive_state` allows `archived`, but no code writes that value, and `search` refuses `archive_included: true`. "Retention" in the code means the lifetime of backup copies | **No** |
| 6 | Masked review packages and the block-and-return flow | An export with hidden authors; block and return states | `masked.?review\|review.?package\|block.?and.?return` | Nothing. `tools/study/reports.py` makes blind sheets for the judges of our own study. It is not in the package and touches no user's record | **No** |
| 7 | Decision status (`reported`, `recorded`, `validated`) with labels and late-objection delta | A status on each decision; signatures; "awaiting signatures"; a list of objections that came later | `validated\|awaiting\|signatur\|late.?objection` | **`reported` and `recorded` are built, with labels.** `validated` is refused with `validated_not_accepted` (`coordination.py`), and the table cannot store it. No decision signature, no waiting state, no delta. "Signature" elsewhere belongs to disable markers and upgrade images. `finalization`, `override` and `resolution` are refused as kinds | **Accepted part only** (D-123) |
| 8 | Deletion and withdrawal markers | A stored or computed notice in place of a deleted or withdrawn record, with kind, author, curator, date and reason | `marker`; then `"deleted"\|input deleted` | No such notice, table or operation. The log reserves the word `marker` and refuses it. **Close to it:** status `deleted` with the state and time of the deletion in `get_history` (`history.py`), and "input deleted" (`coordination.py`, `checkpoint.py`, `history.py`, `deletion.py`). A coordination record can have the status `withdrawn`, which its author sets. Other "markers" in the code are signed files of the backup and restore | **Not in the form of core §12.3; see F-W26-01** |
| 9 | Participant-visible fields of anonymous-review records | Review records with pseudonyms and a view for each participant | `anonym\|participant` | Nothing | **No** |
| 10 | "Target withdrawn, not re-examined" state | A state on objections, shown on markers and question pages | `re.?examin` | Nothing. There are no objections and no question pages | **No** |
| 11 | Restore coverage line | A line in answers that names the gap of a restore | `may be missing`; `gap_lines` | **Built** in `restore_coverage.py`. Search, `discover`, history, overview, `expand` and the status show it | **Yes, accepted** (D-123) |
| 12 | Objection coverage statement | A sentence that says which objections the reader may not see | `objection` | The field `objection_coverage` is always `null`, as D4 §10.5 requires. No text states objection coverage. The restore texts name objections (F-W26-03) | **No** |
| 13 | Its shared-copy form | The same sentence on a copy in another scope | `objection`; `shar(e\|ed\|ing)` | Nothing. There is no sharing: `scope_type` allows `personal` only | **No** |
| 14 | "Cites a withdrawn record" label | A label on a decision whose basis was withdrawn or retracted | `cites a withdrawn` | **Built** in `coordination.py`, function `_decision_labels` | **Yes, accepted** (D-123) |
| 15 | "Resolved by assessment at" target label | A label on an objection's target after a resolution | `resolved.?by\|dispute` | Nothing | **No** |
| 16 | Appointment-refusal warning to critics | A warning before an anonymous critique is written | `appoint\|critic` | Nothing. There is no anonymous writing | **No** |

**Labels of surface 7.** Besides "cites a withdrawn record", decisions show "cites an interpretation", "input deleted" and "evidential routes: none recorded in Slice 1". D4 §12.1 requires the first as check 2 and the last as check 3. D-123 accepts the two states "with their labels" and does not list the labels. I read these as included.

**What D1 puts inside the deliverable.** The plan, the coverage and the support state of every answer (D1 §11, last sentence; D-104, D-110) are not checked here.

## 5. Tests that support this

I read these tests. I ran none.

| Test | What it shows |
| --- | --- |
| `DecisionIntegrity.test_X19_DEC0_…` and `test_DEC0_prohibited_requests_…` in `tests/test_coordination.py` | `validated` and the kinds of later slices are refused, and no row is stored |
| `RoundTwoProcesses.test_SLICE1_real_cli_refuses_validated_decision_…` in `tests/test_increment16c6c_db.py` | The same through the real command |
| `DecisionIntegrity.test_DEC1_interpretation_and_later_withdrawal_labels` in `tests/test_coordination.py` | The accepted label |
| `RetrievalRules.test_X24_language_coverage_and_no_objection_projection` in `tests/test_increment16c6a_db.py` | `objection_coverage` stays `null` |
| `CaptureTime.test_S8_r2_overview_has_no_user_visible_late_objection_history` in `tests/test_increment16c8a_db.py` | One string is absent from the overview |
| `Structural.test_S8_W26_…` in `tests/test_increment16c8a.py` | 14 strings are absent from the Python files (F-W26-04) |

## 6. Required statements

- **Material findings.** F-W26-01 to F-W26-05. I launched no agents. The searches gave no other finding.
- **Null envelope.** I reviewed gate evidence and produced no realized result. Examined: K1 to K8; the code around each hit in `coordination.py`, `history.py`, `reads.py`, `search.py`, `overview.py`, `restore_coverage.py` and `recovery_log.py`. Not examined: the running product and its real output; the `gateb_` files beyond their purpose; the texts that the command line prints, except by search; every migration line by line.
- **Variants.** One classification. After seeing the results I split "not built" into three groups, so that neighbouring fields and surface 8 stay visible. No surface changed between built and not built.
- **Tensions with D1.** This checklist relies on D1 1.22 §11. I searched `workplans/active` of this commit and of the main checkout, and `history/SEMANTIC_EVOLUTION.md`, for "SERIOUS CHALLENGE", "tension", "SC-G0-01" and "§11". I could not reach GitHub issues, and I searched no other branch. Found: **SC-G0-01**, raised by Codex (AI) in the first review of the Gate 0 package. It binds D1 1.20 §11 against core 6.21: the core required three surfaces that D1 marked as not accepted. The owner's decision D-123 closes it for these three surfaces. F-W26-01 is my own and new. It concerns the same paragraph, and nobody has reviewed it.
