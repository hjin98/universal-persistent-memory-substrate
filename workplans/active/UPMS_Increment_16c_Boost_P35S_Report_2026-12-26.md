# UPMS P35S implementation report · 26 December 2026

SSDP 7.2.1 · D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20. Base: F90. This is the second part of the repair after Codex's reviews B42 and B46: the gate after a restore, and one older token. One schema step (46), no contract change. Independent review and owner acceptance are pending.

## Findings and repairs

| Finding | What was wrong | What changed |
| --- | --- | --- |
| F-B46-01 | A page that showed no hit, or that had a replaced reason, looked like one of the present form. | `get_context` and `search` put the form `r` into the token of a page of retrieval. A page without it is refused with `position_unsatisfied{reason: token}`. A walk through one line's sources shows no hits and needs no form. |
| F-B42-01, F-B46-02 | The gate opened when the standby had the canonical head, also with the log copy or the mirror behind. | It opens only when one round proved the whole log copy, a standby at exactly the canonical head, the keys and the mirror. A later commit, log entry, recorded outage, mirror switch or other replacement voids that round, and the next one proves again. |
| F-B42-02, F-B46-03 | The gate was the start's flag, so each restart closed it again. | The gate has its own state. The proof is stored with the restore before the gate opens. A restart with that proof follows §14.2. A committed disable, or a replica that was off at the restore, needs no proof. Both forms of `backup_inventory` answer. |
| F-B42-03, F-B46-04 | A refusal asked the log copy itself and could wait 5 s. | The retry thread looks at each part by itself, whatever the others answer. A refusal reads that result. If it is over 30 s old, or of another replacement, the refusal names no part. |
| F-B42-12, F-B46-05 | An agent got `release_unavailable` without any attempt at an entry. | The refusal goes through the existing size-only accounting, for agents and for `capture_turn`. Without a proved standby and keys that entry cannot commit, so the caller gets `release_unavailable` at once. |
| F-B42-04, F-B46-06 | A9 has no word for a silent or late standby. | Not settled. It is still named `replacement_standby_required`, and so is a mirror that lacks something. I-159 calls this a reading. |
| F-B42-08, the rest | W-39 was tested on logic only. | Five tests on a real primary, standby, mirror and key store. The log copy is a file in the test's process, and the restore is only recorded; the real path is in the Unix-socket tests. |

## Places that the migration touches

`0046_secondary_proof.sql` adds the empty column `upms_meta.restore_state.proved_secondary`.
- Product: the step, its digest in `ONE_TRANSACTION` and the registry "every step up to 45" in `UPGRADE_FROM` (`db/migrate.py`); `db/recorded_schema.json`, made with `tools/record_schema.py`; `_SOURCE_STAGE_BUILD_VERSION` in `restore.py`.
- Tests: `upgrade_child.py` (the later step of the fixture is now 47), `test_upgrade_one_transaction.py`, `test_upgrade_serving.py`, `test_upgrade_matrix_db.py`, `test_restore.py`.
- Text: the table of §5.4 (Amendment 8) says that a later step extends it. The row "every step up to 45: refused at a start, migrated by an upgrade and by a restore" is therefore in the code and still owed in the text.
- Step 46 is the first of these steps that adds a column. Two tests compared whole dumps, which then differ. They now compare the columns that a row had before, as §5.4 point 4 says; a value in the new column other than null still fails.

## Limits

1. A standby server that freezes in the middle of a query is not bounded by a reply limit of the client, only a lost network is. The result then becomes too old, and refusals name no part. A scan of a large mirror can also take over 30 s.
2. An outage between the proof and the opening is seen if it was recorded, or if it moved the head, the log or the replacement. A short silent one is not.
3. The replacement is identified by its addresses and `synchronous_standby_names`, not by a server's own identity. Another server at the same address that has the exact head counts as the same.
4. A restored instance without a payload mirror never passes the gate, except by a disable.
5. After a part went away, a refusal can name the earlier state until the next round: about 2 s, longer while a part hangs. An agent's refusal in that time can wait for the entry's own limits, because the entry needs the log copy and the standby.
6. An agent that connects while the gate is closed gets no session. `initialize` answers with the error and now also its reason (I-78). An open agent session at a closed gate exists only in tests; the capture adapter's case is real.
7. While the gate is closed, the retry thread already ends the start's reconciliation, so disable markers and replica backups can run.

