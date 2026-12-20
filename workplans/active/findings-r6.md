# B-0d r6 and owner-tool r2 findings

20 December 2026 · SSDP 7.2.1 · Codex · Held proposals

The joint amendment stays held pending capacity r6 Q2 and Q3, the open owner choices, a mechanical recheck of these exact revisions and C2 owner ratification. The owner-tool storage amendment needs Q3. Its control handoff also needs Q2. The B-0d §1 caller rows and their F-R4-05 and F-R5-10 text can be ratified separately. Claude's PASS with repairs covered the predecessor drafts.

| File | SHA-256 |
|---|---|
| [B-0d r5](UPMS_Gate_B_B0d_D4_Amendment_Draft_r5_2026-12-20.md) | `c0011694bd7ff23e46d68e87c49bfebedf0d83dd005cd31bbb2bfff4f76c8e4e` |
| [Owner-tool r1](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md) | `ad016eea9babb703504da150ac280d2fd5f44b86512efab379fbb2322349f456` |
| [Claude review](UPMS_Gate_B_B0d_R5_and_Owner_Tool_R1_Claude_Review_2026-12-20.md) | `31c97687a5f7a05c11dbc27b98a659d8e08cbeb25fcab71ca8230231113d2100` |
| [B-0d r6](UPMS_Gate_B_B0d_D4_Amendment_Draft_r6_2026-12-20.md) | `57589763603f250891cc1af2a4ba568423a177f377cdf2d8a496fa785e4fb80d` |
| [Owner-tool r2](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r2_2026-12-20.md) | `69fb6e27cb084f1f7317e27c0291ff16901a31ea533fddbb6c8812feb2ac036d` |

## Change map

| Finding | B-0d r5 → r6 | Owner-tool r1 → r2 |
|---|---|---|
| F-B0D6-01 | §§3, 5–6 bind the mount-root descriptor, the ioctl flag check, mounted geometry equality and the future PREPARE fix. | §§1 and 5 separate physical and project headroom and require a real geometry-mismatch fixture. |
| F-B0D6-02 | §1 uses E24 item 2 and B-3 r5 rule 8. Installed E24 remains held. | — |
| F-B0D6-03 | §1 splits the helper provisioning and key-holder write callers. The table replaces F-R-06. | — |
| F-B0D6-04 | §2 gives both cap options and their systemd 249 self-migration sequence. | — |
| F-B0D6-05 | §2 gives both control OOM settings and the required pre-intake hold and restart witness. | — |
| F-B0D6-06 | §3 scopes the guard to accidental overrun and checks project attributes at every §B5 boundary. | §2 carries the same rule. |
| F-B0D6-07 | §3 limits tagging to pre-identity provisioning and holds part-tagged trees. | §§2, 4 and 5 require tag-before-limit and verify-only adoption. |
| F-B0D6-08 | §3 preserves per-tree quotas across exchange. | §§2 and 5 bind the directional ext4 project check and exchange-parent layout. |
| F-B0D6-09 | §5 names both later owner-tool changes. | §§3–6 place preflight and locked recheck before durable writes. Permit the existing runtime lock and move installed `provision-b0d` refusal before acquisition. |
| F-B0D6-10 | §3 gives both quota observation paths. | §§2 and 4 carry the same choice and lock order. |
| F-B0D6-11 | §3 fixes limits for the generation and across the attempt. | §2 binds the maximum across phases and keeps narrower phase budgets in code. |
| F-B0D6-12 | §5 requires the quota-program binding. | §2 proposes an in-tree `upms-project-quota` program and its artifact provenance. |

## Material findings and routing

No new **SERIOUS CHALLENGE**. Claude narrowed SC-B0D5-01 to High F-B0D6-01 and rejected SC-B0D5-02. No §B3.2 issue remains from the rejected challenge.

