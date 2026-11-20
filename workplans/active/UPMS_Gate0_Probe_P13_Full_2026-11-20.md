# UPMS Gate 0 Probe P-13: Destruction and Restore at the Envelope, Library Level, 19–20 November 2026

20 November 2026 · run and written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instruction "Run it now", after Astra's PASS of the script · **evidence record, not authority**: it accepts nothing and passes no gate

**P-13 passed at library level on this run, under SC-R6A-01's trusted-caller assumptions.** P-13 is defined by the ratified profile 0.58 §6 (`UPMS_Pilot_Profile_Binding_Candidate_0_58.md`, SHA-256 `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf`; `UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md`, `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759`). The run loaded an F-ENV-like instance, archived it to the bound cloud target and destroyed it. It then restored it twice from the target with the kit: A without the local log, B with the surviving log in place. Whether this library-level result satisfies P-13 for Gate 0 is the owner's decision (§8): authenticated recovery after a machine loss is not established (SC-R6A-01, open at D4).

## 1. Setup

| Item | Value |
| --- | --- |
| Target | `upms-gdrive:`, the owner's Google Drive remote of D-166 (type `drive`), probe folder `upms-probe-p13`, absent at admission |
| rclone | `rclone v1.76.0`, as the script read it. The version string is not an executable pin |
| Configuration | The owner's default rclone configuration. The author did not read it; the script made one checked copy and removed it at cleanup |
| Script | `probes/gate0/p13_full_round_trip.py`, SHA-256 `3c517c30a79f17f7d42454ae2524d74e293aef3b353c18cb3e45df6ffec4254c`, the hash Astra passed. It imports the stage-1 script `p13_stage1_round_trip.py` (`39f72b3c…`, unchanged) |
| Tests | `probes/gate0/test_p13_full.py`, `54e657f57dc6055c2b922ce031fc70d5295cb56ecbea4b2ecae3b8e4ec4a2af6`: 6 tests OK before the run, on small corpora with a local target and an rclone `local` remote |
| Code under test | Increment 6 as passed by Astra (commit `bf147a3`), unchanged since: `src/upms/restore.py` `1c035adffb67ba97f1626a13ef8c5cd3f8f96e1004e36393bfb9366610685c10`, `src/upms/backup.py` `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87`, `src/upms/archive.py` `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6`, `src/upms/logged.py` `76497e5198f0c0087d9366b462c5be78f7a3252e20f7bc99803173d8b2b420a5`, `src/upms/db/migrations/0003_restore.sql` `87bc314d6fc4ab2469ec143c30d8848778d2fb6c8a2489a461901b7b56de2693` |
| Script review | `UPMS_Gate0_Probe_P13_Full_Script_Astra_Review.md` (`4784c015f522ccce4b84a59552c01d4bedecd9a4dc707c054024eadf34e0f954`), **PASS** first time for one run; nonblocking F-P13F-01; seven limits this record must state (its §6, kept in §5 below) |
| Run | One run, 19 November 2026 20:17:33 to 20 November 04:55:37 UTC (8 h 38 min), in the owner's terminal: `.dev/env/bin/python -I probes/gate0/p13_full_round_trip.py --workdir .dev/p13f-work`, default parameters, exit status 0. Not interrupted |
| Output | `probes/gate0/results/p13_full.json`, SHA-256 `86520d2310f0362f90a990b54177b5d673d941634585a7ea99a784a6c548c7b9`, kept as printed |
| Host | The owner's workstation; 159.5 GB free at admission against the script's 70 GiB heuristic (5 × payload + 20 GiB) |

## 2. Corpus and procedure

