# Critical reading of Amendment 8 draft 1 and Amendment 7 draft 2

24 December 2026 · Claude (AI, Opus 5.6), a subagent. **Same model family as the author: this is not the independent review.** Nothing here is evidence for a case, and nothing is accepted.

Read: Amendment 8 draft 1 (`75b502db…`), Amendment 7 draft 2 (`349dd088…`), tree at `d0a90b4`. "A8 l.27" means line 27 of Amendment 8. Code paths are below `src/upms`. Experiments ran in a copy of the tree on throwaway databases.

**Result.** Amendment 8 should not go out as it stands: read literally, point 3 refuses almost every upgrade and the versions table all of them (8-1 to 8-3). Its core, one transaction and the comparison before the commit, held. Amendment 7 needs small repairs. No parent text was found false, so there is no SERIOUS CHALLENGE.

## Amendment 8

### 8-1 (high) Point 3 refuses every upgrade from the second archive on

A8 l.27 allows only commits "that record the making of that archive" after its cut. A later archive on a single-copy target also commits that the **earlier** copy is `replaced`, after its own cut (`backup.py`, `_apply_policy`). The same holds for a dated target beyond `keep_latest`.

| Case (`R1/probe1.log`) | Commits after the cut of the last good archive |
| --- | --- |
| First archive ever | 3: staged, verified, current |
| Every later archive, single copy | 4: the same, and `replaced` for the earlier archive |
| Good archive, then an orderly stop whose own archive misses its 120 s | 6: those 4, then `staged` and `failed` of another archive |

The last case matters: every orderly stop starts an archive (D4 §14.5). A store whose archive takes longer than 120 s can then never satisfy the point after a normal stop. The time-out was forced in the probe, not reached by size.

T16(a) does not show this if its instance has made only one archive.

### 8-2 (high) A pending purge makes point 3 unmeetable or a matter of luck

A8 l.74 says a pending purge does not stop an upgrade. While a purge is held or failing, the scheduler commits on each pass, even if nothing changes (`purge.py` l.475, `_mark_missed`). It also does so while the shutdown archive is built. Measured with a held purge (`R1/probe2.log`, case D): 4 positions in 3 s, and positions 36 and 37 after the cut 33 of the shutdown archive. Those two left **no row and no log entry**, so the command can neither assign them to the archive nor say what they were.

**Replacement for point 3 (covers 8-1, 8-2 and 8-4):**

> 3. **An archive first.** The last verified archive (§14.5) is still at its target, and the command verifies its outer signature now. After its cut, no row outside `serving` and no log entry was written except those of `archive_copy` entries (§14.1), of whichever archive. A commit position that left neither a row nor a log entry does not count. Otherwise the command refuses and says how far the archive reaches.

Limit of this wording: some internal commits change a row in place and leave no position on it, for example a deletion's purge state (`purge.py` l.631, l.647). The command cannot see them. I believe the loss is harmless, because a restore runs the purge again from the log. I did not test it. The author should list these commits.

### 8-3 (high) The versions table rejects every database, read literally

A8 l.41-42 speak of "1 to 40". The code has no steps 27, 28, 29, 34, 35 and 37 (`db/migrate.py`, `MIGRATIONS`). No database records all of 1 to 40, so each falls into the row "Not all of 1 to 40": `REJECT`. The text says only "There is no step 42".

**Replacement:** in both rows "every step of this code up to 40" and "not every step of this code up to 40". Last line: "There are no steps 27 to 29, 34, 35, 37 and 42."

Also, "Recorded steps" should be "Steps recorded as applied". The registry has a second state, `running` (`db/migrate.py`, `_BOOTSTRAP`). Add a row: "A step begun and not finished | `REJECT` | `REJECT` | does not occur".

### 8-4 (high) Nothing requires that the archive still exists

