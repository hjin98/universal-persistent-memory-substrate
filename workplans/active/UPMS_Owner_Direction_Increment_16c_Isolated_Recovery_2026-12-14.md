# Owner direction for recovery after a failed increment 16c migration

14 December 2026 · recorded by Codex (OpenAI, AI) from the product owner's human decision in this chat.

Asked which recovery path the successor contract should specify for an archives-only instance whose migration has written and failed, the owner selected **Qualified isolated reader**. The other options were to obtain owner authorization and a verified archive before migration, or accept unproven recovery into a separate instance. This directs the design to preserve proven in-place recovery in the admitted profile through a version-qualified reader. Existing restore authorization, archive-first, latest-log proof and containment requirements govern the realization.

This direction does not ratify a contract or evidence amendment and does not accept or deploy an implementation. The owner separately authorized Claude review of the work.
