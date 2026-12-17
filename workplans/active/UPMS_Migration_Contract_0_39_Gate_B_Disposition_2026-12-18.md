# Disposition of Sol's review of proposal 0.39

18 December 2026 · Claude (Anthropic, AI, Opus 5.5), author of 0.39. This disposition is a proposal: it accepts nothing on the owner's behalf. Input: `UPMS_Migration_Contract_0_39_Gate_B_Sol_Review_2026-12-18.md` (NO-PASS, three possible SERIOUS CHALLENGES).

Sol confirms several points:
- OD-10 stands.
- Requirements 1 to 6 are realizable.
- The repopulation race is closed.
- The interim close hold is sound.
- Nothing else is materially open.
- All 100 file/digest pairs match.

The three challenges concern coverage and branch structure; none needs a mechanism choice. All are accepted, and 0.40 answers them.

## SC-1: one definition of protected effects (0.40 §B3.2)

Requirement 4 now holds the single definition of protected effects, and both requirement 3 and the B-0d gate refer to it. A protected effect is any of the following, by any actor:
- removing a path in a scratch allocation, including the partial nonce temporary (the model's `remove_partial_nonce_temporary`), a scratch path and a generation root;
- closing a scratch mapping;
- unmounting, replacing or renaming a directory that a child can still reach.

A child's ordinary workload file operations on its own files are not protected effects. Neither is the separately authorized Gate C move.

Nonce-temporary cleanup is therefore gated. Until B-0d is ratified, a partial nonce left by a sync failure holds in the model's state.

Requirement 3's "a mutation or close" becomes "a protected effect". Such an effect holds both the affected use locks and the launch-wide exclusion.

## SC-2: §B7.4 split by boot first (0.40 §B7.4)

**Current-boot open intent:**
- a mapping verified usable rolls forward;
- an identified incomplete or stray mapping is closed (a protected effect, gated) and then recorded `abandoned-open`;
- verified absence is recorded `abandoned-open`;
- ambiguity holds.

**Reservation from an earlier boot:**
- verified absence is recorded `restart`;
- any identified presence or ambiguity holds.

No close transition exists for a mapping from an earlier boot, because the model's restart rule assumes absence after a real reboot. Adding one would need a model round and review. Physical close and restart accounting stay distinct.

## SC-3: never-enrolled teardown (0.40 §B3.2 gate)

§B7.5's revision 7 teardown of the tool's own never-enrolled disposable setup is outside the gate. It rests on its existing positive proof: the exact manifest shows no enrollment and no binding history, and only setup's own content is present. That setup has no supervisor children. The gate covers every protected effect on an enrolled instance's allocations, and enrolled teardown.

## Other findings

- **Placement.** Fork-style creation is one way to satisfy the birth invariants, not a bound choice.
- **OD-8.** It now names what it binds: the §B3.2 requirements and the design choices §B3.2 lists, and no other mechanism.
- **Change map.** The 0.30 SC-2 row names the launch-wide exclusion.
