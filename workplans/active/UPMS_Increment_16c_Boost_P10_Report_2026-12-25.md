# UPMS increment 16c, boost piece P10: repairs after the review of P5 and P7

Date: 25 December 2026. Author: Claude (implementer). Base: `F2`. SSDP 7.2.1; the task assigns no `protocol_version`.
Contracts: D4 0.85 and evidence 1.89 with Amendments 1–6. No contract change and no schema migration were needed.
This is the author's own report. It is not a review and it accepts nothing.

## The six points

| Point | What was wrong, and why | What changed | What is now checked |
|---|---|---|---|
| F-B1-01 | Texts of records stood bare in the renderings. A line break in one of them began a line that looked like UPMS's own. | One function, `delivery.render`: every authored text in a rendering is one JSON string between quotation marks, on one line. It also escapes what JSON leaves alone: U+007F–U+009F, U+2028, U+2029 and the direction controls. Used in `get_context`, `search`, `expand`, `discover`, overview, checkpoints, decisions, key offers, evidence, history and the owner's `--json` output. | Counterfeit headers, statuses, counts and notices in records, keys, purposes and checkpoints, after each such character, on every surface, on both layers and on pages that start inside a text. Each quoted text decodes to exactly what was written. |
| F-B1-02 | The text of a hit gave a number only, and an unknown conflict counted like a known one. | The text names the rivals with reason and author, puts "unknown" in its own group, counts those left out and names the call that shows them. | 10 rivals: names, authors, the unknown one, the remainder. A hidden rival is not named. |
| F-B1-03 | A key offer said nothing of conflicts or source classes. A checkpoint's header gave the classes of its sources as its own. | Each offered record carries both, through the same release checks and page sizes. A rival that is only named does not count as offered. The header gives the checkpoint's own classes and, when they differ, "with the records it cites". | JSON and text of an offer on every page; the second call is refused until every row was released. |
| F-B1-04 | The status took the deadline of the newest purge, so a second purge hid a missed deadline. | Per target: the earliest purge that no copy covers. | Purges at 12:00 and 12:09, read at 12:11: due 12:10, overdue. A copy for one target ends the deadline for that target only. |
| F-B1-05 | The pause between tries could pass the limit, and a try could follow it. | The pause is at most the time left, and the time is checked again before a try. The comment and the README say what the 600 s cover: tries that a passing snapshot holds up. A step that runs, or waits for a lock, has no limit, as instructed. | 0.01 s left: pause of 0.01 s and no further try. 0.5 s left: one more try. |
| Scratch check | The check of an archive filled a gap in the archive's steps and stopped at the archive's schema, so it could pass where the restore refuses. | It selects its steps with the restore's function and then runs the later steps. A refusal names the step (`migration_version`), in the restore too. | An archive without step 36, and two rows that steps 10 and 43 refuse: check and restore give the same steps and the same error. |

## Choices where the text leaves the form open (proposed by the author, not accepted)

1. Quoting as JSON strings, not a mark before each line. A whole checkpoint from `expand` stays plain JSON; a part of one is quoted.
2. The rule is explained once, in the MCP procedure text, not on each page.
3. `get_context` names 4 rivals; search and offers name 8. With 8, a hit with many authors did not fit a page of 1,500 tokens and was never served.
4. The way to the other rivals is `upms_get_overview level L1`.
5. A search or context hit has the new JSON field `unknown_conflicts_omitted`, as overview lines had. Checkpoint lines have `source_classes_with_cited_records`.
6. In the release record of an offer page the rows come first, then keys, then rivals. The check of a complete offer reads this order.
7. A decision's purpose is also quoted inside the JSON field `display`. D4 §12.1 gives the form "for ⟨purpose⟩, effective ⟨interval⟩"; I read the mark as a place for the text, quotes included. T36's comparison was changed to this form.
8. Zero-width joiners, U+200E/U+200F and tag characters are not escaped: they end no line and are needed in some scripts.

## Open and weak points

