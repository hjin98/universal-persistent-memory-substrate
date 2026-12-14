# Owner direction for the recovery build and archive scope

14 December 2026 · recorded by Codex (OpenAI, AI) from the product owner's human decisions in this chat after the contract 0.7 review.

- If restoring the archive would repeat the same migration failure, the owner selected **Corrected contract-aware build only** to return the restored instance to service. An earlier build does not get a serving exception.
- For an upgrade plan with committed intermediate states the current archive format cannot represent, the owner selected **Refuse those plans before writes**. The first contract will not add an intermediate-state archive format for this purpose.

These choices refine the previously directed qualified isolated reader. They authorize its design direction and do not ratify a contract, qualify an archive reader, accept increment 16c or authorize deployment.