## Runs

All runs were in the sandbox, over TCP. The runs of `test_deletion`, `test_replica`, `test_p47`, `test_coordination`, `test_skeleton`, `test_daemon`, `test_logged`, `test_gateb_integration`, `test_gateb_upgrade`, `test_restore`, `test_increment16c5_round1`, `test_increment16c6a_db`, `test_increment16c8c_db` (X21 three times more), `test_overview`, `test_overview_replay_db`, `test_long_text_index_db`, `test_increment11a_db`, `test_search_waiting_db`, `test_session_capture`, `test_migrate`, `test_upgrade_one_transaction`, `test_upgrade_matrix_db`, `test_upgrade_serving` and `test_upgrade_source` passed. `test_restore_assembly` passed: 61 tests, 32 skipped.

Failures that F90 has as well, run there for comparison:
- `test_gateb_routing`: `test_U0_operands_outside_the_configuration…` (`Writer` has no `_verified_copy`) and `test_W12_E05_E20_watchdog…` (its fixture has no `_record_mirror`).
- `test_serving_exclusion_db`: `test_a_correction_lost_inside_the_transaction…` and `test_a_decision_paused_before_its_append…`.
- `test_upgrade_image`: the same 26 of 46 on both.

For the lead, outside the sandbox (Unix sockets, or `/tmp`):
- `test_restore_assembly`, above all `TerminalPromotion` (changed: it now waits for the next round), `VoidedHistoricalCut`, `UnresolvedRestoreWithoutStandby`, `TerminalPhysical`, `RestoreVersusRestart`, `PreviewReferenceRestore`, `PreviewReferenceContained`;
- `test_replica` (41 skipped), `test_increment16c6c_db` (`RoundTwoMirror` cannot start, 23 skipped), `test_increment16c5_round1` (`PhysicalCustody`, `PhysicalRetry`);
- `test_migration_contract` (39 of 45 cannot start; `test_a_pending_migration_refuses_without_the_recovery_key` is changed and has not run), `test_upgrade_serving` (`U4OverTheInstance`, `TheWayBack`), `test_upgrade_image`.

Several times a third test process ran beside two others, for up to about three minutes. The rule allows two.

## Mutants

Nine with the prefix `p35s_`, each fails at its intended assertion: `opens_on_the_standby_alone`, `proof_not_kept`, `outage_ignored`, `binding_ignored`, `refusal_asks`, `log_copy_last`, `agent_unaccounted`, `older_token_continued`, `older_search_token_continued`. They replace six of P35 and P35R whose code is gone. Five others got new anchors; four of them ran and fail, `t5_wrong_outage` needs Unix sockets. `--check-anchors`: 3486 definitions, none invalid.

## The four questions

- **Findings.** No SERIOUS CHALLENGE. (a) §5.4's table needs the row named above. (b) F-B46-06 is still open for the D4 owner; a mirror that lacks something has the same gap. (c) The four tests above that fail on F90 are outside this piece.
- **Realized results.** I ran synthetic tests and mutants only. Examined: the results under "Runs" and "Mutants". Not examined: Unix-socket tests, real services, real network loss, a large mirror, timing under load, the full suite.
- **Variants.** One design was built. I corrected three slips of my own on reading: a log without a frontier, a check of the mirror under the wrong condition, and accounting for a connection that has no session. Test expectations changed after a run in three places: a revision that the test itself had corrected, the count of records that included the entries, and the two dump comparisons above. No product behaviour was chosen by a test result.
- **Tensions.** I relied on no accepted D1 or D2 text for a consequential judgment, so I made no search.

## Changed files, SHA-256

Net product lines against F90: +135 (196 added, 61 removed; the migration and the recorded schema are 11 of them).