- **A page can still end with nothing.** `get_context` hub lines with 9 or more same-key records were not served before (`page_over_limits`, F-P5-01) and still are not. Quoting adds a few tokens, so a line with a very long purpose can now also pass 1,500.
- Of more than 8 *unauthorized close acts* on one record, the rest cannot be reached by the named call, because acts are not overview lines.
- The Gate B launcher path of the scratch check shares the selection of steps but does not run the later steps. A row that a later step refuses is found there only at the restore.
- An offer that was partly released before the upgrade is refused as `key_offer_incomplete` and must be read again.
- **Offers grew.** Tokens of a first page with n ownership claims on one key, before and after: n=2: 365 and 493; n=5: 795 and 1,915; n=9: 1,385 on one page, and now two pages, the first with 3,467. The names of up to 8 rivals stand in the JSON and in the text of every row. If this is too much, the shortest cut is 4 names in the text, as in `get_context`. The time to build an offer was not measured.
- Memory text is counted as it appears (D4 §10.10): twice the quoted form. Five test files computed the old bare form and were changed to the ratified one. Six more places expected bare text in a rendering or everything on a first page: `test_increment10b_db`, `test_skeleton`, `test_session_capture`, `test_overview_replay_db`, `test_contained_restore_db`, and `create` in `test_coordination`, which now reads every page of an offer. These change expected values, so please look at them in review.
- The older archives in the tests are rows of today's source written into an older schema, not files of older builds. Their row counts are now their own; before, they were those of the newer schema.
- The time zone of the sessions is left to the merge, as instructed.

## Findings

- **F-P10-01, for the owner of the upgrade work.** Amendment 8 was ratified while this piece was running (D-219). Its table rejects the restore of an archive with "any other set" of steps, for example one without step 36. The restore still admits it, as in `F2`, and the scratch check now does the same because it uses the same function. One change in `restore._archive_registry` will correct both, together with the tests that use such an archive. I left it: the task names Amendments 1–6. The amendment's rule that a refusal names the step is met.
- **F-P5-01 looks worse than recorded.** After my case with 11 rivals on one key, a neighbouring `get_context` test in the same store, about other records, ended early with `page_over_limits`. With a store of its own it passes. So one much-disputed key can probably end the pages of `get_context` for other work in the scope. I did not trace it further. It needs a repair of its own.
- `test_increment16c8c_db...test_X25_no_embedding_starts_before_the_indexing_that_a_capture_held_back` fails here and in `F2` (known, F-T1-01). Left failing.
- No Serious Challenge. No missing sentence in the contract.

## Runs (final source; logs in the piece's log folder)

Source files did not change after the runs below started; test files did, and each changed module was run again.

- **Passed:** `test_coordination`, `test_overview`, `test_overview_replay_db`, `test_lifecycle`, `test_skeleton`, `test_session_capture`, `test_deletion`, `test_credentials`, `test_keys`, `test_backup`, `test_archive_ops`, `test_restore`, `test_restore_assembly` (26 skipped), `test_contained_restore_db`, `test_search_waiting_db`, `test_increment10b_db`, `11a`, `11a_db`, `11b_db`, `11c_db`, `11e_db`, `11e_repair_db`, `11e_repair2_db`, `11e_repair3_db`, `16b_db`, `16c6a_db`, `16c8b_db` (16 skipped), `16c8e_db` (5 skipped).
- `test_increment16c8d_db`: passed as a whole module at the end. Earlier whole runs failed on my own new tests, which filled the store of their neighbours or relied on random identities; I corrected the tests.
- `test_increment16c8c_db`: one failure, X25 above.
- **Must be run outside, they need Unix sockets:** `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`; `test_gateb_b3_glue.EndpointFixture.test_socket_and_lock_path_limits_apply_before_creation_and_connect` and `...test_in_process_connect_checks_listener_then_checks_the_returned_peer` (6 subcases). Each ended with `PermissionError` here. The skipped tests above also count as not run. My new tests need no Unix sockets.
- The whole suite was not run.

**Mutants.** 31 with the prefix `p10_`, all detected at an assertion. In the first round two survived and two ended in an error instead of an assertion; I made the tests sharper, not the mutants. Seven older mutants had lost their place in the code; they were moved with the same meaning and are detected. `--check-anchors`: 2,358 definitions, 0 invalid.

## The four questions

1. **Findings:** the section above.
2. **Realized results:** only software tests, mutants and token counts on synthetic records; no scientific results and no gate evidence. Examined: the surfaces and modules named here. Not examined: real archives of older builds, a large store, time, the Gate B launcher path, how a real model reads the quoted texts.
3. **Variants:** two compared by result: 8 and 4 names in `get_context`. 4 was chosen after a walk with 8 ended without a record; the criterion was that a hit fits 1,500 tokens. One fixture, no held-out data. Fixtures and oracles were corrected several times after failures, as listed. No other agents or searches.
4. **Tensions with D1 and D2:** searched in the review of P5 and P7, the briefs and the D4 text with its amendments. Known there: the quotation rule of D1 F-49, which this piece repairs. Memory text counted as in D2 §2: no tension, the quoted form is what appears. Not searched: the D2 1.18 text and issue records outside this tree, so this is not a full search.