| Quantity | Value |
| --- | --- |
| Events | 100,000 (seed 13), through the real capture path in a throwaway PostgreSQL cluster |
| Payload bytes | 10,737,418,240 (10 GiB); object store 10,740,318,240 bytes |
| Tagged events | 1,000 (2,048,000 payload bytes), captured with the language identifier bound |
| Untagged bulk | 99,000 events under a SQL `scope_config` fixture (`eligible_processors` empty), as in stage 1, for the open finding `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` |
| Logged operations before the archive | 3 permission revisions |
| Archive | 10,923,028,943 bytes (10.17 GiB), SHA-256 `c2c5048f…c48ae0b` (deleted with the folder), cut 101,005, 100,000 payloads in the manifest |
| After the archive | 3 permission revisions (5, 6, 7), logged; 2 captures, which are not logged |

The procedure, in order:
1. Generate the corpus.
2. Take digests at the cut.
3. Build and publish the archive.
4. Commit the post-archive operations.
5. Destroy the database (`DROP DATABASE … WITH (FORCE)`), the object store, the staging area and the key store. The local recovery log stays at its path.
6. Discover and validate from the target with the kit, once.
7. Restore A into a fresh database without the log: closed until acknowledged, then opened contained.
8. Restore B into another fresh database with the surviving log in place: proven, post-archive revisions replayed.
9. Compare each restore with the cut and decrypt every payload.
10. Clean up.

## 3. Observations

### 3.1 Checks

Every one of the script's 18 checks held, and `reasons` is empty.

| Check | Result |
| --- | --- |
| `publication_current`, `publication_sequence` (partial name, verify, move, record), `only_the_archive_on_target` | true |
| `digest_at_the_cut`: nothing committed between the digests and the archive's cut | true |
| `post_archive_operations`: 3 revisions committed and 2 captures made after the archive | true |
| `destroyed`: database, object store and key store gone; the local log kept in place | true |
| `discovery_exactly_one`: one candidate, none rejected, the expected one selected | true |
| `a_closed_until_acknowledged`: state `restore_unproven`, log source `archive`, the committer refused with `restore_unproven`, the warning shown | true |
| `a_opens_contained`: opened `open`, proof `unproven_acknowledged`, 1 of 1 scope contained, 1 restore line | true |
| `a_record_for_record`, `a_every_payload_decrypts` (100,000 of 100,000), `a_post_archive_revisions_absent` | true |
| `b_proven`: state `open`, proof `proven`, no contained scope, no unresolved entry | true |
| `b_record_for_record`, `b_every_payload_decrypts` (100,000 of 100,000), `b_post_archive_revisions_replayed` (5, 6, 7 equal to what was committed) | true |
| `post_archive_captures_lost_as_specified`: neither restore holds the 2 post-archive captures (captures are not logged; core 6.29 §12.7) | true |
| `restore_time_within_target`: A 6,879 s and B 6,718 s against the proposed 14,400 s | true |

Neither restore left an unresolved entry. Restore A therefore exercised containment and acknowledgment, but not resolution (`restore_resolution`) or review (`restore_review`).

### 3.2 Sizes and times

The spans overlap; they are not additive phases.

| Measure | Value |
| --- | --- |
| Corpus generation | 4 h 34 min (bulk 16,123 s, tagged 317 s) |
| Archive build | 929 s (15.5 min) |
| Upload (`target.put`) | 1,449 s (24.1 min), **7.19 MiB/s** |
| Writer, whole | 2,386 s (39.8 min) |
| Download in discovery (`discover.fetch`) | 1,343 s (22.4 min), **7.76 MiB/s**, 37% of the 3,600 s per-call timeout |
| Discovery and validation, whole | 1,404 s |
| `restore_a.begin` (fresh-instance load, proof, record) | 5,475 s (1 h 31 min) |
| `restore_a.acknowledge` | 0.1 s |
| `restore_b.begin` (load, proof, replay of 3 entries, record) | 5,314 s (1 h 29 min) |
| Comparison and payload decryption, per restore | 3.0 s and 13.7 s |
| **Restore time A** = discovery + begin + acknowledge | **6,879 s (1 h 55 min)**, 48% of the target |
| **Restore time B** = discovery + begin | **6,718 s (1 h 52 min)**, 47% of the target |