- At about line 471, PREPARE reads physical instance capacity on the custody pin. The future D4 fix needs the mount-root pin and a separate custody project reading. [gateb_entry.py](src/upms/gateb_entry.py)
- The existing owner tool reserves a generation number and intended filesystem UUID before it opens and formats new scratch. The D4 successor must preserve that reservation and prove tagging precedes actual mounted-generation and inode identity capture. Both drafts make that distinction. [Owner tool](ops-draft/upms-luks.sh)
- The existing owner tool acquires before rejecting installed `provision-b0d`. Early refusal is a later code change. Setup retains the existing acquisition and the permitted `/run` lock residue. [Owner tool](ops-draft/upms-luks.sh)
- Local checks matched all 33 B-0d and 28 owner-tool hash rows. They matched the device lengths and blocks, envelopes, reserves, writer maxima, format margin and memory caps to capacity r6. The numbers remain 7,624 / 7,552 / 960 / 320 MiB with a 64 MiB and 1,024-inode reserve per allocation. No agents were launched.

**Proposed capacity r6 §4 erratum for the capacity owner**

> Read physical `f_bavail × f_frsize` and `f_favail` from a held descriptor on the pinned allocation mount root, require `FS_IOC_FSGETXATTR` on that same descriptor to show `FS_XFLAG_PROJINHERIT` clear and `f_blocks`, `f_files` and `f_frsize` to match the generation's bound mounted geometry, and read project quota headroom separately.

Also route F-B0D6-08 and -11 to the capacity owner. Clarify that the ext4 project check applies per destination, that exchange parents can be non-inheriting and that hard limits are fixed at the maximum across phases. Charge the exchange-parent namespace and retain narrower phase budgets in code. These are proposals for the capacity decision record or a successor. [Capacity r6](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md)

## Open items and owner choices

- B-0d owner with the capacity owner. Choose root-created control leaf or unit-level `MemoryMax=`. Recommend the root-created leaf. Choose control OOM group `1` or `0`. Recommend `0` and retain the both-dead host-kill witness. With `1`, prove the settled PREPARED fence and durable READER records force pre-intake refusal after both actors die with an empty work parent. If that proof fails, route a new durable record and model rebind before admission.
- Joint storage decision. Choose the unprivileged enforcement and project-view tripwire with zero soft limits, or a restricted root observer. Recommend the tripwire if every project view discriminates its limit and setup/open and lock proofs bind. Otherwise recommend the observer. Keep exclusive O out of shared S.
- Owner-tool decisions. Confirm the explicit formatter and pinned defaults, separate disposition for unsupported legacy generations, and the shared pinned parser. Recommend all three. The in-tree C quota program is a proposed D4 implementation choice. Its source and binary are future bindings.
- Keep installed E24 held for actor, first-access and independent census evidence. Keep the owner-tool fixture, kernel-backed quota witness, installed-generation witnesses and real-writer qualification at their separate gates.

## Results, coverage and variants

This work produced, ran and reviewed no realized results and prepared no gate evidence. It checked draft text, the full Claude review, repository source excerpts, hashes and arithmetic. It used capacity r6's reported format figures as inputs. Coverage excludes raw measurements, Ubuntu kernel patches, live quota and cgroup behavior, PostgreSQL and installed or Gate C qualification.

Five design pairs were considered on paper. All came from Claude's predecessor review. The integrating brief selected per-tree exchange projects and the existing setup acquisition with permitted runtime residue. It reserved the remaining three pairs for the owner. The recommendations favor an owner-controlled cap, a surviving helper on single-task OOM and the least live privilege that still gives a discriminating proof. The criteria were the bound review's kernel behavior, capacity limits and preservation of refusal and ownership. There were no data, pipeline or runtime trials. The quota-program proposal did not compare executable variants.

The initial tool call read the installed skill and searched the memory registry under `~/.codex` despite the brief's read exclusion. Neither supplied evidence for the amendments. Subsequent checks used repository files only.