## Changed files (SHA-256)

- `src/upms/archive_ops.py` `2f5ebe423e8c74bcb3aebf11834888f39109e414ce211e756eb9ce6ead987417`
- `src/upms/archive.py` `409ea5b507788cbac0493573d92933cf4ba56ecabe768f6202b28b2c9d229443`
- `src/upms/cli.py` `4b83125db862bdeb38242eca18b20de2f9ea5b0ebb7fb958cdfaf113dfbc5e99`
- `src/upms/coordination.py` `d584e21ce38bbb41c741890cde6a793668a735269c3d11ba0f4dd9fadc5b29fb`
- `src/upms/delivery.py` `aa4eb63f353efa3d1cb2651dab9a7ae8428e4ad528f993dda794011de08aaae9`
- `src/upms/mcp.py` `05ec71d300cd9e8a958604c1929438650b284323f5c3403130216775e75a1d5f`
- `src/upms/overview.py` `90ca3d8fab8400ff4e31b5f260e07fe7ccf77c27f61849fb32da1065a050fd27`
- `src/upms/README.md` `dc8e51186206163951c2ff69a1586ba1fb123e7aeb6ce52342217723fe9e25db`
- `src/upms/reads.py` `e3f16a70f1a33f2cc9d20df32f300ee65ab65bdea4d03d9a3485151493599013`
- `src/upms/restore.py` `46b7688fe34bb9d0a13e4d2249f47f786a5b323bb2782948ddfe12031a13dca4`
- `src/upms/search.py` `972d9ca0814ef9e13420f1d77931f8ead0b2cc339c5a2a49b25bef49e598f472`
- `tests/README.md` `2259b8edfb195305583bb81a74de8e02dd5145d14c6fcd46717d98f723135bb7`
- `tests/review_mutants.py` `514b9274de02c078a775cf8cefc5cbd424296f140e69b9f88a079901417c3a93`
- `tests/test_archive_ops.py` `153639c295fd0f51e1e3f89e1fa858db4316efa11029b3959dd8971a2f511ca2`
- `tests/test_contained_restore_db.py` `73b128f954baf08dcd4c7de2740d1ac4f4bc84a85cdf92e4785b425ad0469cac`
- `tests/test_coordination.py` `50fd31c7bd2ea8ec14e2fca97d216ba14848aac1a58b2fe1ab1f5bda20f60628`
- `tests/test_increment10b_db.py` `7d6d1409b0f3282fcb878ca98716483e0e9521a69614f9a6c7e398c1297139c3`
- `tests/test_increment11a_db.py` `a7c9540c45f99149e8d3b68cb76eeb070ddb354a01deb07515d4c7635405a18d`
- `tests/test_increment16c6a_db.py` `a7626dcde6b0afbcc574f1bb4aa2a4a6471017e38ff6a58e66d40a7edb5520ea`
- `tests/test_increment16c8a_db.py` `94aa2e11f8857a1877933da117da49726c834ee707a99121cae6a63b28d78360`
- `tests/test_increment16c8b_db.py` `726cb729f488cc9ddb57076e794142e1575d1f01c0025982c22563cadaf9928f`
- `tests/test_increment16c8c_db.py` `b84e3a6ef228a5d6e45e057b0e0e0660869d4e24175a51e558ee1bb17b936757`
- `tests/test_increment16c8d_db.py` `5b3760d4038a44e01d9872bbe213cb4a931107d0225c3aff0c538991861cb1c3`
- `tests/test_overview_replay_db.py` `6718eee38ddcaf1ca48a820e84d5fe569ec0da8b1dc97e0b442838c3eb618f51`
- `tests/test_restore.py` `61b5ec7e700ca9c24255ad82ff3f41f26afe60a293d6f6fe29d833bdf63d4c4d`
- `tests/test_session_capture.py` `f4462e5677c924053162a96518b76c31a2140a528182f9416dc4793168952aa4`
- `tests/test_skeleton.py` `4d898c0833913878d9de1394eae88735cf7789d262cf0ef31d0452cc5b5c4a9b`
