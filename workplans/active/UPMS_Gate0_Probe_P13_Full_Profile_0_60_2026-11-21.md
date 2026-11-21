# UPMS Gate 0 Probe P-13 Under Profile 0.60: Destruction, Restore and Credential Replacement at the Envelope, Library Level, 21 November 2026

21 November 2026 · run and written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instruction "Run P-13 now", after Astra's PASS of the revised probe for one envelope run · **evidence record, not authority**: it accepts nothing and passes no gate

**P-13 passed at library level on this run, under profile 0.60's oracle, credential replacement included.** P-13 is defined by the ratified profile 0.60 §6 (`UPMS_Pilot_Profile_Binding_Candidate_0_60.md`, SHA-256 `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`; `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md`, `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934`).

The run:
1. loaded an F-ENV-like instance, provisioned as `upms init` provisions it;
2. archived it to the bound cloud target;
3. destroyed its database, object store, key store and credential files;
4. restored it twice from the target with the kit: A without the local log, B with the surviving log in place.

Each restore replaced every credential (D4 0.51 §14.7). The probe acknowledged A with A's replacement owner credential, through A's own gate.

Whether this library-level result satisfies P-13 for Gate 0 is the owner's decision (§8). There is still no daemon, socket or front end.

## 1. Setup

| Item | Value |
| --- | --- |
| Target | `upms-gdrive:`, the owner's Google Drive remote of D-166 (type `drive`), probe folder `upms-probe-p13`, absent at admission |
| rclone | `rclone v1.76.0`, as the script read it. The version string is not an executable pin |
| Configuration | The owner's default rclone configuration. The author did not read it; the script made one checked copy and removed it at cleanup |
| Script | `probes/gate0/p13_full_round_trip.py`, SHA-256 `5e0a183c38e3149c713bb3f12fcc8d5909218cef101faa9110318d8072cd9a32`, the hash of Astra's probe decision (`UPMS_Slice_1a_Core_Increment_6a_Astra_Review.md` §6, `465e58a3b833dfe203ed599623cc7365f27c3127d97631dfda744da6aa631428`). The four later 6a reviews found it unchanged. It imports the stage-1 script `p13_stage1_round_trip.py` (`39f72b3c…`, unchanged) |
| Tests | `probes/gate0/test_p13_full.py`, `02af63e62e992940ee0c109c717632ad59a6a78f660427af960a4d4721ad8715`: 6 tests OK just before the run, on small corpora with a local target and an rclone `local` remote |
| Code under test | Increment 6a as passed by Astra on its fifth round (`UPMS_Slice_1a_Core_Increment_6a_Fourth_Repairs_Astra_Review.md`, `6161f623420511b148517058af8e7db3cf446bf10c2fee31f2585f5f42ca8ed8`), commit `f6de58c`, unchanged since: `src/upms/credentials.py` `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7`, `src/upms/restore.py` `d497f8b38d3abcc83e9f05b768880f6ef68174456bb8d195b6cacbb957d7bf61`, `src/upms/crypto.py` `eebb1b09644a02affc322228b87dbc078501b953a26c1e6b1ab7d12cfe034854`, `src/upms/backup.py` `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87`, `src/upms/archive.py` `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6`, `src/upms/logged.py` `76497e5198f0c0087d9366b462c5be78f7a3252e20f7bc99803173d8b2b420a5`, `src/upms/db/migrations/0003_restore.sql` `87bc314d6fc4ab2469ec143c30d8848778d2fb6c8a2489a461901b7b56de2693`, `src/upms/db/migrations/0004_credentials.sql` `d67bc5a04c7d7a8601462625348e86e7b984a70794bbcfd80e1c1a2a9553fe17` |
| Run | One run, 21 November 2026 00:02:09 to 08:24:58 UTC (8 h 23 min), in the owner's terminal: `.dev/env/bin/python -I probes/gate0/p13_full_round_trip.py --workdir .dev/p13g-work`, default parameters, exit status 0. Not interrupted |
| Output | `probes/gate0/results/p13_full_0_60.json`, SHA-256 `7f87a98e39fa13f44c15bbb3ac93f26fb80a70d483b3efae1b1915be739d4d69`, kept as printed. The run of 19–20 November stays in `p13_full.json` |
| Host | The owner's workstation; 163.2 GB free at admission against the script's 70 GiB heuristic (5 × payload + 20 GiB) |

