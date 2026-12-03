# UPMS owner questions, set 25: every open ruling in one place

**3 December 2026.** Written by Claude (Opus 5.5), under D-147. Nothing here is decided.

## What went wrong, and what this set does

Sets 10 to 16 (23 to 27 November) proposed changes to accepted texts, to be written into D4 0.52. That revision was then used for your search rulings (D-186 to D-190), and none of these proposals was ever written into an accepted text. Since then I reported only set 16 §§8 and 11 as open. **That was wrong: all the items below are open.**

Increment 16c closes the contract cases, and many of them cannot close until these are settled. An audit of the cases (3 December) added the items marked "new".

**This set replaces the open questions of sets 10 to 16.** Their fuller explanations stay valid and are cited, for example "11 §9".

## The question

**Shall I write the recommendations below into the accepted texts?** "Adopt as recommended" is enough. To change one, name its number.

If you adopt them:
1. I draft one revision of D4 and the evidence specification, and of the architecture core or its retrieval annex where a row says so.
2. Astra reviews the texts independently.
3. They come back to you for ratification. Nothing becomes binding before that.

**Part A** changes what the product promises or does, so it deserves your attention. **Part B** is technical wording.

## Part A. Decisions that change what UPMS does

### A1. Deleting more than about 4,000 items at once (14 §1)

Today a whole-scope deletion of a large memory is refused, because it does not fit one recovery-log entry. Nothing is lost, but the deletion cannot be made.
- **Recommended:** allow one deletion to span several linked log entries, so it survives a crash or restore as a whole.
- **Alternative:** state a maximum size. Simpler, but you could not delete everything in one step.

### A2. Destroying a deleted item's key while backups continue (11 §9, 12 §2)

Each new backup copies the key of every item waiting for destruction. One backup is always current, so the key is never destroyed and a deletion never reports "complete".
- **Recommended:** keep keys that await destruction in a small store that backups do not include. Deletions can then complete.
- **The cost:** if that store is lost, the affected keys are lost too. They belong only to deleted items, so this is harmless.

### A3. Restoring a backup taken before a redaction (13 §1)

A redaction replaces a text with a cleaned copy. If every backup of the cleaned copy is lost and an older backup is restored, UPMS withholds the original and lists the cleaned copy as missing.
- **Recommended:** keep this. Removed text never returns, and the loss is stated.
- **Alternative:** rebuild the cleaned copy from the original. That is a large mechanism for a rare case.

### A4. Repairing lost text from a backup at start-up (11 §4)

The text says start-up may fetch lost text from a backup. Backups are encrypted to your recovery kit, so start-up cannot read them.
- **Recommended:** make it a repair that you run with the kit. Until then the text reads as unavailable.

### A5. Search order when a task is named (16 §8, first challenge)

- **Recommended:** records linked to the requested task come first. Today another record can lead because it matches more words.

### A6. When an answer may say "nothing found" (16 §8, second challenge)

- **Recommended:** keep the strict rule, where every search method must have run. Newly saved text not yet embedded does not block the statement, but the answer names it.

### A7. Filtering by the time something was true (16 §8, third challenge)

No record in this version stores that time, so the filter can never work.
- **Recommended:** remove the filter from this version, and require the stored time and its test only in the version that adds it.

### A8. Restricted records in shared indexes and the local model (16 §11, 15 §5)

No one can read a restricted record in this version, because no restriction tag has a meaning yet. Two rules are ambiguous.
- **Recommended, indexes:** apply the restriction to each index entry, not to the whole index segment. Hidden records then affect nobody else's results.
- **Recommended, model:** the local embedding model never processes a restricted record until a rule for that tag exists.

### A9. The line "objections you cannot read may apply" (new)

Search results carry this line. Objections do not exist in this version, and you have not accepted the line as a product surface (D1 §11, D-123).
- **Recommended:** remove it until objections are built.

### A10. Whether a session can learn that a hidden coordination key exists (11 §5)

Two records may not share a key, so refusing a duplicate reveals that the key is taken. This reaches only your own sessions, about your own hidden keys.
- **Recommended:** accept and state it.

### A11. Correcting a text's detected language (new)

The architecture requires it to be correctable, but the correction operation has no field for it.
- **Recommended:** add the field, and re-index the text when it is corrected.

## Part B. Technical wording

"Keep" means the text will state what the code already does.