In restore B, the hook points show the load taking all but about 0.15 s of `begin`: proof, replay and the restore record took under a second.

### 3.3 Cleanup

| Step | Outcome |
| --- | --- |
| Restored committers (A, B) closed | true, true |
| Committer closed, cluster stopped | true, true |
| Remote | `removed` |
| Probe kit retained | false (the condition for keeping it did not arise) |
| Work directory | `removed` |
| Configuration copy | removed |

After the run the author listed `upms-gdrive:upms-probe-p13` separately in the owner's terminal: `directory not found`.

## 4. Verdict

**On this run, P-13's procedure passed at library level through Google Drive.** An F-ENV-sized instance was archived to the bound cloud target, and its database, object store and key store were destroyed. It was then restored twice from the target with only the kit:
- **Without the log (A):** the restore stayed closed until the unproven state was acknowledged, then opened with its scope contained. It matched the cut in every compared table, every payload decrypted, and the post-archive revisions were absent.
- **With the surviving log (B):** the restore was proven and opened uncontained. It matched the cut, every payload decrypted, and the post-archive revisions were replayed.

Each restore took under 2 hours against the proposed 4 h target.

This is **not** Gate 0 passage, implementation acceptance or deployment authorization. P-8 has not run, and whether a library-level P-13 counts for Gate 0 while SC-R6A-01 is open is for the owner (§8).

## 5. Limits

A later reading must keep these. Items 1 to 7 are the seven limits of Astra's review (§6); item 8 is the author's.

1. **SC-R6A-01 and trusted callers.** The probe passed the owner's identity and every confirmation, standing in for the owner's re-authenticated direct entry. The credential-verification server key is not archived, so authenticated machine-loss recovery is not established. Neither are serving-plane recovery or deployment. The surviving log was stated to be the live writer's log in place (reading I-45); the probe kept the file at its path, which is the in-place case, not a copy. Resolution calls, had there been any, would have used one shared operations object (I-50).
2. **Paired substitutions.** For B, the source log physically survived the destruction; A was denied it as an input, not by its loss. Both restores used the same downloaded and validated archive, in one process and one PostgreSQL cluster. B's time therefore reuses A's discovery rather than measuring a second download.
3. **Comparison coverage.** Table digests are multiset fingerprints (MD5 of sorted per-row MD5s) taken under quiescence at the cut. They are not concurrent-cut proofs or row-by-row witnesses.
   - The comparison excludes the columns a restore writes by design, `scope.containment` and `session.ended_by_restore`, and the table `epoch`.
   - Decryption covers event payloads.
   - Empty tables give no behavioral evidence for their record kinds.
   - **F-P13F-01:** containment was observed as state (the open state and the stored markers). Its consumers were not exercised: no denied-caller read, no capture with an eligible processor, no earlier session ended. Those behaviors rest on `tests/test_restore.py`, not on this run.
4. **Timing boundaries.** Each restore time is discovery and validation plus `restore.begin`, with acknowledgment added for A. Fresh-database setup, the later instance opening, comparison and decryption are outside the sum. These are measured library phases, not an operational recovery time objective (RTO).
5. **Corpus and resources.**
   - The data is synthetic.
   - The configuration row is a SQL fixture, with 1,000 tagged events and an untagged bulk. Capture through the language identifier is not exercised at the envelope.
   - The 70 GiB free-space check is a heuristic: it reserves nothing and measures no peak use.
   - The writer ran without the pilot `allocation_bytes`, so the allocation policy is not qualified.
