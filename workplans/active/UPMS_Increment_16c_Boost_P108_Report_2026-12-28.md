# UPMS increment 16c · P108

28 December 2026 · SSDP 7.2.1 · D-250, Amendment 8 draft 3, points 1, 2 and 5. The ratified text matched
`e964f2baab29b98d554094ff4e226d1f0fe7849e1c736f9a5ff522c2874aa5c2` and all cited file hashes matched.

| Point | Change and realized result |
| --- | --- |
| 1 · T145 (F-B81-06) | The original, rendering and structural routes now require exact undecided sets and the border reason, alongside exact hits, groups and the notice. The reference uses fixture bytes, independently built signs and checked publication facts. Two redaction cuts left three runs. An older Unicode-table identity and recorded versus crossing issue references exercised hits, uncertainty and notices. |
| 2 · W-122 (F-RP104-03) | One helper filters applicable gaps before grouping by wording in data and text. Single gaps keep their bytes. With 60 of each wording, the first L0 and L1 pages used 1,425/1,500 and 2,987/3,000 content tokens, and the key offer used 452/4,000. A partial read counted 59 of each wording. Owner status listed all 180 singly. |
| 5 · W-129 | One 3,435,233-byte frame showed 10,000 of 10,001 authorized deletions, with up to 32 restricted names each and 5,000 total. The witness checked hidden rows, effects, exact totals and the appearance of a later deletion. The direct-entry walk returned all 80,000 names with effects in three frames, 8,323,461, 8,323,436 and 81,180 bytes. It refused continuation during withdrawal of write entitlement. |

Source delta was **+24/−16** lines (`restore_coverage.py` +23/−15, `restore.py` +1/−1). Grouping replaces per-row
formatting on affected replies and removes the unused SQL limit. Points 1 and 5 required tests only. Schema steps
and copy-accounting edits were outside P108.

The T145 Agreement sentence replaces the route subset check. D4 §14.4 changes expectations in
`test_p92_every_surface_gives_each_applicable_wording_once` (renamed),
`test_p92_records_of_older_builds_claim_what_they_show`, and
`test_W122_restore_warnings_in_empty_and_repeated_offers_and_deletion_status`.
The 60-per-wording witness replaces `test_p92_a_page_that_the_lines_fill_is_refused_and_never_sent_without_them`.
D4 §12.6 adds the exact caps and totals to `test_b81_the_longest_list_of_scheduled_deletions_fits_in_one_frame`
and the large walk to `ScheduledWalk`.

## Runs, variants and findings

Whole modules passed under `python -m tests` at nice 19. `test_t145_db` ran 3 tests, `test_p92` 14 and `test_p96` 39.
T145 small agreed on 160 plans per cut. Part (c) agreed on 400 per cut, with 7,853 and 12 undecided plan–span pairs.
Part (a) agreed on 1,000 plans per cut with zero undecided spans. Test, comparison and mutant logs are in `scratch/logs/`.

One product variant descends from the supplied copy. Part (a) shares the seeded executable and product with the
final test, and predates only the focused comparison-identity fixture refinement (`t145-test-identity-delta.log`).
All 37 planted faults failed at their intended assertions (12 T145, 17 restore, 8 W-129). Thirteen are P108 faults
and 24 come from earlier reviews. All 5,067 anchors are valid. See `anchors.log` and `mutant-assertions.log` in the
log directory. Two focused restore controls also passed.

The carried faults track the amended sentences. All applicable gaps count (`c16a_gap_omitted`,
`p92_lines_past_ten_are_dropped`). The loss wording stands alone and includes objections
(`p92_one_gap_said_twice`, `p92_unproven_interval_needs_a_gap_too`, `p92_objections_left_out`).
An invalid upper endpoint stays unknown (`p92_disordered_ends_look_like_an_interval`).
A released fresh preview carries its warning (`rp104_fresh_preview_omits_gap`). W-42(c)'s confidentiality fault
`p64_count_without_entitlement` follows the new return site. The gap-omission and fresh-preview faults were
retargeted after their first attempts stopped at a missing key and a release refusal, respectively.

The tests confirmed the existing direct-entry frame fit for F-GB82-02. The first W-129 fixture changed a shared
permission revision. A separate fixture eliminated the interference. No agents ran. The tests used disposable
PostgreSQL, Unix sockets and synthetic records. The summary caps used stubbed rows. The large walk used actual
authorization, release and frame encoding. W-122 raised the cumulative allowance and used the normal class limits.
The installed environment and model directories were one level above the supplied locations. The fixture sentinel
recorded zero real-host probes.

## Open and null envelope

F-RP103-06 (`checkpoint_part`) and F-RP94-01 (D-249 point 9 before a live standby or mirror) are separate work.
Repeated full deletion projections (F-B81-03), nested redaction lineage (F-GB82-07), and access explanations
and delayed unmarked pastes (F-B78-08) remain outside this evidence. T145 (b) is due at increment 20.
The full suite, protected reference suites, other seeds, live qualification and independent acceptance were outside the run.

Searched the ratified text, T145 note, D1 F-45/F-46/F-49/F-53, D2 §9.4, semantic history and the P104/P107 reviews.
D-250 resolves the T145 contradiction F-B79-01 and permits the summary disputed in F-GB82-01.
No new authority conflict surfaced. Hosted issues and private discussions were unreached.
