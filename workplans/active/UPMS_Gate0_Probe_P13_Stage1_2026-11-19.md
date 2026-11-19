# UPMS Gate 0 Probe P-13, Stage 1: the Archive Round Trip at the Envelope, 19 November 2026

19 November 2026 · run and written by Claude (AI, Opus 5.5) under the owner's delegation (D-147) and the owner's instruction "Stage 1 now", after Astra's PASS of the script · **evidence record, not authority**: it accepts nothing and passes no gate

**This is a stage-1 archive round trip, not a P-13 pass.** P-13 is defined by the ratified profile 0.58 §6 (`UPMS_Pilot_Profile_Binding_Candidate_0_58.md`, SHA-256 `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf`; `UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md`, `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759`). Its procedure destroys the instance and restores it from the cloud target with the kit, then repeats with a surviving local log. Restore (increment 6) is not built. Stage 1 runs everything of P-13 that is built: loading at the envelope, the archive build, publication to the bound cloud target, discovery and validation from the target with only the kit, the test restore into a scratch database, payload decryption and a row-for-row comparison.

## 1. Setup

| Item | Value |
| --- | --- |
| Target | `upms-gdrive:`, the owner's Google Drive remote of D-166 (type `drive`), probe folder `upms-probe-p13`, absent at admission |
| rclone | `rclone v1.76.0`, as the script read it. The version string is not an executable pin |
| Configuration | The owner's default rclone configuration. The author did not read it; the script made one checked copy and gave it to the writer, discovery and the purge (F-P13S1-03) |
| Script | `probes/gate0/p13_stage1_round_trip.py`, SHA-256 `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348`, the hash Astra passed |
| Tests | `probes/gate0/test_p13_stage1.py`, `6461dde984eca9dc880ad25ab687d680fbe8e807f25ef36b760f801abb046735`: 16 tests OK in 438 s, on small corpora with a local target and an rclone `local` remote |
| Code under test | `src/upms/backup.py` `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67`, `src/upms/archive.py` `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6`, `tests/pgcluster.py` `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` |
| Script review | Three Astra reviews: `UPMS_Gate0_Probe_P13_Stage1_Script_Astra_Review.md` (NO-PASS), `…_Repairs_Astra_Review.md` (NO-PASS) and `…_Second_Repairs_Astra_Review.md` (`9d03eae56807d161031c66c4102becbc03300659bfad056206f4549abd6e1fba`, **PASS** for one run; nonblocking F-P13S1RR-01 and RR-02) |
| Run | One run, 19 November 2026, 09:57:25 to 16:15:33 UTC (6 h 18 min), in the owner's terminal: `.dev/env/bin/python -I probes/gate0/p13_stage1_round_trip.py --workdir .dev/p13-work`, default parameters, exit status 0. Not interrupted |
| Output | `probes/gate0/results/p13_stage1.json`, SHA-256 `da2c48ebc1a8c45e049fa063080aec82f31bb45608059bd1290e8b4c3f0e6dba`, kept as printed |
| Host | The owner's workstation; 159 GB free at admission against the script's 50 GiB heuristic |

## 2. Corpus

| Quantity | Value |
| --- | --- |
| Events | 100,000 (seed 13), through the real capture path in a throwaway PostgreSQL cluster |
| Payload bytes | 10,737,418,240 (10 GiB); object store 10,740,318,240 bytes |
| Tagged events | 1,000, 2,048,000 payload bytes, captured with the language identifier bound |
| Untagged bulk | 99,000 events, captured with the identifier unbound under a SQL `scope_config` fixture (`eligible_processors` empty), a supported configuration. The reason is the open finding `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` (`2da64129…`): F-ENV cannot be captured through the identifier in practical time |
| Logged operations | 3 (permission revisions) |
| Canonical records / rows | 102,004 records, 909,261 rows in 32 tables |

## 3. Observations

### 3.1 Checks

Every check the script makes held, and `reasons` is empty.

| Check | Result |
| --- | --- |
| `publication_current`: one publication, state `current`, no failure | true |
| `publication_sequence`: exactly partial name, verify, move, record, in that order | true |
| `only_the_archive_on_target`: the folder held only the archive after publication | true |
| `discovery_exactly_one`: one candidate, no rejection, the expected one selected | true |
| `test_restore_ok`: signature matches the kit, `cut_matches`, row counts match, 8 of 8 log entries authenticated with no trailing bytes, no missing scope keys | true |
| `table_population`: the manifest's table set equals the live canonical set (32 tables) | true |
| `record_for_record`: every table's multiset digest equal, live against restored (909,261 rows, no differing table) | true |
| `every_payload_decrypts`: 100,000 payloads referenced and in the archive, none mismatched or undecryptable; 100,004 sealed records checked, none undecryptable | true |
| `build_within_pin_bound`: 1,007 s against `PIN_SECONDS` 7,200 | true |

### 3.2 Sizes and times