6. **Transfer and cleanup.**
   - The download used 37% of the 3,600 s per-call timeout this time (F-P13S1-RUN-01 stays open).
   - The folder was assumed exclusive for the whole run.
   - Private configuration custody and the refresh-token assumption (P-15) are preconditions, not established here.
   - The cleanup outcomes are those of §3.3. `probe_kit_retained` reports the condition for keeping the kit, not its presence (F-P13S1RR-02).
   - An interrupt at cleanup entry is outside the cleanup guarantee (F-P13S1RR-01), and so are SIGKILL and host failure. None arose.
7. **Evidence status.** One host, one account, one network path, one run.
8. **Restore paths not exercised.** No entry was unresolved, so `restore_resolution`, `restore_review`, reissue and the `replay_cannot_apply` refusal were not exercised at the envelope (§3.1). They rest on the increment-6 tests.

## 6. Findings and observations

**F-P13S1-RUN-01 (open, low, D4 §14 and the profile's P-13 procedure), updated.** This run's download took 1,343 s at 7.76 MiB/s, against 2,885 s at 3.61 MiB/s in stage 1. The same archive size on the same host and account ran at speeds a factor of 2.1 apart. The fixed timeout's margin therefore depends on the link at the time, so one fast run does not close the finding. Revisit: unchanged.

**F-P13F-RUN-01 (new, low, probe tooling; author's): hook points keep only the last occurrence of a name.**
- **Observation:** `times_s.points` maps each hook event to one time. Both restores emit `restore.after_load`, `after_proof`, `after_replay` and `after_record`, so only B's times survive. A's are lost, though its spans and the ordered `events` list remain.
- **Interpretation:** an inspectability gap in the probe's output, not in the product. It does not affect any check or restore time.
- **Next question:** should a later probe key points by restore or keep every occurrence?
- **Revisit:** at the next probe built on the stage-1 clock.

**Observation, not a finding: the fresh-instance load is slower than stage 1's scratch load.**
- `restore.begin` took about 5,400 s.
- Stage 1's test restore of an archive of nearly the same size into a scratch database took 2,165 s.
- `begin` also creates the instance, its schema and its key store, but the hook points place nearly all of its time in loading. The cause is not investigated.
- The margin to the 4 h target is about 2 hours, so this bears on the target only for larger archives or slower hosts.

**Observation, not a finding: capture slowed over the run, as in stage 1.** The first 6,000 events took 11.5 min. Later batches of 5,000 took 11 to 18.5 min, the longest in the second half.

**No finding against the profile, D4 or the implementation** in what this run exercised.

## 7. Choices, variants and inspection

- **Choices.**
  - **Bound:** the parameters are the reviewed defaults (100,000 events, 10 GiB, 1,000 tagged, seed 13, folder `upms-probe-p13`). They are bound by profile 0.58 §6 and the owner's "Run it now".
  - **Proposed, unaccepted (the author's):** 3 post-archive revisions and 2 post-archive captures; one discovery serving both restores; the comparison exclusions; the 70 GiB heuristic.
- **Variants.** One envelope run; nothing was changed after seeing its results. Before it, the author ran small smoke runs and the 6 tests during development. The script passed its review first time and ran unchanged.
- **Retained.** The result JSON (checks, sizes, spans, the ordered hook events, cleanup) and this record.
  - Not retained: the archive and probe kit (deleted after the pass, as designed) and both restored instances.
  - The progress log (`.dev/p13-full.log`) is local only.
- **Tensions.** The author relied on Astra's fresh tension search in the script review (§7) and found nothing new. This record makes no D1 or D2 judgment.

## 8. Follow-up

- **Owner decision, SC-R6A-01 (open at D4).** Authenticated recovery after a machine loss needs one of two things:
  - **(a)** archive the credential-verification server key with the kit's protection;
  - **(b)** replace credentials on restore, authorized by the recovery kit.

  The author leans to (b) (proposed). The owner also decides whether this library-level P-13 counts for Gate 0 before that is closed.
- **P-8** remains to run for Gate 0.
- **F-P13S1-RUN-01** and the language-tagging cost finding stay open at D4.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-172.
