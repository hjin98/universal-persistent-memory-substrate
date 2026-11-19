# UPMS Review Request: the Probe P-13 Script, Full Round Trip with Restore

19 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) and the owner's instruction "Prepare full P-13" · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the full P-13 probe script and its tests, and decide as stated in §3.** P-13 is defined by the ratified profile 0.58 §6. Its stage 1 ran at the envelope today (`UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md`: pass). You passed increment 6 within its stated scope, as fit for a **library-level** full P-13 with SC-R6A-01's trusted-caller assumptions declared (`UPMS_Slice_1a_Core_Increment_6_Fifth_Repairs_Astra_Review.md`). This script is that probe. It will be run once at the envelope (100,000 events, 10 GiB) through `upms-gdrive:`.

## What the script does

`probes/gate0/p13_full_round_trip.py` imports stage 1's script, which you passed, and reuses its corpus generation, clock, cluster start and stop, kit retention, rclone call and **cleanup** unchanged. It adds:

1. **Its own instance setup.** It is stage 1's, with the request key derived from the log key, as a restored instance's is (I-13). The local log is its own file in the work directory.
2. **Digests at the cut.** They are taken before the build, as stage 1's were. Each canonical table's rows at or before the cut are digested over every column except those restore writes on rows it did not create: `scope.containment` and `session.ended_by_restore` (**probe reading PR-1**). `epoch` is not compared, since every barrier advances it. Check `digest_at_the_cut` requires the archive's cut to equal the position read with the digests.
3. **After the archive:**
   - three logged permission revisions, which are in the log but not in the archive;
   - two captures, which are in neither, since captures are not logged.
4. **Destruction.**
   - The committer is closed, the database is dropped (`WITH (FORCE)`), and the object store, staging and key store are deleted.
   - The local log file is kept at its path for restore B alone (**PR-2**). Restore A is not given it, which stands in for its loss. One archive and one discovery serve both restores.
5. **Discovery** from the target with only the kit, once. Its time counts towards both restores' totals.
6. **Restore A, the log lost**, into a fresh database and data directory:
   - closed until acknowledged: `restore_unproven`, with the committer refusing to acquire;
   - acknowledged with the warning shown;
   - then open with every scope contained and one restore line;
   - record for record at the cut;
   - every payload read from the restored store and decrypted with the restored keys;
   - the post-archive revisions absent.
7. **Restore B, the log surviving in place:**
   - proven, with no containment and no unresolved entry;
   - record for record at the cut;
   - every payload decrypts;
   - each post-archive revision replayed with its exact entries.
8. **Both restores:** the post-archive captures are absent, as specified (core 6.29 §12.7).
9. **Restore time** for each is discovery plus that restore, against the proposed 4 h.
10. **The trusted-caller assumptions** are printed in the output (`trusted_caller`). The probe passes the owner's identity and the confirmations, states the log in place, and uses one shared operations object.
11. **Cleanup** is stage 1's, after the restored instances' committers are closed, each attempt reported.
12. **Disk admission** asks for 5 × payload + 20 GiB (**PR-3**), a heuristic like stage 1's.

**Tests:** `probes/gate0/test_p13_full.py`, 6 tests on a small corpus:
- a local-target pass and an rclone `local` remote pass, the latter purged, with the copy removed and the spans present;
- a failed check, which keeps the archive and the kit;
- an interrupt during restore A, which keeps the archive with PostgreSQL stopped and no process left;
- a non-empty folder, refused untouched;
- an existing work directory, refused.

**The author's results on 19 November 2026,** for your reading, not rerunning: 6 tests, OK in 97 s. One small run's output showed every check true, restore A closed then contained, and restore B proven with revisions 5 to 7 replayed.

**Projected at the envelope:**

| Step | Time |
| --- | --- |
| Generation | 4 h |
| Build | 17 min |
| Upload | 33 min |
| Download | 48 min |
| Each restore (load, 100,000 payloads published, replay) plus its comparison and decryption | perhaps 30 to 60 min |

That is about 7 to 8 h in all. F-P13S1-RUN-01, the download at 80% of the 3600 s per-call timeout, applies unchanged.

Everything here was written by Claude (Anthropic family); you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run the script, the tests or rclone.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `workplans/active/UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md` | `72392dcc3cedecdc44093351da377ad31d913910b6e9c387c5a0bb836520cdc6` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_6_Fifth_Repairs_Astra_Review.md` | `4e02acbc9c50dfc78e55341dc20b86a7415a180ad3f2fae2e8543c760c9aef55` |
| `src/upms/README.md` | `a823fdbf84e07adac109760097394e9305ee26d08870764d3c3399c0b7da98e0` |
| `src/upms/restore.py` | `1c035adffb67ba97f1626a13ef8c5cd3f8f96e1004e36393bfb9366610685c10` |
| `src/upms/backup.py` | `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` |
| `probes/gate0/p13_full_round_trip.py` | `3c517c30a79f17f7d42454ae2524d74e293aef3b353c18cb3e45df6ffec4254c` |
| `probes/gate0/test_p13_full.py` | `54e657f57dc6055c2b922ce031fc70d5295cb56ecbea4b2ecae3b8e4ec4a2af6` |

The repository is at commit `bf147a3` plus these two new probe files and a README row. Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Fidelity to profile 0.58 §6.** Does the procedure realize P-13's steps and pass conditions? Is any reading (PR-1 to PR-3), substitution (the log kept for B, one discovery for both) or omission material?
2. **The checks.** Can any pass vacuously or measure something other than what it names? Can a restore open, prove or compare wrongly and still pass?
3. **Safety.** Can anything of the owner's on the remote be deleted, or a credential-bearing copy be left without its removal being attempted? Is stage 1's cleanup still sound as reused, with restored committers and extra databases?
4. **Overall.** Is the script fit to run once against `upms-gdrive:` at the envelope? What limits must the evidence record state?

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Gate 0 Probe P-13 Full Script Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for running the script once against the owner's remote at the envelope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Gate0_Probe_P13_Full_Script_Astra_Review.md`.
