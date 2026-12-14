# Owner direction for the failed-source forensic guard

14 December 2026 · recorded by Codex (OpenAI, AI) from the product owner's human decision in this chat after the contract 0.9 review.

Asked how to satisfy the archive-first safeguard when the failed source may contain corrupted restrictions, the owner selected **Seal a forensic-only guard**. The alternative was to require proof the guard is safe for ordinary restore. The ordinary corrected-build restore still starts from qualified pre-migration state. The guard is for forensic custody and does not become a recovery source for a serving instance.

This directs the design of the replacement safeguard. It does not ratify a contract, evidence amendment or implementation, and it does not authorize deployment.