- `src/upms/README.md` `7e54d496dc76fc58629e4bf787a66feebc1d39a9e6d940226d516d576e59cd60`; `src/upms/daemon.py` `85269e2243b464843701a6903d450fff94b6c0588e599f0c3d977a65a189cca1`; `src/upms/db/migrate.py` `2217870ce6f0d094b137207ebfe5937db7a42078329da2076a58f0138f02eefd`
- `src/upms/db/migrations/0046_secondary_proof.sql` `f4c1c2bf0fa598300d93c6234f8bc5e973a57a235e3bc78b627d41f8959c2c60`; `src/upms/db/recorded_schema.json` `52a452b13f8e2c908a51ddf19bdf79a95a441776a304e2b192f4bc775597755f`; `src/upms/mcp.py` `291d8ade040c071a9c6b57b8b2474cc22a01ca6075b8eae78b22cee574f9151f`
- `src/upms/overview.py` `b76cfe1e02fad844d5e7ef65ee603b7f808971216a7125862a492919729b4804`; `src/upms/purge.py` `545f12650491bc30c685fc84a89ee01cdb3f419291b8f3b9e25fbf1fc22f4f08`; `src/upms/replica.py` `a523b7f4099b47ea9ee935d9301a2ecbfa2860b19c84ce7c8b65bd5fd58b2cda`
- `src/upms/restore.py` `844d9cf867d4e4a54500811ebe36e11435b5ab7ab103cc36b8fa76ad7c1aaa8f`; `src/upms/search.py` `66ca7ed6f6d2d3f44e8f7784ebf17b85e6475f0ad5d171d9c6fb600736607692`; `src/upms/tokens.py` `1eb1f2fe82353f4b9be683fa9ddd22cc68e0eff6f5a07ee5ee895c52cc8cdd25`
- `tests/README.md` `6f506c1100b32c6855ed81c9e4b46243b29f139e4928694c2da293de5187bf6e`; `tests/review_mutants.py` `528dd9959f910c5e2365a343d2d8bb727b4e06f2e30c161536d579aeca0c6b70`; `tests/test_deletion.py` `1c4de205fcf7e426d9edbf9a2c3bec5eebc2154e69abd6128f3a9f4711145d13`
- `tests/test_gateb_integration.py` `a1dc9ba63e293362f9acb6f4675853fe249249a3b6744e0bfd2ef61b62955e8f`; `tests/test_gateb_routing.py` `a80e50dd8d36455f3896f6387171a974222a1fc9a066ecb8133b74ab599cde11`; `tests/test_increment16c6a_db.py` `d38ac4c3c59ec858f7eb7046e4afccf7097f937f1528eb50d806d1e0ba317484`
- `tests/test_migration_contract.py` `f8c78f38467b386012d21553ea4a0acb7c006909b8627fbafd458b16ddf8d42e`; `tests/test_p47.py` `7500713d588b3f9bfe1e79678f1141dacc987572b47f2bfce1686609d48e2fc3`; `tests/test_replica.py` `942ea54adc87a6c7c4bcbd8831ea3d1d206d191d72b39264fa24ce7bb6ead336`
- `tests/test_restore.py` `36edfee9e8b101ae875d3c2568561b12be2f3f54edb731153f471c843e030466`; `tests/test_restore_assembly.py` `6ab1711974cd72bac53ab1f495ee407dc2cebb3b5a599dccf9766cfc7611b9b5`; `tests/test_upgrade_matrix_db.py` `09f32fb8b05461d3e673a1fdc5b9cc10c7ff89d97f5e22fa5c44bd4fc7c52222`
- `tests/test_upgrade_one_transaction.py` `0e85324564991fa0ff81236436b886285cb249e1e6d7ae665e83e536b5b02778`; `tests/test_upgrade_serving.py` `5b7d7094dec30753bcf4003ea3e0a4303dc715de66fb15de2886317e3679ef82`; `tests/upgrade_child.py` `115c9e75525db2b69aff25206c2160bafa85000cbd219f74e472472fa2a95fd0`
