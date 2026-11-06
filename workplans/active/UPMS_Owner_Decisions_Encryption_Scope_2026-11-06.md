# UPMS Owner Decision on Where Encryption at Rest Lives, 6 November 2026 (D-143)

6 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · decision record, not architecture authority

**This is an owner decision.** D-127 and D-140 bound encryption at rest for UPMS data to an encrypted volume (LUKS2). The owner asked: **"By the way, can you encrypt on the file-level instead of disk level (like database)? Disk encryption may not always be available."** The author answered that it largely can (payloads and protected columns are already encrypted per unit; the plaintext left on disk is the serving-plane index, identifiers, hub summaries, renderings, logs and embeddings) and recommended disk encryption first, application-level encryption as the fallback. The owner answered: **"I think application-level encryption should be the default because usually disk contains other files and the scope is beyond UPMS, so depending on disk encryption where it hosts other services is an overreach of scope. For example, I may not want to encrypt my other less sensitive files in order to make them accessible and less prone to lock-up."** (6 November 2026).

## 1. Decision

| ID | Decision |
| --- | --- |
| **D-143** | **Application-level encryption is the default; disk encryption is not required.** UPMS keeps no memory content, identifier or searchable plaintext at rest in readable form by its own means, whatever the host's storage: content and identifying fields are encrypted under per-unit keys (as already specified); the serving-plane indexes store keyed hashes, not terms; embeddings, hub summaries and renderings are stored encrypted; nothing UPMS writes to logs carries content. Disk or volume encryption remains an optional extra layer an operator may add, never a precondition. **Scope principle:** a UPMS deployment does not require changes to how the host stores, encrypts or exposes data that is not UPMS's (the owner's reason). It replaces the encrypted-volume part of D-127 and D-140. |

## 2. Consequences the author states

- **What stays the operating system's.** Process memory, swap and crash dumps are outside what UPMS can encrypt. UPMS disables its own crash dumps and limits how long unwrapped keys and decrypted data stay in memory; the host's unencrypted 64 GiB `/swapfile` remains a stated residual, which the owner may remove or encrypt but is not required to.
- **What an attacker with the files learns.** Without the keys: sizes and counts, timing, which hashed terms co-occur and where, the frequency of each hashed term within a scope, and which identifiers are equal; never plaintext. Frequency analysis can guess common words from hashed-term frequencies; per-scope keys stop linking across scopes. This leakage is stated in the D4 revision.
- **The allocation.** The 64 GiB allocation of D-127 is kept, but UPMS enforces it itself against its data directory's measured size; a host quota or dedicated volume may add enforcement where the host provides one. The rest of D-127 and D-140 (D-140's swap clause becoming a recommendation) stands.
- **Route.** The core already leaves this to D4 and the profile (core 6.25 §14.3: "Searchable plaintext, embeddings, adapters, hubs and diagnostic metadata remain sensitive"; D4 choices if they meet the contracts). The author revises the ratified D4 specification 0.12 and evidence specification 1.9 and the profile, for Codex review and the owner's ratification, after a probe of what encrypted embedding search costs.

## 3. What this does not decide

It changes no ratified text; D4 0.12 and evidence 1.9 stay accepted until a revision is ratified. It sets no value (hash width, cache times, memory limits are D4 proposals). D-1 to D-142 stand except as §1 states.
