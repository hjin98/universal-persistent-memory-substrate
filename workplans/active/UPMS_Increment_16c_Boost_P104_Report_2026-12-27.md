# UPMS P104 · Restore, exposure and deletion

27 December 2026 · SSDP 7.2.1 · D4 0.86 and evidence 1.90 · D-249 binds Amendment 7 draft 3 at SHA-256 `cd4e96fbf4b1a41317bd9f95f0329fc31e7c466e9711eeda54fdd5ea4f3c8b21`. The files listed in the draft matched. D1 1.22 matched its owner record.

## Build

| Point | Change and witnessed result |
| --- | --- |
| 4 · W-118 | The owner runs `upms restore review SCOPE --renew-binding --reason "REASON"` and confirms the displayed binding. Renewal names the latest completed review and checks it, scope state and the binding at commit, including `restore_unresolved`. Replay adds the configuration revision alone. Ordinary review still clears containment. The worker resumed deferred language detection only after the current binding was approved. |
| 5 · W-119 | Ordinary search and discover succeeded at zero engine balance. A larger decision-basis search asked for escalation. The witness measured the ledger and checked that ordinary calls made no reservation. |
| 6 · W-120 | Removed the send-state filter from deletion status. Cancelled, fenced, aborted and sent replies appeared with their states under current visibility. Status excluded its own replies. A fenced reply still contributed to later evidence. Check 4 refused stopped-only views and accepted begun sends for direct and session decisions. |
| 8 · W-122 | Removed the fallback to custody or commit time for legacy rows and to a local clock for unbounded archive restores. An evidenced ordered end still gives a bounded interval. An unknown or reversed end says “gap end unknown.” The D-244 loss wording still names deletions, restrictions and objections. Empty and repeated key offers and deletion status carry the warnings in data and text. When warnings fill the class limit, the offer returns a `budget_limited` envelope alone. Replaced the predecessor-only exception with the independent later direct-capture check in expand and history. |
| 10 · W-124 | The outside-copy line disappears from cancelled status, including repeated status and cancellation requests. |
| 11 · W-125 | Preview, receipt, status and the scheduled list derive effects for the named tagged rows, including late tags in status and the list. The stored selection keeps identity, scope and kind. The page counts the named restricted rows that go and stay. The witness checked retries, an unauthorized caller and a page cut. |

`src` changed by **215 lines added and 78 removed** across seven files. Point 5 is witness-only.

## Earlier checks revised

- §§14.6 and 12.1 kept the earlier review and decision checks. Reanchored `c16c8e_review_resolves_unresolved`, `p75_review_uses_current_restore` and `c13a_decision_exposure_at_later_position`. §12.6's cancellation endpoint revised `c14b_hide_outside_notice`.
- §14.4's unknown-end and direct-capture wording revised `test_p92_records_of_older_builds_claim_what_they_show`, `test_p100_a_named_predecessor_carries_the_restore_and_capture_gaps` and `test_BK3_iii_owner_attestation_is_durable_before_serve_and_replays`. The page-limit test now includes offers. Updated `p92_a_later_checkpoint_is_outside`, `p92_disordered_ends_look_like_an_interval` and `p100_restore_exempts_dependent_turn`.
- §13.1's stopped exposure and §12.6's status exclusion updated `test_T02_delete_fences_committed_and_waits_for_sending` and retargeted `p96_status_pagination_counts_itself`. §12.6's effect and page-count wording updated `test_W99_X11_X14_owner_sees_identity_kind_and_effect`, `test_W99_first_tag_changes_a_preview`, `test_W99_write_is_required_and_only_tags_get_the_exception`, and `test_W99_checkpoint_and_rendering_keep_their_kind`.
- The same §12.6 wording revised `test_W99_three_restore_cuts_keep_the_tag_and_honour_proved_deletion`, `test_rp100_the_status_names_what_a_later_tag_withholds`, `test_W99_W104_token_waits_for_the_final_authorized_page`, and `test_CH3_hidden_copy_changes_confirmation_and_the_owner_gets_its_identity`.
- Reanchored `p96_restricted_preview_omitted`, `p96_restricted_identity_metadata_expanded`, `p96_status_omits_page_counts`, `p99_purged_rendering_gets_ordinary_details`, `rp100_status_drops_a_target_tagged_later` and `rp100_status_drops_a_survivor_tagged_later` for the same §12.6 wording. `p82_preview_text_bare` still removes the existing limitation line.

## Results and limits

**Whole modules.** `test_p104`, `test_p96` and `test_cli` passed 48 cases (`lifecycle.txt`). `test_p92` and `test_increment11e_repair_db` passed 32 (`surfaces.txt`). The final `test_p92` and `test_deletion` run passed 111 (`deletion.txt`). The final P104 and D2-status controls passed five (`witnesses-final.txt`).

`test_restore_assembly` ran all 72. The BK-5/BK11g crash case failed before load because its launcher required `TMPDIR`. It passed with that variable set (`assembly.txt`, `assembly-bk11g.txt`). Test sockets worked. The installed tools and model files were one directory level higher than the supplied relative paths. Logs are under `scratch/logs/`.

**Variants.** One patch descended from the supplied merged copy. Nine new single-fault variants failed at their named assertions (`mutants.txt`). All 15 rebased faults also failed at their named assertions (`mutants-rebased.txt`). The anchor check found zero invalid anchors across 4,959 definitions (`anchors.txt`). Source digest `21d76f6203652c04d38aa912addc8f84f127a8e85829dc9450b1c0ee3b13dd5e`.

**Material findings and tensions.** The search covered D-244 6(a), D-249, B78/P92 and semantic history. The review records distinguish an interval bound from a custody timestamp. F-A7-05 distinguishes possible exposure from decision admission. The D-150 unresolved-scope gate also applies to renewal. D1 F-49 and D2 §§7.2–7.4 retain the coverage and engine-cap duties. No new authority conflict surfaced. Private discussions and hosted issues were unreached. The tests used disposable fixtures. No delegated findings.

**Open and null envelope.** F-B78-07 and the key-offer and deletion-status parts of F-B78-08 have local witnesses. F-B78-08 remains for access explanations and delayed pastes without framing. Point 9 and F-RP94-01 remain due before the first live standby or mirror. Independent review, owner acceptance and live qualification remain open. Coverage outside the named modules and cases, including the reference tests, was unrun.