Point 6 says there is no way back except a corrected build or an archive. Point 3 can be met from the inventory alone. The inventory says `current` even if the file was removed or damaged since, and it stores no digest of the file. An upgrade could then commit with nothing to return to. The check is possible without the owner's kit for a local file (`archive.verify_signed_copy`). For a remote target it needs a download; the author must decide whether to accept that cost.

**Replacement:** in 8-1/8-2 above. In T16(a) add after "an archive that misses one commit": "an archive that is missing or damaged at its target".

### 8-5 (medium) After an interruption, the instance can serve before the command is run again

A8 l.29 says "Until then the instance does not serve". The text names nothing that makes this true. After the commit, the registry is this code's, so a new `upmsd` passes its check and serves without the command's own check. Before the commit, an older build can start: the tree at `d623bf4` does not know the launch record. That start is harmless only if the rerun repeats every check. T16(a) never starts the instance **before** the rerun. It also never gives an attempt up. Today `abandon_prepared` (`upgrade.py` l.697) removes the record without reading the registry, so it would also accept an attempt that has committed.

**Replacement for point 5:**

> 5. **After an interruption** the registry decides. Before the transaction the command writes a durable mark; `upmsd` of this code refuses to start while it stands. If the registry is the old one, the upgrade can be run again, with every check of points 1 to 4, or given up. If it is this code's, it cannot be given up: the command checks it, removes the mark and finishes. Any other registry is refused.

In T16(a) replace "After each: look, run the command again, start" by "After each: look; start, which is refused; then run the command again and start. Once before and once after the commit, give the attempt up instead".

### 8-6 (medium) "Restore of an archive" below schema 40 is not a faithful `MIGRATE`

A8 l.42 admits an archive "if every step above the archive's highest is plain SQL".

- **The condition is unclear.** Steps 32 and 40 also need `VACUUM FULL` outside a transaction. By point 2 they are unfit; the restore code admits them, because it looks only at the kind `ddl` (`restore.py` l.138). In the strict reading no archive below 40 can be restored, although point 2 names that as the way.
- **The rows can differ.** A restore creates the present schema first and then loads the old rows. Later steps that change rows therefore never see them. `restore.py` repeats some of those changes, not all. I loaded seeded data of eight older schemas in the way `_load` does and compared it with the same data migrated step by step (`R1/restore1.log`):

| Archive's schema | Loads | Rows compared with the stepwise migration |
| --- | --- | --- |
| 40, 36, 33 | yes | equal |
| 29, 20 | yes | a destroyed key lacks `wrapped_removed_position` (step 30) |
| 17 | yes | the same, and a base backup covers `[5,10)` instead of `[0,10)` (step 18) |
| 10, 4 | yes | the base backup as above; the key case does not exist there |

The key difference looks harmless: every reader I found falls back to `destroyed_position`. The backup difference may not be. `deletion.py` l.861 uses the lower bound to list the copies that may still hold a deleted unit's key, so a report could omit one. **I proved the different rows, not a wrong report.** The probe repeats `_load`'s statements; it did not restore a real old archive.

**Replacement in the table:** "`MIGRATE`; the restore repeats, for the loaded rows, every change of rows that a later step makes". The restore code then needs steps 18 and 30. This may be a product fault independent of the amendment.

### 8-7 (medium) A wrong product can pass the last part of X10

A8 l.61 asks that "the next one decides the entry by §14.2". A product that voids every entry left behind by a refused start passes, if the test only looks for a decision. §14.2 (line 742) says steps 3 and 4 run, so an entry whose preconditions hold is committed.

**Replacement:** "the next one commits the entry, whose preconditions still hold, once and with its allocated identities; with the grant narrowed in between, it voids it; the retry gets that stored answer, and a restore agrees with it".

### 8-8 (medium) Point 4 leaves one ratified sentence standing

A8 l.53 names D3 0.3, the allocations and the directions of 14 December. It does not name the owner's ratification of 15 December (`UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md`, l.15): "The existing pre-write refusal governs pending upgrades until a production profile is qualified and authorized." That contradicts §5.4 for every upgrade.

