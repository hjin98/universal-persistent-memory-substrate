# Owner decision for Gate B: OD-7 on the re-registration route, 17 December 2026

Recorded by Claude (Anthropic, AI, Opus 5.5) from the owner's message in the integrating session. This is the owner's decision; Claude's record of it is not itself a ratification of any proposal. Continues `UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md`, whose OD-7 decision named the prepared capture.

The question put to the owner: whether OD-7 also covers re-registering a folder after a release (the authorized route on which a fully released stage or custody role gets a new directory, recorded as a `re_registration` binding after the owner's authorization), or only the first registration.

| Decision | Owner's words | Effect |
|---|---|---|
| OD-7, re-registration route | "Yes, include it" | Accepted: OD-7 continuation also applies on the authorized re-registration route after release. After any loss of a persistent role's descriptor session between the `re_registration` binding and `registered`, the owner-selected profile continues when the observed filesystem UUID, protection identity, inode, system identifier and generation equal that binding, with a fresh preflight, a new or renewed intent and fresh syncs, exactly as on the preparation route. The owner accepts the same residual there: an unrelated equal-location, equal-generation replacement with empty nonce paths would receive the nonce. As product owner, the owner gives the D3 assent this reading of D3 0.3 rows 72 and 76 needs on this route too. Re-registration itself still needs the recorded owner authorization before the supervisor's ledger append. Scratch roles stay outside OD-7. |

Model: no change. The round 9 model (`src/upms/gateb_protocol.py`, sha256 `73ba11a525b5b5f98de386652bbc63cfea3222017ef2ab594670812baf52af22`) already applies the flag on both routes; this decision authorizes that behaviour.

Still open: OD-2 (apport and hibernation off during Gate B, key-lifetime operating policy), OD-5 (seal interpretation), OD-3 (ratification of the amendment after review); turning swap off and running the owner tool's setup.