| # | Item | Recommendation | Source |
| --- | --- | --- | --- |
| B1 | Two definitions of the not-yet-indexed "delta" | One: eligible spans that no used, published segment covers (D4, evidence, D2) | 10 §1 |
| B2 | "Publish before 10,000 spans or 60 s" is unconditional | Meet it within the stated workload; otherwise report the delta's size and age (D4, retrieval annex) | 10 §2 |
| B3 | Matches through declared terms and tags have no truthful label | Add `declaration` and `tag` (D4, retrieval annex) | 11 §1 |
| B4 | The segment table omits E2 | Add it | 11 §2 |
| B5 | "Invokes no processor" for rule-based extraction; V-15 expects a gate on it | It is recorded as processing but needs no eligibility binding; V-15 covers the other two processors | 11 §3, new |
| B6 | V-12's restart outcome | Name both observation points | 11 §6 |
| B7 | A correction's replacement text at quota | It counts against the quota; the barrier does not (keep) | 11 §7 |
| B8 | What can change a deletion's confirmation | Only effects the caller can see (keep), with the hidden-rendering residue stated as a limit | 11 §8 |
| B9 | Disabling the replica during an outage | Needs a complete local log; a closed restored instance waits for the log copy (keep) | 12 §1, 13 §2 |
| B10 | Scope-key rotation interval | 365 days as an initial default (keep) | 12 §3 |
| B11 | Restore-wide holds on deletion | Hold only content that existed before the restore; build the filter before Gate 1a-core | 12 §4 |
| B12 | What the age sweep's 20% share counts | Exclude time when purge holds the scope; lock waits do not count as sweep work | 14 §2 |
| B13 | Error code `processing_deferred` is not in D4's table | Add it | 14 §3 |
| B14 | The 0.85 label-similarity threshold | Keep as provisional; recalibrate at increment 17 | 15 §1 |
| B15 | A rendered text longer than the model's input | Window it, as original text is | 15 §2 |
| B16 | Embedding a query or a new label before anything is committed | Allowed for that request only, and never retained (keep) | 15 §3 |
| B17 | An exact 32-token overlap can be impossible | At least 32, rounded out to whole characters (keep; also the bench plan) | 15 §4 |
| B18 | Ranking statistics | Computed only over records the caller may read (keep) | 16 §1 |
| B19 | The rest of version 1's ordering keys, after A5's task-first key | As built; V-32 gets its fixture | 16 §2 |
| B20 | Multi-word queries, caps, totals, per-window ordering, coordination records in search | As built, with the limits recorded (keep) | 16 §§3–5, 9, 10 |
| B21 | Refusal codes for valid-time filters and `mutating_command` | Name them in D4 §18 | 16 §6 |
| B22 | Release records: D4 §13.1 includes spans, §5.2 has no field | Add the field, so a release records exactly what was shown | new |
| B23 | A continuation whose item became unreadable: the evidence omits the item; search refuses the page | Allow either. The item is never shown | new |
| B24 | X7 refuses a snapshot token for "a different scope set" | Drop that branch: D4 binds no scope set, and every read rechecks permissions | new |
| B25 | V-51 expects a purged message to be captured again | Restate with a new source revision; the tombstone refuses the same one | new |
| B26 | V-64 expects text from every tool | Exempt acknowledgements that carry no memory text | new |
| B27 | W-25 tests an optional cache that was not built | Make it conditional on the cache | new |
| B28 | T62 expects a refusal of a "translation request", which no operation can make | Expect `unsupported_in_slice` | new |
| B29 | X17 contains one scope after a damaged log entry, but such an entry cannot name its scope reliably | Expect the whole restore to be refused (keep) | new |
| B30 | X30 expects `forbidden` when another session cancels a deletion | Expect `not_found_or_unauthorized`, which reveals less (keep) | new |

## Not part of this question

- **Merging branches** (11 §10, 12 §7) stays a separate request.
- **Limits recorded in sets 11 to 16 as "no decision needed"** stand unless you object.
- **The replica's remaining limits** (12 §6) matter only if you deploy a replica.
- **Downloads** (10 §4) were answered by D-185. **Who reviews what Sol writes** (10 §3) has been followed since: Claude reviews Sol's work, Astra reviews Claude's.

**Evidence basis:** sets 10 to 16, D4 0.69, evidence 1.71, core 6.30, D1 1.22, and four unreviewed audits by Claude agents (`.dev/wip/i16c/`, untracked). I checked each "new" item against the cited texts. For those marked "keep", the code's behavior is as the earlier sets, reviews or audits report it; I did not rerun anything.