**Add to point 4:** "For a plan that §5.4 admits, the sentence of the ratification of 15 December 2026 that keeps the pre-write refusal until a production profile is authorized no longer applies."

The refusal of an instance enrolled in Gate B stands only in point 4, which does not enter D4. **Add to §5.4 point 1:** "It refuses an instance that is enrolled in Gate B." My keyword search of 0.42 and the Gate B owner records found no further conflict; I did not read them in full.

### 8-9 (medium) Three rules of 11 December are lost, not replaced

A8 l.53 replaces M1 to M6 as a whole.

| Rule | What is lost | Shortest repair in §5.4 |
| --- | --- | --- |
| M6 | The owner stops `upmsd`, every worker **and `upms-backup`** first. A worker holds no lock on the host (`worker.py`, `Guard`), and the worker of `d623bf4` never reads the registry. Left running, it can reconnect after the upgrade | Point 1: "Before it, the owner stops `upmsd`, every worker and `upms-backup`, also those of an older build." |
| M5 | The check of the registry at each request and again when a logged entry is authorized. X10's first part needs it | Serving: "`upmsd` checks the registry again at each request and before it commits a logged entry." |
| M2, M4 | A typed refusal that names its reason; a process never clears its own fence | "Each refusal is `schema_unsupported` or `unsupported_in_slice` and names its reason (§18). A process never clears its own fence." |

### 8-10 (low) Smaller wording that is wrong or cannot be checked

| Place | Problem | Replacement |
| --- | --- | --- |
| Point 2, l.26 | "changes no existing row … refused before anything is written". The command cannot know this beforehand; only point 4 finds it, after writing. T16(a) tests exactly that case | "Every pending step is declared in this code as plain SQL that needs no work outside the transaction and changes no existing row outside `serving`. … Point 4 catches a wrong declaration." |
| §14.2, l.47 | "The next start that this schema admits" says nothing clear | "The next start whose schema check passes decides it …" |
| Serving, l.32 | "commits nothing more". The session is checked when a transaction begins (`committer.py` l.384), so one that has begun can still commit | "begins no further transaction and exits" |
| Limits, l.81 | §14.2 gives the log no version | "Archives carry the schema versions (§14.5). The log has no version of its own; a change of its entries needs its own rule." |

## Amendment 7

Draft 2 gives what the parents ask (annex 6.32 T145, D2 1.18 §9.4) and closes F-T145-01 to -04, -07 and -08. For -05 and -06 a part is open (7-1, 7-3).

### 7-1 (medium) A wrong E2 summary passes

The note checks the summaries of E1 segments only. By the trial (F-T145-06) no plan can show an error in an E2 summary, because E2 never rules out a segment by it. So the row's own wrong behaviour, "merged summary built from one input segment", passes in E2. The same holds for a deleted record's identifier left in an E2 summary. The author's test in `snap-C8` already looks at both tiers; the text does not ask for it.

**Replacement:** "The summary of every published E1 segment holds exactly the terms, and that of every published E2 segment exactly the identifiers, that the reference finds in the segment's records."

### 7-2 (medium) The conditions for (b) cannot be met by a divided run as planned

100,000 records at 256 per segment are 391 segments. Ten plans for each E1 segment are 3,910 pairs of plan and segment. The note asks for 50 broad plans, and the trial says the other plans match at most 2 records.

| Processes | Broad plans per share | Pairs possible, at most | Needed per share |
| --- | --- | --- | --- |
| 1 | 50 | 6,100 | 3,910 |
| 2 | 25 | 3,050 | 3,910 |
| 8 | 6 | 738 | 3,910 |

E2 is tight even undivided: 200 matching issue plans with 2 records each reach at most 400 of 391 segments. It works only if issue plans may be alternatives. The text also gives the 50 alternatives no place among its four groups.

**Replacement:** in "Record": "… and every share meets the conditions under "Plans" on matches in segments; in (b) all shares together meet them." In "Plans": "Plans of every group may be alternatives. In (b) at least 50 plans with an exclusion are alternatives that match 50 to 100 records."

