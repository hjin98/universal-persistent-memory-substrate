# UPMS Owner Decision D-173: Credential Recovery after a Restore, 20 November 2026

20 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**This is an owner decision.** It answers the question Claude put to the owner on 20 November 2026, after the full P-13 run (`UPMS_Gate0_Probe_P13_Full_2026-11-20.md`). The question was which route D4 should take for SERIOUS CHALLENGE SC-R6A-01, which Astra raised in `UPMS_Slice_1a_Core_Increment_6_Astra_Review.md`.

**The problem.** A restored instance cannot verify credentials. Principals' credentials are stored as keyed hashes under the server key, and the archive does not carry that key (D4 0.48 §4.2, §14.5). After a machine loss the owner holds the archive, the recovery kit and perhaps the old credential, but no restored instance can authenticate it. D4 0.48 nevertheless requires the owner's re-authenticated direct entry to acknowledge, resolve and review a restore (§14.4, §14.6).

The two routes put to the owner:
- **(a)** archive the credential-verification server key, under the archive's protection;
- **(b)** replace every credential on restore, authorized by the recovery kit.

The author recommended (b).

## 1. What the owner said

> "(b) Kit replaces credentials"

## 2. Decision

| ID | Decision |
| --- | --- |
| **D-173** | **A restore replaces credentials, authorized by the recovery kit.** The server key is not archived. A restore that loads an archive into a fresh instance generates a new server key. It replaces the credentials of the owner and of every service principal, and the old credentials stop authenticating. The kit is the authorization: whoever holds it can already read every record of the archive, so issuing the restored instance's owner credential to that holder discloses nothing the kit does not. Principal identities, attributions and permissions are unchanged. |

**D4's task.** The next D4 revision specifies the procedure, with its acceptance evidence in the next evidence revision:
- where the new secrets are written;
- service credentials;
- the order against an interrupted restore;
- what the restore record states;
- how the old credentials are invalidated.

**Not decided here:**
- the text of that revision;
- its review and its ratification;
- whether the library-level full P-13 counts towards Gate 0 while SC-R6A-01 is open, which stays an owner question.

## 3. What this means

- **SC-R6A-01** stays open at D4 until a ratified D4 revision specifies the replacement and the implementation builds it. D-173 decides its route, not its closure.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-172.