The spans overlap; they are not additive phases (Astra's review §5).

| Measure | Value |
| --- | --- |
| Archive size | 10,922,706,320 bytes (10.17 GiB), SHA-256 `3d31166e…e5e543d` (deleted with the folder), cut 101,005 |
| Corpus generation | 4.04 h (bulk 14,096 s, tagged 450 s) |
| Archive build | 1,007 s (16.8 min) |
| Upload (`target.put`) | 1,996 s (33.3 min), **5.22 MiB/s** |
| Verify, move, listing | 0.4 s, 1.9 s, 3.3 s |
| Writer, whole | 3,009 s (50.2 min) |
| Download in discovery (`discover.fetch`) | 2,885 s (48.1 min), **3.61 MiB/s** |
| Discovery and validation, whole | 2,943 s |
| Test restore into the scratch database | 2,165 s (36.1 min) |
| Digests, live and restored | 2.9 s each |

### 3.3 Cleanup

| Step | Outcome |
| --- | --- |
| Committer closed | true |
| Cluster stopped | true |
| Remote | `removed`: purged after a listing showed only this archive, then confirmed `directory not found` |
| Probe kit retained | false (no archive may remain) |
| Work directory | `removed` |
| Configuration copy | removed |

After the run the author listed `upms-gdrive:` separately in the owner's terminal: no `upms-probe-p13` folder exists.

## 4. Verdict

**The stage-1 archive round trip passed at the envelope through Google Drive.** On this run, an F-ENV-sized instance was archived through the real writer sequence to the bound cloud target. It was found again there from the kit alone, validated, loaded into a scratch database, and matched the live instance in every canonical table with every payload decrypting.

This does **not** pass P-13. Not done:
- the destruction of the instance's data directory, local log and local key store;
- the restore from the cloud target, the unproven restore staying closed until acknowledged and then opening contained;
- the repeat with a surviving local log;
- the total restore time against the proposed 4 h instance target.

Gate 0, operational restore and deployment remain unestablished.

## 5. Limits

A later reading must keep these. They come from Astra's reviews (the last one's §6) and the author.

- **Scratch load, not restore.** The scratch database load is not §14.5's full operational test restore, nor §14.4's fresh-instance restore with its unresolved-copy record, replay and containment.
- **Digest comparison.** Table digests are multiset fingerprints (MD5 of sorted per-row MD5s) under quiescence. They are not concurrent-cut proofs or literal row-by-row witnesses. Serving-plane tables and `upms_meta.tenant` beyond `cut_matches` are not compared.
- **Corpus.** The configuration row is a SQL fixture and 99% of the payload is untagged. Capture through the language identifier is not exercised at the envelope.
- **Allocation and disk.** The writer ran without the pilot `allocation_bytes`, so stage 1 does not qualify the allocation policy. The 50 GiB free-space check is a heuristic; it neither reserves capacity nor measures peak use.
- **Build timing.** `build_within_pin_bound` compares the wrapper's measured duration, not the pin's exact lifetime; D-169's boundary-check limitation remains.
- **The 3600 s per-call timeout.** The download took 80% of it (§6).
- **Folder exclusivity** was assumed for the whole run; the pre-purge listing is a check, not a reservation.
- **Custody.** Private configuration custody and the refresh-token assumption (P-15, passed separately for this build, account and date) are preconditions, not established here.
- **Interruption.** SIGKILL or a host failure would leave artifacts and no output. F-P13S1RR-01: an interrupt at cleanup entry, before the mask, is outside the cleanup guarantee. F-P13S1RR-02: `probe_kit_retained` reports the condition for keeping the kit, not its presence. Deferred SIGTERM or SIGHUP would report `error_SystemExit`, SIGINT `error_KeyboardInterrupt`. None of this arose: the run was not interrupted.
- **One run,** at one time, from one host and one network path.

## 6. Findings

**F-P13S1-RUN-01 (open, low, routed to D4 §14 and the profile's P-13 procedure): the download is within 25% of the per-call timeout.**
- **Observation:** the single-call download took 2,885 s at 3.61 MiB/s, against the 3,600 s per-call timeout of the target methods. At this archive size, a link below about 2.89 MiB/s would fail the fetch. The upload ran at 5.22 MiB/s.
- **Interpretation (author's):** for full P-13 and for operational restore on a slower or contended link, the fixed timeout is a likelier failure than any defect in the archive. A timeout scaled to the archive's size, or a resumable transfer, would remove it.
- **Next question:** should the restore path's transfer timeout be bound to the archive size, before full P-13 runs?
- **Revisit:** when increment 6 is specified, or if a later run's fetch exceeds 3,000 s.

**Observation, not a finding: capture slowed over the run.** The bulk rate fell from about 8.5 events/s (10:14 to 10:24 UTC) to about 6.6 events/s (13:37 to 13:49 UTC) as the instance grew. Generation is probe setup, not a measured P-13 quantity, and the cause is not investigated. It bears on capture latency qualification only if confirmed on the serving path.

**No finding against the profile, D4 or the implementation** in what stage 1 exercised.

## 7. Choices, variants and inspection

- **Choices.** The parameters are the script's reviewed defaults: 100,000 events, 10 GiB, 1,000 tagged, seed 13, folder `upms-probe-p13`. Their binding is profile 0.58 §6 ("F-ENV-like synthetic data at the §14.2 envelope") and the owner's "Stage 1 now". The tagged count, the untagged bulk and the sentence-shaped synthetic text are the author's choices (proposed, unaccepted).
- **Variants.** One envelope run; no parameter was changed after seeing its results. Before it, the author ran small smoke runs and the 16 tests during development. The corpus text shape was changed once after timing trials: unpunctuated text was quadratic in the identifier, so the author switched to sentence-shaped text with an untagged bulk. The criterion was completing generation in hours; no result of this run selected it.
- **Retained.** The result JSON (sizes, times, checks, cleanup, ordered hook events) and this record. **Not retained:** the archive and the probe kit (deleted after the pass, as designed) and the synthetic instance. The progress log (`.dev/p13-stage1.log`) is local only.
- **Tensions.** The author relied on Astra's tension search of the third review (§7) and found nothing new; this record makes no D1 or D2 judgment.

## 8. Follow-up

- **Increment 6 (restore)**, then the full P-13 with destruction, kit restore, the surviving-log repeat and the 4 h target.
- **F-P13S1-RUN-01** is to be considered in increment 6's transfer design.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-172.