### 7-3 (low) "Read from the records' text" is seen only through the product's own report

The trial's check reads the status that the product gives to each segment. A product that reads the text and reports "evaluated" passes.

**Add:** "For a single word that matches nothing, the test itself counts the reads of records' text: there is none for an indexed record."

### 7-4 (low) Two gaps that "What is given up" does not name

- **No plan has a stated language.** English plans gave 204 of 400 incomplete results in the trial, so draft 2 uses undetermined language only. A fault in the route for a stated language is not found. Add it to the list, or add to (c): "40 further plans in English over the English spans".
- **After the rebuild no condition on matches applies.** "Published at the first comparison" leaves the rebuilt segments free. Replace by "published at either comparison".

### 7-5 (low) Part (c) does not say which records

Ordinals below 100 have numbers with fewer than three digits, so their own terms cannot be asked for. **Replacement:** "F-ENV ordinals 100 to 187".

### The questions of the brief

- **100 matches in (b):** acceptable. (c) has many matches over many small segments, and (a) over large ones. What stays unseen is a posting list with many thousand entries; the text says so.
- **Do sizes rest too much on the trial?** Not the conditions. The costs of (b) do: a large F-ENV record is about 150 bytes of text and then blanks (`tests/fenv8c.py`). Add to "What would reopen it": "another text of F-ENV (F-FS7-03)".

## What I tried to break and could not

- Steps 41, 43, 44 and 45 change no existing row, by reading the four files. Nothing in them needs work outside the transaction.
- Step 43 adds a check on observed times. The capture code of `d623bf4` always writes a time and `exact`, so its rows pass.
- A restart, `backup status` and a quiet daemon add no commit.
- Log entries of the older build: the handlers for deletion, lifecycle, sessions, scope controls and backup are nearly unchanged since `d623bf4`. By reading, the new code can decide them. **Not run**, because it needs both builds on one instance.
- An undecided entry at the upgrade is safe: point 3 refuses if anything was committed after the archive, and the local log stays in place.
- A closed, unproven restore: its own commits are later than any archive's cut, so point 3 refuses.
- Core §9.6: no lifted barrier and no erased content returned was found in the upgrade itself.
- The case "steps committed one by one" is caught by killing the command inside every step.
- A leaked deletion, a false prune and a wrong E1 merge cannot pass draft 2 of Amendment 7, as far as I can see.

## Closing questions

**Material findings.** 8-1 to 8-9 and 7-1, 7-2. No agents were launched.

**Realized results.** Yes: probe runs, none of them gate evidence, and I reviewed the T145 trial's results. Examined: which commits follow an archive's cut in seven situations; how rows of eight older schemas load. Not examined: a real upgrade by the command (it does not exist), old and new build on one instance, a real archive of an old schema, a remote target, a large store, a full disk, the online replica, step 36's change of segment rows (the data had none to change), and any run of T145.

**Variants.** The commit probe had two versions: the first did not hold the purge, because I replaced the wrong function; I corrected it after seeing that result, and case D counts only from the second. The restore probe had two: the first covered all schemas, hit its time limit and gave no result; the second took eight schemas chosen beside the steps that change rows. Selection: to reach the case, not to get an outcome. One author, one session.

**Accepted D1/D2 authority.** I relied on D2 1.18 §§3.3 and 9.4 to judge T145, and on no D1 text. For tensions I read D-217 (owner decision, 24 December 2026), the T145 trial, and the entries F-FS7-03 and F-FS7-04 in the scaling study and its integration check. Found: F-FS7-04 says the row cannot be run as written; the check adds that D2 §9.4 fixes no size, so the tension is with the evidence row, not with D2. F-FS7-03 concerns the text of F-ENV and D4 §9.1. Both are asserted by Claude and unreviewed; D-217 cites the two files by hash. I did not search D2's change history, its reviews, other branches or an issue tracker.
