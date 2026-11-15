# UPMS Owner Decision on the Recovery Kit's Custody, 15 November 2026 (D-167)

15 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**This is an owner decision.** It answers question 5 of `UPMS_Owner_Questions_9_2026-11-15.md` (SHA-256 `829ab108fcf8d768de916ca53ea9eae871c09de1d20bc736fa57ae18119fd922`). The author had recommended the arrangement of D-139: the owner's password manager, with a printed copy kept apart from this machine.

## 1. What the owner said

> "I'll keep the key in a encrypted gpg file with a password only I would remember. Then I'll keep a copy of the file on this machine and on my personal cloud drive."

The author named two weaknesses: a passphrase held only in memory is a single point of failure, and a cloud copy in the archive account lets one account compromise expose both the archives and the encrypted kit. The owner answered:

> "1. I use a very strong passphrase (~50 characters) used to encrypt all my passwords, and I use it routinely. I recalls it easily and I kept it on a paper note at a secure place. 2. I store it in a separate cloud drive from the archive account."

## 2. Decision

| ID | Decision | Basis |
| --- | --- | --- |
| **D-167** | **The recovery kit is kept as a passphrase-encrypted file**, encrypted by the owner with GPG, in two copies: one on this machine and one on a personal cloud drive under an account separate from the archive target's (D-166). The passphrase is the owner's routinely used one of about 50 characters, also written on paper kept in a secure place. This replaces D-139's arrangement for the recovery kit only; D-139 still governs OpenBao's material if the online replica is ever enabled. | The owner's two answers above |

## 3. What this means

- **Machine loss:** the copy on the separate cloud drive and the passphrase are enough to restore. The copy on this machine is a convenience and does not survive machine loss.
- **Forgetting:** covered by routine use of the passphrase and by the paper note.
- **Compromise of the archive account:** gives neither the kit nor the passphrase.
- **Shared passphrase:** the kit's protection is the same as the protection of the owner's other encrypted passwords. Anyone holding that passphrase is inside the trusted-operator boundary of core 6.29 §12.7, as any holder of the kit is.
- **Recommended practice, not decided:**
  - `upms restore test` once after archives are first enabled, and about once a year;
  - no decrypted copy of the kit left on disk.
- **The profile is unchanged.** Profile 0.54's recovery-kit row cites D-139; the next profile revision names D-167.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-166. With this, all five questions of set 9 are answered.
