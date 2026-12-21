# UPMS owner decision · installed data directory layout: direction A

20 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.5)

## Decision

The product owner answered **"Yes, endorse A"** on 20 December 2026. The question was: endorse layout A as the direction for the installed data directory.

This is a **direction decision**, like the owner's Q1 (a) decision for the scratch scope amendment. It ratifies no text. The exact layout text comes to the owner for ratification by hash after independent review.

## What the direction is

Layout A, from the layout proposal lineage in `R/.dev/wip/i16c/layout/` (r1 `754b1942…`, r2 `36f706e4…`, r3 `07c025a815d169aaaf00badc6315d968494fbdc9a8001762f62da0db09c0bbd8` under review):

- the configured instance `data_dir` is the whole `live` role directory on the managed live allocation;
- PostgreSQL's data directory is the real child `live/pg`, not an alias;
- the key store stays at `live/keys`, inside the encrypted allocation (the profile 0.60 key-store wording is routed separately to the profile and D4 owners);
- `OWNER_DIR/backup` stays off every managed allocation, and the E19 transfer entry classifies the instance's configured data directory from production operands;
- the next text is scoped to the stopped-source and qualification design only. Corrected build, exchange and release of the corrected tree stay held until their own identity and publication contract binds.

## Why

The conditional Serious Challenge SC-RB1R34-1 was upheld by both the Claude author and GPT-6.2 Sol (layout reviews r1 and r2, SHA-256 `8e2d7959…` and `127bbe54…`). Under the current ratified rules, any admissible installed `data_dir` lies off every managed allocation, leaving the key store, payloads, local log and archive staging outside LUKS and quota. That contradicts capacity r6, B-0d r8 and allocations 0.42 §B1.1, which count that state inside `live`. Sol endorsed layout A as the direction in both reviews.

## What does not change

This decision grants no installed authority and no adoption step. Installed setup, adoption, open, positive READER, ordinary serving, initializers, verifier restore, and all holds of `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` and `UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` stay in force. No code changes until the exact text is ratified.

## Independence

The proposal is by a Claude agent and reviewed by GPT-6.2 Sol (cross-family). This record is written by Claude at the owner's instruction and accepts nothing on Claude's own authority.
