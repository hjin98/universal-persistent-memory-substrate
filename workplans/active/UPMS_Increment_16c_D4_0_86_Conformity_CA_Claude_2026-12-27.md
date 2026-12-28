# Increment 16c: conformity of the program with D4 0.86, sections 3 to 9 (piece CA)

**Date:** 27 December 2026. **Author:** Claude Opus 5.6, the model family that wrote text and program. This is **not an independent review**.
**Compared:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md`, §§3 to 9, with program state F167 (own copy; the product was not changed).
**Probes:** `tests/probe_ca.py`, `probe_ca2.py`, `probe_ca3.py` and `probe_ca4.py` in this copy. They print what the program does and assert nothing. Database, daemon and `upms-mcp` server objects are the program's own. The connections run in process, because the sandbox has no Unix sockets.

## 1. Findings

**Result: two `must`, two `should`, two notes.**

### F-CA-01 · must · A credential in a declaration is stored by three of the capture paths

- **Sentence.** §8.2 step 2: "A match rejects the capture with `never_store_match{category}`". The section is the pipeline of every capture; §5.2 makes `mention` and `term` protected content of it.
- **Code.** `capture._capture` (`src/upms/capture.py`, about line 686) calls `_capture_metadata`, which screens the declarations, only `if checkpoint_task is not None or frame is not None`. So `save_note`, `capture_direct` and `add_rendering` screen their text (and a rendering's `basis`), and never the declarations.
- **What happens.** A term or mention shaped like an AWS access key is accepted and stored. The same string in the note's text is refused.
- **Proof.** `probe_ca.Probe.test_c1_never_store`, run twice with the same outcome (the last row once):

| Path | Key-shaped string in | Outcome |
| --- | --- | --- |
| `save_note` | text | `never_store_match{aws_access_key_id}` |
| `save_note` | `term`; `mention` | saved; the sealed declaration, opened again, holds the string |
| `capture_direct` | `term`; `mention` | committed |
| `add_rendering` | `term` | committed |
| `record_coordination`, `save_checkpoint` | `term` | `never_store_match{aws_access_key_id}` |

- **By reading only.** The stored term then goes into E2 like every declared term (`e2._declaration`, `e2.sources`). It is sealed at rest, so this is storage against the rule, not plaintext on disk.
- **Smallest repair.** Call `_capture_metadata(declarations, frame)` on every path of `_capture`.

### F-CA-02 · must · One malformed string or mention ends the agent's memory server instead of being refused

- **Sentence.** §8.2 step 1: "Invalid UTF-8 … returns `capture_rejected{reason}` before anything is stored."
- **Code and what happens.** Two causes, one effect: `upms-mcp` exits with code 2 and writes no answer.
  1. *Half of a surrogate pair* (JSON `"\ud83d"`, a cut emoji) in any tool argument. `protocol.encode_frame` raises `UnicodeEncodeError` in `upms-mcp`. That is a `ValueError`, and `mcp.Server._call` treats it as a lost connection. For `save_note`, `daemon._save_agent_text` has the same gap (`text.encode("utf-8")`); `capture_direct` checks it (`_text_bytes`) and refuses rightly.
  2. *A `mention` that is no string*, for example `5`, in `save_note` or `capture_direct`. The daemon checks only that each declaration is an object. `capture.mention_words` raises `AttributeError`, `Daemon.serve` logs `internal_error` and closes the connection. The tool schema gives `mention` no type.
- **Proof.** `test_c3_mcp`: `upms_save_note`, `upms_search` and `upms_record_coordination` with a cut emoji, and `upms_save_note` with `mention: 5`, each end in exit 2 without an answer; the control note is answered. The client there is a stand-in that uses the real frame encoding and turns the daemon's exception into a closed connection. `test_c2_wire` shows that the real `Daemon.serve` does so: after the note it logs `internal_error kind=AttributeError site=upms.capture:1032`, and a following `ping` gets no reply.
- **How likely.** Rare. It is `must` by the brief's rule, because a sentence in force is broken and the agent loses its memory tools until its client starts the server again.
- **Smallest repair.** Refuse unencodable arguments in `upms-mcp` before the call, and in the daemon parse the declarations of `save_note`, `capture_direct` and `add_rendering` with `capture.parse_declarations` and check the note's text as `_text_bytes` does.
- **Extent.** `probe_ca3` put 20 odd values into every listed argument of 24 calls. For agent tools only `save_note` text and `search` `query_text` raised. The owner's commands `set_session_grant`, `set_permissions`, `set_scope_config` and `add_restriction_tag` also raise in the daemon on a fraction or a lone surrogate (`canonical.py`). This list is a lower bound: some calls had a wrong base argument (`get_history`, `get_evidence` and `search` among them) and were refused early, so later code was not reached. Fields inside a declaration were varied by `test_c2_malformed`.

### F-CA-03 · should · Declarations that say nothing, or contradict themselves, are saved as given

- **Sentences.** §8.4: "an explicit empty declaration, a `declarations` list holding exactly one entry of kind `none`"; §5.2, row `declaration`.
- **Code.** The same missing call as in F-CA-01; `_capture_metadata` also holds the checks of form.
- **What happens.** `save_note` and `capture_direct` accept an `index_term` without a `term`, and an unknown field beside a good one, which is dropped in silence. `capture_direct` also accepts `none` beside another entry. A note with a misspelt `term` is acknowledged with `declarations: 1`, and nothing can be found by it. The index is not harmed: `e2.sources` skips a term that is no string (by reading).
- **Proof.** `test_c2_malformed`. **Smallest repair.** That of F-CA-01.

### F-CA-04 · should · `expand` refuses `min_position`

- **Sentence.** §6.4: "Targeted reads (`expand`, `get_history`) read canonical state at the latest commit position. … A caller may pass `min_position`; if the response cannot reflect it within the budget, it returns `position_unsatisfied` with the reached position."
- **What happens.** With a token that the program issued, `get_history`, `get_evidence` and `search` answer, and refuse a position ahead of the store with `position_unsatisfied`. `expand` answers `plan_invalid{argument}` in both cases, and so do `get_overview` and `get_context`. The reached position is called `position` by the two history reads and `reached` by `search`.
- **Proof.** `probe_ca4`. **Code.** `reads.check_args`; `history.get`; `search`.
- **Smallest repair.** Accept `min_position` in `expand` as `history.get` does, and use one field name; or let the owner narrow the sentence to the reads that take it.

### F-CA-05 · note, by reading · The words `language_processing: deferred` appear nowhere

§8.3 says that new spans in a contained scope "are tagged `und` with `language_processing: deferred`". The state exists (`span.language_deferred`, and `coverage.deferred_language` in the status), but the string is not in the source. `capture_direct` returns `language_tags: deferred_contained` instead. Smallest repair: one word in the text or in the reply.

### F-CA-06 · note, by reading · The never-store formats are not in the configuration

§8.2 step 2 says "credential-shaped tokens of the formats listed in configuration". They are constants (`capture.NEVER_STORE`: one private-key pattern and four token formats). The owner can see the categories with `upms explain-capture`, and cannot change them. Smallest repair: say "listed in the program", or read them from the configuration.

### Known, not reported again

A replacement text is one `und` span and is not identified again (README reading I-122, "remains open"). A search compares `min_position` only with the last commit (earlier audit, POS-1).

## 2. Subsections

"Read" = sentences compared with the code by reading. "Tests" = the existing modules named in section 3 passed. "Partly" says what was not reached.

| § | State | How checked |
| --- | --- | --- |
| 3.1 | conforms, partly | Read: processes, restart pause, end with the parent. Not run: a worker that ends over its leases |
| 3.2 | conforms, partly | Read; `probe_ca2` printed the roles and the worker's grants: no write on canonical tables, reads on named columns only. Socket modes by reading |
| 4.1 to 4.4 | conforms | Read; tests (sessions, credentials, authz, skeleton) |
| 5.1 | conforms | Read; the observed-time constraint printed |
| 5.2 | finding F-CA-03 | Constraints, unique keys and columns printed by `probe_ca2` and compared with the table |
| 5.3 | conforms | Read; kinds printed |
| 5.4 | conforms, partly | Read: table, reasons, warning text, mark, comparison, serving session. Tests: migrate, upgrade matrix. Not reached: the 40 upgrade and live-socket tests of section 3 |
| 6.1, 6.2 | conforms | Read; tests (capture, skeleton). The list of exempt commands was read, not probed |
| 6.3 | conforms | Read; tests (outbox) |
| 6.4 | finding F-CA-04 | `probe_ca4` |
| 7.1 to 7.3 | conforms | Read; tests (authz). Timing (§7.2) not measured |
| 8.1 | conforms | Read; tests (capture, session capture, skeleton) |
| 8.2 | findings F-CA-01, -02, -06 | Read; probes; tests (capture). Mirror and repair from an archive by reading only |
| 8.3 | finding F-CA-05 | Read; tests (lang, deferred language) |
| 8.4 | findings F-CA-01, -03 | Probes; tests (session capture) |
| 9.1 | conforms, partly | Read: rules, extraction, the exact Chinese sentence. Tests (E2). The Chinese fragment rule was not probed |
| 9.2 | conforms, partly | Read: manifests, class and tag unions, exclusions. Tests (E2, deferred language) |
| 9.3 | partly | Read: scheduling, merge, incident, rebuild queue. Not reached: publication in `index.py` and the worker's side in full; 10,000 spans or 60 s not measured |
| 9.4 | conforms, partly | Read; tests (E2). Rendering vectors not probed |
| 9.5 | conforms, partly | Read: queue, containment of A. Atomic switch by reading only |
| 9.6 | conforms, partly | Read: keyed terms, segment cache (4 GiB, 10 minutes), rotation, crash dumps of the processes and of the language process. Not measured |
| 9.7 | conforms, partly | Read; the windows of 300 `㌕` are those of the text; seven texts gave chunks that cover every byte, two of them cut at the 200-token target; headers of at most 48 tokens; tests (chunk structure, reference chunker). Not reached: the 512-position case, records of A |

## 3. Realized results

- **Tests, one run.** 106 tests passed, 1 skipped (`test_capture`, `test_lang`, `test_sessions`, `test_authz`, `test_outbox`, `test_credentials`, `test_skeleton`).
- **Tests, one run.** Of 265 tests (`test_migrate`, `test_migration_contract`, `test_upgrade_matrix_db`, `test_reference_chunker`, `test_chunk_structure`, `test_index_e2`, `test_session_capture`, `test_deferred_language`), 40 ended with an error and 2 were skipped; none failed an assertion. All 40 are in `test_migration_contract` (`UpgradeCase`, `LiveSocket`) and stopped in `setUp`, because the sandbox does not let them make their folder in the system's temporary directory. **They show nothing about the program and need a run outside.**
- **Null envelope.** The observations are yes-or-no outcomes of deterministic code, so no numerical spread applies. The null is the same call with a harmless value (answered) or on a path that screens (refused). The three accepting paths of F-CA-01, and F-CA-02 and F-CA-03, were seen in two runs without a difference, except the `upms_record_coordination` case of F-CA-02, whose arguments were corrected in between; the rest was run once.
- **Variants.** No variant of the product, method or configuration was evaluated. The probe files were corrected between runs (wrong column, frame form, argument names). Those runs are not counted as evidence.

## 4. Recorded tensions against accepted D1 and D2

No finding rests on a judgment from D1 or D2; all rest on sentences of D4. **Searched** by keyword (tension, challenge, open, unresolved): the owner records, the D1 1.22 and D2 1.18 files and the D1 1.22 review. **Found:** the accepted reading of D1 F-46.3 for unprocessed spans (D-209); it does not touch these findings. **Not reached:** a full reading of D1 1.22 and D2 1.18, their change histories, and records outside the active workplans.