## 2. Corpus and procedure

| Quantity | Value |
| --- | --- |
| Events | 100,000 (seed 13), through the real capture path in a throwaway PostgreSQL cluster |
| Payload bytes | 10,737,418,240 (10 GiB); object store 10,740,318,240 bytes |
| Tagged events | 1,000 (2,048,000 payload bytes), captured with the language identifier bound |
| Untagged bulk | 99,000 events under a SQL `scope_config` fixture (`eligible_processors` empty), as before, for the open finding `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` |
| Principals | 8: the owner and the 7 services, each with a credential file written by `credentials.provision` |
| Logged operations before the archive | 3 permission revisions |
| Archive | 10,922,902,946 bytes (10.17 GiB), SHA-256 `12988b6b…995542344` (deleted with the folder), cut 101,005, 100,000 payloads in the manifest |
| After the archive | 3 permission revisions (5, 6, 7), logged; 2 captures, which are not logged |

The procedure is that of the 19–20 November run (its §2), with three changes:
- destruction also removes the credential files;
- each restore writes its replacement secrets to new credential places;
- A is acknowledged with A's replacement owner credential.

## 3. Observations

### 3.1 Checks

Every one of the script's 20 checks held, and `reasons` is empty.

| Check | Result |
| --- | --- |
| `publication_current`, `publication_sequence` (partial name, verify, move, record), `only_the_archive_on_target` | true |
| `digest_at_the_cut`: nothing committed between the digests and the archive's cut | true |
| `post_archive_operations`: 3 revisions committed and 2 captures made after the archive | true |
| `destroyed`: database, object store, key store and credential files gone; the local log kept in place | true |
| `discovery_exactly_one`: one candidate, none rejected, the expected one selected | true |
| `a_closed_until_acknowledged`: state `restore_unproven`, log source `archive`, the committer refused with `restore_unproven`, the warning shown | true |
| `a_opens_contained`: opened `open`, proof `unproven_acknowledged`, 1 of 1 scope contained, 1 restore line | true |
| `a_credentials_replaced`: 8 principals; every `credential_hmac` differs; 8 of 8 replacement secrets authenticate as their principal; 8 of 8 earlier secrets get `unauthenticated`; the restore record names every principal | true |
| `a_record_for_record` (every principal field other than `credential_hmac` included), `a_every_payload_decrypts` (100,000 of 100,000), `a_post_archive_revisions_absent` | true |
| `b_proven`: state `open`, proof `proven`, no contained scope, no unresolved entry | true |
| `b_credentials_replaced`: as for A, 8 of 8 each way | true |
| `b_record_for_record`, `b_every_payload_decrypts` (100,000 of 100,000), `b_post_archive_revisions_replayed` (5, 6, 7 equal to what was committed) | true |
| `post_archive_captures_lost_as_specified`: neither restore holds the 2 post-archive captures (captures are not logged; core 6.29 §12.7) | true |
| `restore_time_within_target`: A 8,867 s and B 9,319 s against the proposed 14,400 s | true |

As before, neither restore left an unresolved entry, so resolution and review were not exercised.

### 3.2 Sizes and times

The spans overlap; they are not additive phases. The last column is the 19–20 November run.

| Measure | This run | 19–20 Nov |
| --- | --- | --- |
| Corpus generation (bulk + tagged) | 12,422 s (3 h 27 min) | 16,440 s |
| Archive build | 927 s | 929 s |
| Upload (`target.put`) | 1,906 s, **5.47 MiB/s**, 53% of the 3,600 s per-call timeout | 1,449 s, 7.19 MiB/s |
| Writer, whole | 2,839 s | 2,386 s |
| Download in discovery (`discover.fetch`) | **3,323 s, 3.13 MiB/s, 92% of the 3,600 s per-call timeout** | 1,343 s, 7.76 MiB/s, 37% |
| Discovery and validation, whole | 3,382 s | 1,404 s |
| `restore_a.begin` (fresh-instance load, credential replacement, proof, record) | 5,485 s (1 h 31 min) | 5,475 s |
| `restore_a.acknowledge` | 0.1 s | 0.1 s |
| `restore_b.begin` (the same, plus replay of 3 entries) | 5,937 s (1 h 39 min) | 5,314 s |
| Comparison and payload decryption, per restore | 3.2 s and 37.5 s (A); 3.8 s and 35.2 s (B) | 3.0 s and 13.7 s |
| **Restore time A** = discovery + begin + acknowledge | **8,867 s (2 h 28 min)**, 62% of the target | 6,879 s, 48% |
| **Restore time B** = discovery + begin | **9,319 s (2 h 35 min)**, 65% of the target | 6,718 s, 47% |

