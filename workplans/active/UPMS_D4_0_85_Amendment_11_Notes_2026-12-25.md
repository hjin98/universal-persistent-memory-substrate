# Working notes for Amendment 11: a cleaned text that only a later backup holds

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **WORKING NOTES. No candidate, not for ratification, in force nowhere.** They are for the piece that will build this. They hold A16 and W-42 of Amendment 9 draft 3, changed as F-A9-17 to -19 say.

**The task.** You remove words from a note, and later restore an older backup. The cleaned note may then exist only in a newer copy, for example the archive that the restore writes of the live instance first. Core T04, evidence X12 and U4 of Amendment 8 demand that a surviving copy is used. D4 §14.4 step 3 looks only in the restored state and the log. The program does the same and always lists the note as missing. **U4 is unmet until this is built.**

## Rule, as far as it is clear

1. **The original comes first.** For a redaction whose `commit` is in the applied part of the log, the original and everything derived from it are blocked and purged before serving, whatever becomes of the replacement. If this cannot be applied safely, the scope is closed (§14.4).
2. **Which copies.** The archive of the live instance that step 1 wrote, and every other archive that the logs, the live inventory or the owner names. All are tried before anything is called lost.
3. **How a copy is checked.** Each copy alone, with its own matching kit, without installing anything, without replacing a credential and without writing an archive. So this is not the whole of step 1, only its signature, identity, decryption and digest checks.
4. **Whose keys.** Archives may be encrypted to different recovery keys (§15). The command asks for the kit of each copy it needs; there may be more than two. No recovery key is stored.
5. **What binds it.** Before the instances change places, the restore records instance, archive identity, cut and the verified digest of the replacement. The archive's log and the applied log agree as far as both reach, and the archive holds the redaction's `commit`. A restart uses the same record.
6. **What is taken.** The named replacement only: revision, spans, offset map, ancestry edge, payload. No decision, permission, grant, configuration, credential, tag or index. Its data key is wrapped anew.
7. **Order.** Later entries of the log win over readable bytes: whether the replacement may still be served is decided first, and only then are its bytes used.
8. **Results, kept apart.**

| Result | When | What is shown |
| --- | --- | --- |
| served | A copy passes | The cleaned note |
| inaccessible | A kit is missing or does not match, or a target cannot be reached | The note is unavailable for now; the rest of its scope is served as §14.6 and open entries allow |
| damaged | The right kit opens the copy, and a check fails | That copy is named and not used; the others are tried |
| of another history | The copy is whole, but its log contradicts the applied one | As damaged, with its own reason |
| missing | Every named copy was tried and none is left that could be read later | Listed as missing; never rebuilt from the original |

## Two ways to build "inaccessible"

`upms restore repair-payloads` may only put back payloads. §8.2 step 7, Q4-3 and C-8.2-17 forbid it to add records, and that stays.

- **(a)** The replay writes the replacement's revision as an unavailable one, with its restrictions and, where it is established, its expected digest. The ordinary payload repair can then add the bytes. This needs the revision's metadata and digest, and the log's `redaction` entry holds no digest today (§14.1).
- **(b)** A separate, logged owner command brings back metadata and payload together. Before it publishes, it checks all later restrictions and tombstones again.

(a) is simpler where the metadata is known. If the log is to hold the digest, §14.1 changes, and redactions logged before that still need (b).

## Texts that would change

- D4 §14.4 step 3, in two places: the sentence "An entry whose needed record is in neither the restored state nor the log …" excepts an inaccessible replacement, and the sentence on redactions gets the rule above.
- D4 §18: the reason for an inaccessible replacement. §20: how the kits are given.
- X12 and U4: a third outcome for a copy that is there and cannot be read for now. U4 is in force through Amendment 8, so this needs an amendment.

## Cases (was W-42)

A redaction committed after the selected archive's cut, and a readable note beside it that has nothing to do with it. For each case compare with a reference made from the log and the copies.

- **Keys:** selected archive under K1, the restore's own archive under K3 and damaged, a whole remote one under K2; with no further kit, with K3 only, with K2. Only the last serves the note, and a wrong kit is never reported as damage.
- **Copies:** none written by step 1; one damaged after its check; one of another history; a target that cannot be reached; the last copy destroyed.
- **Restart** between the check and serving: the same binding and the same result.
- **Later entries:** the replacement redacted again; deleted. Give the kit only after the later deletion: the repair must not bring the note back.
- **Unproven restore:** nothing is served before the acknowledgement, and only the owner after it; a scope with an open entry stays closed for its own reason. A separate case leaves the redaction's `commit` out of the log: only the warning is checked, since the original can return.
- **In every case:** the original and its derived forms are blocked and purged before the first answer; the unrelated note is served where its scope is; missing references and missing results are listed correctly.
- **Origin of the bytes:** follow them from the archive. Equal bytes are no proof, because a text rebuilt from the original would be equal too.
- **Mutants:** rebuilt from the original; a grant taken from the archive; inaccessible listed as missing; a wrong kit reported as damage; serving before the purge; bytes used before the later deletion is looked at.

## Not known

The time that reading further archives adds to a restore; whether the archive's envelope names its recovery key before it is opened; how many redacted notes are ever in this state. A correction whose new text only a later copy holds is not covered; it stays listed as missing.