The restore times grew by about 2,000 s, almost all of it in the download. `begin` took within 1% as long for A and 12% longer for B.

`times_s.points` keeps only the last occurrence of each hook event (F-P13F-RUN-01), so the points are B's. By them, credential replacement, the renames, proof, replay and the record took under 0.5 s after B's load.

### 3.3 Cleanup

| Step | Outcome |
| --- | --- |
| Restored committers (A, B) closed | true, true |
| Committer closed, cluster stopped | true, true |
| Remote | `removed` |
| Probe kit retained | false (the condition for keeping it did not arise) |
| Work directory | `removed` (`.dev/p13g-work` absent afterwards) |
| Configuration copy | removed |

After the run the author listed `upms-gdrive:upms-probe-p13` separately in the owner's terminal: `directory not found`.

## 4. Verdict

**On this run, P-13's procedure passed at library level through Google Drive, under profile 0.60's oracle.** An F-ENV-sized instance was archived to the bound cloud target, and its database, object store, key store and credential files were destroyed. It was then restored twice from the target with only the kit:
- **Without the log (A):** the restore stayed closed until the unproven state was acknowledged, then opened with its scope contained. The acknowledgment authenticated with A's replacement owner credential. A matched the cut in every compared table, except that every `credential_hmac` differed, as §14.7 requires. Every replacement secret authenticated, every earlier secret was refused, and every payload decrypted. The post-archive revisions were absent.
- **With the surviving log (B):** the restore was proven and opened uncontained. Its credentials were replaced as A's were. It matched the cut in the same way, every payload decrypted, and the post-archive revisions were replayed.

Each restore took under 2 h 40 min against the proposed 4 h target.

This is **not** Gate 0 passage, implementation acceptance or deployment authorization. P-8 has not run. Whether a library-level P-13 counts for Gate 0 is for the owner (§8).

## 5. Limits

A later reading must keep these. Items 1 to 6 carry Astra's probe decision (6a review §6) and the earlier run's limits; items 7 and 8 are the author's.

1. **Library level.**
   - There is no daemon, socket or front end. The probe answered the restore's prompts itself.
   - SC-R6A-01 is closed only for the fresh-instance library path, by Astra's fifth 6a review. This run observed that path once; it does not establish authenticated recovery in general, serving-plane recovery or deployment.
   - The surviving log was stated to be the live writer's log in place (reading I-45). Resolution calls, had there been any, would have used one shared operations object (I-50).
2. **Gate binding.** The probe builds each gate from that restore's own database and key store. It does not exercise the mismatched pairing of F-R6A6A-01 (a gate or credential from another instance restored from the same archive). That refusal rests on `tests/test_credentials.py`.
3. **Paired substitutions.** For B, the source log physically survived the destruction; A was denied it as an input, not by its loss. Both restores used one downloaded and validated archive, in one process and one PostgreSQL cluster. B's time therefore reuses A's discovery.
4. **Comparison coverage.**
   - Table digests are counts and MD5 multiset fingerprints of row text, taken under quiescence at the cut. They are not per-row witnesses and resist no adversary.
   - The exclusions of `scope.containment`, `session.ended_by_restore` and `epoch` remain. Of the three, only scope containment is checked separately.
   - `credential_hmac` is the only newly excluded column, and the credential checks above stand in for it.
   - Containment was observed as stored state. Its consumers were not exercised (F-P13F-01).
   - "Every payload" covers the event payloads, not every protected field type.
   - Empty tables give no behavioral evidence for their record kinds.
5. **Timing boundaries.** Each restore time is discovery and validation plus `restore.begin`, with acknowledgment added for A. Fresh-database setup, the later instance opening, comparison and decryption are outside the sum. These are measured library phases, not an operational recovery time objective (RTO).
6. **Corpus, resources, transfer and cleanup.**
   - The data is synthetic.
   - Capture through the language identifier is not exercised at the envelope (1,000 tagged events).
   - The 70 GiB free-space check is a heuristic, and the writer ran without the pilot `allocation_bytes`.
   - The folder was assumed exclusive for the whole run.
   - Private configuration custody and the refresh-token assumption (P-15) are preconditions, not established here.
   - An interrupt at cleanup entry, SIGKILL and host failure are outside the cleanup guarantee. None arose.
   - The download came within 8% of the per-call timeout (§6).
7. **Restore paths not exercised.** No entry was unresolved, so `restore_resolution`, `restore_review`, reissue and the `replay_cannot_apply` refusal were not exercised at the envelope. They rest on the increment-6 and 6a tests. BK-11 (e), (g) beyond the test restore, and C3 in (c) and (d) are not built or not covered (I-56).
8. **Evidence status.** One host, one account, one network path, one run under this oracle. The 19–20 November run supplies no result for this oracle; this run does not revise that run's record.

## 6. Findings and observations

**F-P13S1-RUN-01 (open, routed to D4 §14 and the profile's P-13 procedure), updated; proposed severity raised from low to medium.**
- **Observation:** this run's download took 3,323 s at 3.13 MiB/s, 92% of the 3,600 s per-call timeout. The three envelope downloads so far ran at 3.61 (stage 1), 7.76 and 3.13 MiB/s, on the same host, account and archive size. Astra's script review put the failure point at about 2.89 MiB/s for this archive size. This run was 8% above it.
- **Interpretation:** at the F-ENV envelope, the fixed per-call timeout fails a restore whenever the link is a little slower than it was on two of the three runs. The download would then fail although the 4 h restore target still had more than an hour of margin. A larger archive moves the failure point up in proportion. This is the author's reading, not measured beyond these three runs.
- **Significance:** a slow link could make an otherwise healthy archive-mode restore fail at the envelope. That bears on whether archive mode recovers reliably, which P-13 exists to show.
- **Next question (D4):** should §14's transfers use a timeout scaled to the archive's size, a stall timeout based on progress, or resumable transfer? Any of them needs its own bounded review (Astra's script review, F-P13S1-RUN-01 row).
- **Asserter:** Claude (AI, Opus 5.5), the run's author. The severity change is proposed, not reviewed.
- **Revisit:** at the next change to §14's transfer design, or after a download over 3,600 s.

**F-P13F-RUN-01 (open, low, probe tooling), unchanged.** Hook points still keep only the last occurrence of each name, so A's points are lost (§3.2).

**Observation, not a finding: the upload was also slower** (5.47 MiB/s against 7.19), but at 53% of the timeout.

**Observation, not a finding: capture was faster than on 19–20 November** (3 h 27 min against 4 h 34 min, with the same seed). The cause is not investigated.

**No finding against the profile, D4 or the implementation** in what this run exercised, other than the timeout margin above, which an earlier record already raised.

## 7. Choices, variants and inspection

- **Choices.**
  - **Bound:** the parameters are the reviewed defaults (100,000 events, 10 GiB, 1,000 tagged, seed 13, folder `upms-probe-p13`). They are bound by profile 0.60 §6, Astra's probe decision and the owner's "Run P-13 now".
  - **Proposed, unaccepted (the author's):** 3 post-archive revisions and 2 post-archive captures; one discovery serving both restores; the comparison exclusions; the 70 GiB heuristic; the new credential places.
- **Variants.** One envelope run under this oracle, run unchanged from the reviewed hash. Nothing was changed after seeing its results. The earlier envelope run (19–20 November) used the script's profile 0.58 revision. The script was revised for profile 0.60 without seeing any 0.60 result; those changes followed increment 6a's design.
- **Retained.**
  - Retained: the result JSON (checks, sizes, spans, the ordered hook events, cleanup) and this record.
  - Not retained: the archive and probe kit (deleted after the pass, as designed), both restored instances and the replacement secrets.
  - The progress log (`.dev/runs/p13g/run.log`) is local only.
- **Tensions.** The author relied on Astra's fresh tension search in the 6a review (§7) and found nothing new. This record makes no D1 or D2 judgment.

## 8. Follow-up

- **Owner decision:** whether this library-level P-13 run under profile 0.60 counts as P-13's evidence for Gate 0.
- **P-8** remains to run for Gate 0.
- **F-P13S1-RUN-01** (proposed medium) and the language-tagging cost finding stay open at D4.
- **Next profile revision:** its §6 run summary should cite this run, alongside the carried F-D451-01. Profile 0.60 is ratified and is not edited in place.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-173.
