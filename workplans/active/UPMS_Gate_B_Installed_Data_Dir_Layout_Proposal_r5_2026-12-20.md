# UPMS Gate B: installed data-directory layout, proposal r5

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Domain** D3, Gate B allocations layout, with named D4 consequences · **Author** Claude (Anthropic, Opus 5.5), design subagent of the integrating session · **Status** proposal. It is a candidate for independent review by GPT-6.2 Sol and for the owner's ratification by hash. It is not accepted. The author cannot accept it.

**Owner direction.** On 20 December 2026 the product owner answered "Yes, endorse A". That is a direction decision. It ratifies no text and grants no installed effect (§1, owner decision record).

**What r5 is.** Sol's review of r4 found NO-PASS on the exact text but accepted the r4 structure: a small namespace contract over the model's observable records and authorized next effect, with a non-exhaustive D4 witness list. r5 keeps that structure and repairs only Sol's five findings:
- **F-LAY4-01.** NI-4 becomes an observational rule. It no longer asks restart to recover projection history that the records can lose.
- **F-LAY4-02.** The in-place writer and the forward terminal mirror on `live/pg` are held as a named prerequisite, HP-7 (§5.1). The written no-move route stays model evidence only.
- **F-LAY4-03.** §5.2's OD-5 trigger now matches the inherited 0.42 rule, including the surviving `.partial` hard link.
- **F-LAY4-04.** NI-8 states its dependency rule once, with examples. Three wording fixes.
- **F-LAY4-05.** The witnesses Sol asked for are added in §10.4. The cut table is not lengthened.

r5 adds no state, transition, hold reason or record. The model stays the authority for state, proofs, effect order and recovery. The change map is §12.

W is the worktree on `upms-increment-16c-merged` at `3d8453c`. R is the repository root. I made no writes in W and no Git writes.

## 1. Bound inputs

New or changed rows only. Every row of r3 §1 and r4 §1 stands and still matches at `3d8453c`; Sol rechecked all of them.

| File | SHA-256 |
|---|---|
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r4_2026-12-20.md` (predecessor) | `2c441591bd0ef3de6e6ad8a6ad32ec6d8336cd1bba89f4a030b0a62b740b1032` |
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_r4_Sol_Review_2026-12-20.md` | `3b1751b77037c8a501cfd92b369e2f941848c0b610e03623af280ad62473af72` |
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r3_2026-12-20.md` | `07c025a815d169aaaf00badc6315d968494fbdc9a8001762f62da0db09c0bbd8` |
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_r3_Sol_Review_2026-12-20.md` | `991b05ae230b4740b152d33227996ccb661f3c7d3544ddb4614d843594e3891d` |
| W `workplans/active/UPMS_Owner_Decision_Installed_Data_Dir_Layout_A_2026-12-20.md` (owner direction, commit `3d8453c`) | `dc681228c14f0d0e18f13f9c422c74a3c80ef82225994ddeb6ff1c2daa129f87` |
| W `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` (OD-8; binds 0.42, the model and its tests) | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| W `workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` (binds capacity r6, B-0d r8, owner-tool r4) | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| R `workplans/active/UPMS_Owner_Ratification_D207_Package_2026-12-03.md` (D-208) | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| W `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| W `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` |
| W `src/upms/upgrade.py` | `1a9620a6dea4e97511e2b61162e3cc08dcd796861609f851ccdb8e0b2cba3d0a` |

Short names (0.42, 0.15, R13 r7, R13 r12, capacity r6, owner-tool r4, B-0d r8, entry matrix r4, profile 0.60, D4 0.77) resolve through r3 §1, with the same hashes. The model is W `src/upms/gateb_protocol.py` at `7b1cad41…f2ef2f2`, and the ledger adapter is `gateb_ledger.py` at `bf30b3b4…a0827792`.

## 2. Scope

**Admitted, for design and qualification evidence only.** No installed effect is authorized (owner decision; Q4). The admitted content is:
- the layout (§4.1);
- the clause map (§4.2);
- the namespace invariants (§4.3);
- the identity and stop rules for each consumer (§4.4, §4.5);
- the path rules (§4.6);
- the no-move route under its existing contract (§5.2). The no-write route can be realized. The written route (START, WRITE, FORWARD and the terminal mirror) is model evidence only while HP-7 holds (§5.1).

**Held, with named prerequisites.** HP-1 to HP-6 are unchanged from r3 §2.2. HP-7 is new in r5.

| ID | Held prerequisite | Owner |
|---|---|---|
| HP-1 | The stage identity transition, from the empty system identifier to an as-built cluster, across registration, interrupted build, move, selection and release | D3, as owner of the 0.42 model |
| HP-2 | The exchange's slot, selection and fence predicates | D3 (0.42), with Gate C |
| HP-3 | The OD-5 disposition | Product owner |
| HP-4 | The corrected-publication contract: the build writer, the `<stem>.stage` lifecycle, clean-target eligibility, publication temporaries across an exchange, residue at a retained original, a second tree or a retry | Gate C (OI-1); capacity owner for space |
| HP-5 | Credential activation for either placement | Gate C and the credential owner (OI-5) |
| HP-6 | Corrected-stage fit | Capacity owner (OI-2) |
| HP-7 | The writer scope for the in-place writer and the forward terminal mirror on `live/pg`: their actual live PGDATA, private endpoint, diagnostic sink, authorized running contents, stop checks and charge (§5.1) | Gate C, with D3 for any new writer class |

## 3. The problem

SC-RB1R34-1 stands. Sol upheld it in all three reviews, and the owner endorsed A as the direction. The accepted source-launch rules put PGDATA at the live role root (R13 r12 lines 408–410). Capacity r6 lines 28–40 and B-0d r8 count PostgreSQL, keys, payloads and the local log inside the live tree, and D4 0.77 line 820 stages archives there. W derives PGDATA as `data_dir/pg` and checks it against the live root (`config.py:72–73,137–139`; `gateb_entry.py:612–618`). No supported alias-free configuration satisfies all of these.

## 4. Normative core

### 4.1 Layout A

The configured `data_dir` is the `live` role directory. PGDATA is its real child `live/pg`. The instance mount root keeps exactly `lost+found`, `live`, `stage` and `custody`. No sub-project is made for `pg`, and nothing is retagged. Allocation identity stays on the role root.

The instance at the live root has these typed names:

| Set | Names | Rule |
|---|---|---|
| `I_req` | `pg`, `keys`, `objects`, `log` | Service-owned directories, mode 0700. `keys` holds only `kms.json` (mode 0600). `objects` follows the object store's grammar (D4). `log` holds only `local.log`. |
| `I_opt` | `credentials` (Q2(a) only), `tokenizer`, `archive-staging`, `pg.log` | `credentials` holds only the active service credential files, and a D-173 pending name holds. `tokenizer` holds the pinned file only. `archive-staging` is empty or holds only sealed final-name artifacts. `pg.log` is stopped content only: a service-owned regular file with link count 1, typed and counted in `L/N`, with no Gate B writer (§7). |
| `PG` | Beneath `pg` | The PostgreSQL 16 names of R13 r7 line 160, with a real `pg_wal` directory and an empty `pg_tblspc`. `postmaster.pid` is admitted only as §4.5 allows. Any other name holds at a stopped observation. |
| Reserved | `authority`, `journal`, `marker`, any `.upms-b1-` name, any recovery-copy name, `upgrade-launch.json`, `upgrade-launch.json.tmp`, `.restore-source-stage`, `.restore-retired` | These hold at the live root. |

The entry rules are unchanged:
- every entry is a regular file or a directory, service-owned;
- every entry is on the role's device and in its inheriting project;
- hard links are admitted only within the scope;
- no file is sparse, and there are no aliases (`gateb_project_quota.py:129–162`; capacity r6 line 38);
- a PostgreSQL name directly at a role root holds.

### 4.2 Clause map

| ID | Text and lines | Replacement |
|---|---|---|
| M1 | 0.42 §B1.1, line 119: "`live` (the instance root)" | "`live` (the instance root: the configured data directory, whose PostgreSQL data directory is its real child `pg`)". The rest of the line is unchanged. |
| M2 | 0.42 §B3.2, line 147: "The source postmaster's working directory is the pinned source directory." | "The source postmaster's working directory is the held (`live`, `pg`) descendant pin (R13 r12 §10.1 as amended by M4a)." |
| M3 | R13 r12 §11.1, lines 408–410: birth cwd "`live` (the source data directory)" | "(`live`, `pg`), the source data directory". Operands, the later cwd and `TMPDIR` are as in the rows, recomputed by §10.2 from the deeper pin. |
| M4a | R13 r12 §10.1, lines 364 and 366–374 | Line 364: replace "Launch gains one closed set of permitted descendant identities, fixed by §4.1." with "Launch gains one closed set of permitted descendant identities: the §4.1 scratch identities and the persistent (`live`, `pg`) identity of the layout amendment." Add the row of §4.4 to the table. Everything else in §10.1 and §§10.2, 10.3 and 11.2a is unchanged. |
| M4b | R13 r7 line 136 (incorporated): "Use the model's empty system identifier where inapplicable." | Append: "A consumer that compares the full allocation identity of `live` reads the system identifier from `global/pg_control` beneath the held (`live`, `pg`) pin. Reading it asserts nothing about clean stop. Observers whose existing evidence scope uses the empty identifier keep it. A stage on which cluster absence is positively established uses the empty identifier; unexpected or unproved stage content holds. See layout r4 §4.4." |
| M5 | Capacity r6 §2, lines 34 (`R`) and 35 (`H`) | Insertions only; every counting rule stays. Line 34: "in `base/<database OID>/` and `global/`" becomes "in `base/<database OID>/` and `global/` beneath the held (`live`, `pg`) pin". Line 35: "in `base/*/` and `global/`" becomes "in `base/*/` and `global/` beneath the held (`live`, `pg`) pin". `L`, `N` and `P` (lines 32, 33, 36) stay on the whole stopped live tree. Measurement of a corrected stage is held (HP-6). |
| M6a | R13 r7 line 154, last sentence | Replace "stage cluster entries" with "live instance entries". |
| M6b | R13 r7 T-5, after line 158 | New row: "Live (instance inventory) · the instance names of the layout amendment §4.1, under its namespace invariants". |
| M6c | R13 r7 line 160, `Stage` | "`marker`, `.upms-nonce`, `.upms-nonce.tmp`". Any PostgreSQL or instance name at the stage root holds until a corrected-publication successor (HP-1 to HP-4) rebinds this row. Recognition of `<stem>.stage` (line 149) is unchanged, including positive absence where required. |

The following lines are unchanged:
- R13 r7 line 152, including the stage marker temporary exception as written. r3's M6e is withdrawn; NI-4 states the timing by reference to the model.
- Line 158 (the live nonce publisher).
- Line 159 (custody).
- Lines 161–163 (scratch).
- Line 165.

The model and its tests are also unchanged.

### 4.3 Namespace invariants

- **NI-1 · Derivation.** A name is admitted at a persistent role root only if the model's current durable state admits a producer of that name, or its existing residue. "Durable state" means the state as the model computes it from the bound records: ledger, authority, journal, marker, retained intent, registrations, `re_registration`, the replacement authorization and the settled facts. Owner records count as well.
  - Where the model already decides a question, its decision governs. Examples are a projection mismatch, nonce uncertainty, a fence state, a rescission or a replacement scope.
  - The inventory checks only that the observed names are ones that state and its admitted producers can have made.
  - An ambiguous record holds, and restart applies the same rule.
- **NI-2 · Instance.** At every enrolled cut, and at the setup case A5, the live root holds exactly the §4.1 instance plus the names NI-3 to NI-5 admit at that root. Instance content changes only through writers that an existing authority admits in that state; this text admits none. A copy name at the live root is a known form at the wrong root and holds.
- **NI-3 · Projections.** The custody `authority` and `journal` and the stage `marker` are present exactly as the model's container projection says. Each projection is published one effect at a time by the ledger adapter (`gateb_ledger.py:377–389`). Any mismatch is the model's to classify.
- **NI-4 · Publisher temporaries (observational).** The role-scoped publisher temporaries are the existing typed R13 exception (R13 r7 line 152; `gateb_ledger.py:19–29`): `.upms-b1-{authority,journal}-<24 hex>.tmp` in custody and `.upms-b1-marker-<24 hex>.tmp` in stage. NI-4 is a rule about what an observation may show. It is not a reconstruction of publisher history.
  - **Admitted.** A temporary is admitted at its declared root when both of these hold:
    - it is safely observed: an exact name match, a service-owned regular file with link count 1, read without following links;
    - a prior publisher is possible on that allocation. That is so whenever the allocation appears in any PREPARED or `re_registration` binding of the enrollment, whatever the current head, including after a rescission.

    An admitted temporary is charged residue (§6).
  - **Held.** A temporary at the wrong root, a temporary of the wrong shape, and any temporary on a positively virgin allocation. A positively virgin allocation is a setup role root under the existing empty-root setup check (cases A1 to A5 and enrollment before the first PREPARE), or a fresh replacement root before its `re_registration` record.
  - **No history inference.** r5 never decides which projection was reached or which attempt wrote a name. Two durable states with the same records are treated alike even if a temporary survives in one of them, as after rescission from `L` versus from `L+J`.
  - **No authority.** A temporary supplies no projection, fence, phase advance or removal authority. The model's current authorization alone governs any new publication (the marker publisher at the marker-absent `L+J+A` cut, for example). An admitted temporary never blocks that publication and never counts as one.
  - **Removal.** This text authorizes no removal (OI-9).
  - **External ledger.** The external ledger keeps its own parent, lease, publisher and reserve rules. It is outside the instance and outside NI-4.
- **NI-5 · Nonces.** For each persistent role, the nonce names follow the exact binding the model applies to that role at the current cut. A registered nonce belongs to its binding (`aid-1`, including the nonce bytes), not to an attempt number. There are four cases:
  - **Reused binding.** PREPARE reuses a prior registration whose `aid-1` location still matches (`gateb_protocol.py:861–872`). The exact final `.upms-nonce`, with no temporary, is present from the PREPARE append onward, including at `L`, `L+J`, `L+J+A` and the stage-fence cuts.
  - **Fresh binding.** Before its intent, both nonce paths are empty. Between the intent and `registered`, only the model's recognized set is allowed: empty, a recognized temporary, or the exact final with no temporary. That holds for the OD-7 first and renewed intents too (0.42 line 122). After `registered`, only the exact final is allowed.
  - **Replacement binding under RELEASED.** This applies after the owner's replacement authorization, for roles other than the selected allocation (`gateb_protocol.py:2024–2056`). Up to the `re_registration` record, the replaced role's nonce paths are empty, as the model requires. After it, the fresh-binding rule applies, still under the released head.
  - **No binding.** Before any PREPARE of the enrollment, no nonce name is allowed. The existing stopped-source residue check is kept (`upms-luks.sh:2029–2033`).

  The OD-7 limits and the later project-reuse limits are unchanged. Any other nonce state is the model's uncertainty.
- **NI-6 · Stage.** In this scope, the stage root holds only:
  - the names NI-3 to NI-5 admit there;
  - recognized copy-grammar names under R13 r7 lines 140–152, with their existing copy-owner obligations and holds.

  Positive absence of any cluster or instance name is the basis for the stage's empty system identifier (M4b).
- **NI-7 · Copy and scratch.** The copy grammar, its discovery without the ledger, the residue holds and OD-5's no-removal rule are unchanged (0.42 lines 171–176; R13 r7 lines 140–152). Scratch roots follow R13 r12.
- **NI-8 · Scope of the gate.** An inventory mismatch holds exactly those effects whose existing rule depends on that inventory, or on a fact it observes, and no others.
  - **Dependent effects (examples, not a complete list).** FIRST; PREPARE and its projections or rescission; registration; READER and source launch; capture and IMAGE; migration start and WRITE; role retirement and image retirement; the no-move selections; the seal; ACCOUNT, with the forward producer's own selected-allocation and log proofs; and release.
  - **Independent effects (examples).** These keep their existing gates and evidence scope: `status`, `policy-check`, `project-policy`, the supervisor-first policy incident, boot reconciliation, `open`, `disposition`, `restore`, `rekey`, de-enrollment and owner exits.
  - No invariant grants readiness or replaces an R13 predicate.

### 4.4 The (`live`, `pg`) pin and identity reads (M4a, M4b)

| Identity | Kind | Pin required |
|---|---|---|
| (`live`, `pg`) | directory | For `source`, `source-config` and `source-clean-*`. Also for every consumer that compares the full allocation identity of `live` (below). From pre-use through the last-use census. |

**Opening rules.**
- `pg` is opened by name from the held live role pin with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`.
- It must be the same object as the role path plus `/pg`, and a direct child of the role pin.
- It must have the same mount ID as the role pin, the live project ID with the inherit flag set, and the service UID as owner.
- It is held in the same descriptor session. §11.2a's walk starts from the deeper cwd, and its first `..` step must land on the held role pin.

**Full-identity consumers.** These read the live system identifier beneath the pin:
- the capture binding at PREPARE;
- registration continuity;
- the first-write and target observer (`gateb_first_write.py:84–103`);
- forward selection;
- release revalidation of the selected live allocation (`gateb_protocol.py:1394–1397,1423–1439`);
- any other existing consumer that compares the full allocation identity of `live`.

**Restricted observations keep their scope.** Today the entry's directory observation uses the empty identifier (`gateb_entry.py:412–426`). So does the supervisor-first policy incident, whose instance anchor works while readiness and cluster evidence are unavailable (`gateb_entry.py:547–575`). Neither gains a PGDATA dependency. A hold applies only where a decision actually depends on an unavailable fact.

**Identity is not clean stop.** Reading the system identifier is not a clean-stop assertion. Today W reads it only through the stopped observer (`stopped_system_identifier`). Separating a plain identity read from that observer is D4 (§10). The role inode, generation, nonce, lock key and `aid-1` stay on `live`. No allocation identity is derived from the child.

There is no (`stage`, `pg`) pin in this scope.

### 4.5 Stopped versus running, per consumer

- **Stopped consumers need positive stopped proof** on (`live`, `pg`): no `postmaster.pid`, and shutdown control state (`gateb_first_write.py:51–81`; `upms-luks.sh:269–295`). The stopped consumers are:
  - FIRST (setup case A5, `authorize` and `activate`);
  - the stopped PREPARE and READER measurements;
  - the pre-launch check before a source launch;
  - the before and after stop probes (`source-clean-*`);
  - the clean-stop part of forward validation (0.15 line 65);
  - any selection, seal or release check whose existing rule binds a stopped measurement.
- **A lawfully running source** is classified by its own launch evidence: its authorized session, its held pins, the pre-launch and last-use checks, and the existing running-path proofs (0.42 lines 145–154; R13 r12 lines 404–418; `gateb_b3_helper.py:555–599`). This applies between its launch and its after-stop probe. In that window `postmaster.pid` and the source's writes beneath `pg` are admitted, and no stopped-state rule applies to it.
- **No other running session is admitted on `live/pg`.** That covers the in-place writer after START, the forward terminal mirror, and any session that another producer would need there. A capture session gives no write authority, and the legacy upgrade launcher (`upgrade.py:169–172,290–322,695–704`) supplies no enrolled witness. These are held under HP-7 (§5.1).
- **Unknown or unavailable evidence** gives the existing unknown result to each dependent effect only. Independent reconciliation and exits proceed under their own predicates (NI-8).

### 4.6 Paths

- **Classification first, unchanged.** Every configured path and every actual or prospective target is classified before its effect. A protected alias still classifies as protected. The prospective-target rule and the strict existing-PGDATA guard for path-only entries are kept (entry matrix r4 lines 80–84; R13 r12 lines 362–387, 432–444).
- **Admission as the installed live owner** needs more:
  - `cfg.data_dir` is the path the owner state records for the live role: the approved instance mount followed by `live`. It is absolute and normalized.
  - The route meets no symbolic link and no alternate mount, and enters the instance filesystem only at the held mount.
  - It arrives at the held live role pin, and `cfg.pg_data` is the §4.4 child.
  - An alias of the configured live root refuses admission even when the child agrees. It is still classified as protected.
- **Path classes:**
  - Role pins: unchanged.
  - Descendant pins: the R13 r12 scratch rows plus (`live`, `pg`).
  - File leaves, never pinned: `postgresql.conf`, `pg_hba.conf`, `PG_VERSION`, `global/pg_control`.
  - Enrolled B-3 source endpoints: unchanged, with zero spill and empty `temp_tablespaces`.
  - Ordinary endpoints, private runtime and `owner_dir` with `backup/`: outside every managed tree; on an enrolled instance, a path that resolves into an allocation refuses.
  - `service_dir`: Q2(a) `live/credentials` (§7).
- **Invariants.** R13 r12 §6.4's invariants I-1 to I-6 hold unchanged with these joins. NI-8 and §4.4 keep I-4's restricted observers free of the PGDATA pin. The adoption labels (A1–A5, AR-n) are distinct from R13's S5–S7.

### 4.7 Clean source, clean forward target, fenced failure residue

A matching name set never proves cleanliness.
- **Clean source.** The stopped proof of §4.5 holds at a stopped cut.
- **Clean forward target.** After a WRITE record, the forward-validation proof binds the exact completed plan and the clean stop.
- **Fenced failure residue.** Any other written live tree. It stays in its slot, fenced and charged to the live project, and is neither a clean source nor a selection target in this scope. Nothing removes it before OD-5 (0.42 line 176). The independent disposition and incident exits stay available under their own predicates.

## 5. Held inputs and the no-move release

### 5.1 First held inputs (F-LAY3-06)

This scope withholds these producers and actions:
- **The in-place writer and the forward terminal mirror (HP-7, F-LAY4-02).** A settled START and WRITE lead to a supervised writable PostgreSQL session on `live/pg`. FORWARD then needs a verified clean stop, and the terminal mirror needs a further authorized Committer operation against the selected allocation while the fences remain (0.15 lines 61–67; `gateb_protocol.py:2115–2147,2158–2170`). This layout binds no running namespace, endpoint, diagnostic sink, stop checks or charge for either writer. Both are held until Gate C binds them under their existing gates. The written route is therefore model evidence only: a model-only FORWARD, ACCOUNT and RELEASE traversal earns no writer credit. In this scope, START is not taken outside model evidence, because once it is durable the attempt has no lawful continuation other than the held writer or the held corrected route. The no-write ACCOUNT producer (the read-only projection) keeps its existing gates. Any PostgreSQL session on `live/pg` that producer would need is held under HP-7 as well.

The producers and actions of the corrected route are also withheld, starting with the earliest:
- **`RETAIN_ORIGINAL` and its RETAIN proof producer.** After a WRITE, the unchanged model could append and settle the retained-original intent before any exchange exists (`gateb_protocol.py:1843–1852,2121–2125`). A settled retention also excludes forward selection (`gateb_protocol.py:2133–2137`). So RETAIN is out of scope.
- The corrected build and any stage writer.
- The Gate C slot move and the EXCHANGE attestation (`gateb_protocol.py:2058–2068`).
- The CORRECTED selection.

No new reason, transition or record follows. A missing producer only means that effect is unavailable. A failed written tree stays fenced and charged (§4.7), and the attempt holds under the existing custody checks.

### 5.2 Existing prerequisites of a no-move release

These follow the unchanged model and 0.15 lines 58–65.
1. **Selection.** No-write ABANDON, only before any durable `migration_started` (which can be realized), or FORWARD after a WRITE with its proof (model evidence only while HP-7 holds). The selected allocation is `live`.
2. **Settled selection,** then the model's role retirements and closures.
3. **Image retirement** with the IMAGE_GONE proof (`gateb_protocol.py:2150–2153`).
4. **SEAL.** It requires the image retired and every closure complete (`gateb_protocol.py:2154–2157`).
5. **ACCOUNT.** For ABANDON this is the read-only projection; for FORWARD it is the terminal mirror (`gateb_protocol.py:2158–2163`).
6. **RELEASE.** It needs the RELEASE proof on the selected live `aid-1` and both fences (`gateb_protocol.py:2164–2170`). Under 0.15 line 63 it also needs the selected-state proof and verification of the current credentials. None of these steps needs corrected activation.
7. **Release settlement and cleanup,** under the model's fence rules (§10.1).

**Where OD-5 applies.** The 0.42 rule is inherited without narrowing (0.42 lines 171–177, 233). "Recovery bytes" in §5.2 means that rule. OD-5 applies before the first effect the owner hold covers:
- **Any known inventory name, after settled selection.** Removing any name in the recovery-copy inventory, whether or not another link keeps the bytes. This includes unlinking a verified `.partial` name while the exact final image name survives: that unlink retires no bytes, but it stays under the post-selection hold (0.42 line 177).
- **Any byte removal, after settled selection.** Image retirement, a recovery-bearing scratch generation, a copy, or transient key material.
- **The sole copy, at any time.** Removing a name or bytes while they may be the only recoverable copy (the sole-copy rule).

Progress past such a step is possible only where its proof can be met without an effect the hold covers. That means positive absence, such as an image or `.partial` never produced, or a disposition already authorized before selection. The terminal seal stays an append after the disposition proofs (`gateb_protocol.py:2154–2157`). Otherwise the attempt holds under the existing custody checks, with owner exits intact. The selected tree stays fenced wherever OD-5 or the terminal proofs prevent release.

## 6. Capacity: what each reading proves (F-LAY3-07)

Budgets are unchanged. The five stopped-source ceilings and the 7,624 MiB / 184,144-inode totals remain the planning limits.

| Reading | What it proves | What it cannot prove |
|---|---|---|
| The application walk and its allocation arithmetic: `tree_size(data_dir)` against `allocation_bytes` (`archive.py:269–281,319–320`) | The application's own accounting of the configured tree. On layout A, the walk reaches the real child. | Allocated blocks, inodes, deleted-open charges, project charge or physical availability. It sums apparent sizes. |
| `statvfs(data_dir)`, an inheriting-directory sample (`archive.py:346–348`) | At most a project-view availability sample, and only with the ID, inherit flag and limit equality proved | Physical availability. It is not an independent physical sample under layout A. |
| Physical block and inode proof on the non-inheriting instance mount root, with filesystem-internal charges | Physical availability | Any project's charge or limit |
| Project proof under owner-tool r4 §2 | Option (i) binds hard limits at setup or `open`, and gives current project-view headroom during the attempt. Option (ii) is the restricted root observer. | Exact resident charge for physical credit |

The inheriting-directory sample has two callers:
- the archive admission headroom (`archive.py:310–321,342–344`);
- `require_startup` (`resources.py:61–70`), which consumes the same reading.

Neither is an independent physical sample.

Rules kept and added:
- B-0d r8's geometry, accounting-versus-enforcement, discrimination and fallback checks are kept (lines 59–76).
- Resident bytes are credited against physical availability only after an independent reconciled charge.
- Every admitted resident, including stale publisher temporaries (NI-4), the marker, the nonces and failed work, is charged to its effective project.

These stay held:
- corrected-stage fit (HP-6);
- ordinary serving until D4 §16 fits (OI-2);
- any pre-enrollment launch (AR-2, AR-3).

## 7. Adoption, credentials, E19, key store, WAL and diagnostics

**Installed adoption is held before its first effect** (F-LAY2-04, F-LAY3-08).
- **The A5 rule.** A nonempty setup that cannot positively prove case A5 holds FIRST and disposable teardown under the existing owner procedure.
- **A5 itself** is a complete stopped cut. It needs:
  - the typed instance;
  - the stopped proof on (`live`, `pg`);
  - a committed configuration revision bound to the recorded live path;
  - the path classes met;
  - no reserved name;
  - positive block and inode fit.

  A5 admits FIRST under the existing owner gates. Its records come only from the reviewed owner procedure (OI-3), so installed FIRST stays closed. A fixture may construct A5 in its private root, for fixture credit only.
- **Examples of non-A5 setups:**
  - A1, empty: keeps the disposable-teardown exit, and FIRST holds.
  - A2, an interrupted copy.
  - A3, a configuration naming `live` but not applied.
  - A4, running or with the stop unproved.
  - A complete copy whose configuration still names the original directory.
  - A stopped configured tree with unproved fit.
- **AR-1 to AR-6 from r3 §10 stand** as requirements on the reviewed procedure:
  - AR-1: original custody and exclusion across both cuts.
  - AR-2: block, inode and stop-tail fit.
  - AR-3: every startup writer.
  - AR-4: recovery or disposition of an incomplete copy.
  - AR-5: the A5 records.
  - AR-6: tag-before-identity, and no retrofit.

**Credentials and E19.** Unchanged from r3 §11; Sol records both as held or closed.
- `OWNER_DIR/backup` stays off every allocation.
- E19 binds a production-derived `data_dir` and PGDATA subject in both parent and child, classified before any effect.
- Q2(a) `live/credentials` is the intended location.
- Activation of owner and service credentials is held for either placement (HP-5), and a D-173 pending name holds.
- Verification of the current credentials stays a no-move release prerequisite (§5.2).
- Q2(b) is unavailable until its own contract binds.

**Key store.** `live/keys/kms.json` is the qualification placement. Profile 0.60 line 96 and D4 0.77 line 1067 go to OI-4, including the host-wrapper question. The erasure-claim exclusion is kept, and conformance stays unclaimed.

**WAL and tablespaces.** A real `pg_wal` directory and an empty `pg_tblspc`. A WAL symlink holds. Conversion is OI-7, and SC-R5-INIT stays held.

**Diagnostics.** The bounded pipe capture and the qualified sinks are kept. No Gate B `pg.log` writer exists. A new persistent writer belongs to OI-6.

## 8. Named open items

OI-1 to OI-8 are as in r3 §14, with owners unchanged. Two items are added:

| ID | Item | Owner |
|---|---|---|
| OI-9 | Whether stale role-scoped publisher temporaries (NI-4) may be removed, by whom, and under which proof. Until it is decided, they carry as charged residue under the existing exception. | B-2 publisher owner (D3), then D4 |
| OI-10 | Whether the ordinary archive builder's archive-ID work-directory wrapper around a finished archive is an admitted `archive-staging` resident, and if so its exact type and contents (§10.4) | Archive owner, then D4 |

## 9. Owner questions

The owner has endorsed direction A. These questions are for ratifying the exact r5 text by hash, after independent review. The recommended answers are Sol's.

1. **Layout A.** Ratify layout A, with M1–M6, NI-1 to NI-8 and the per-consumer identity and stop rules, for the stopped-source and qualification design? *Recommended: yes.* Keep role-root allocation identity, whole-tree accounting and the bounded source sink.
2. **Credentials and E19.** Off-allocation `OWNER_DIR/backup`; production-derived E19, bound independently by parent and child before any effect; Q2(a) `live/credentials` as the intended location? *Recommended: yes.* Activation stays held, and Q2(b) stays unavailable.
3. **Key store.** `live/keys` for qualification, with the production wording routed through OI-4? *Recommended: yes.* Keep the erasure-claim exclusion.
4. **Qualification only.** A scope of design and future evidence? *Recommended: yes.* Existing enrollment, installed `setup`, `open` and adoption, READER, ordinary serving, scratch writers, project reuse, and fault and reboot holds stay governed by their own records. No installed effect follows.

## 10. D4 obligations

### 10.1 Known cuts and expected outcomes (non-exhaustive)

This is a witness list, not a classifier. Where it misses a cut, NI-1 to NI-8 and the model govern. Each row needs a fixture whose data directory is the real live role with a real `pg`, and a no-first-effect assertion where an effect holds.

| Cut (from the records) | Expected names and outcome | Invariant |
|---|---|---|
| Never enrolled, A1 empty | Teardown admitted; FIRST holds. W's FIRST helper must stop accepting an empty live root (`upms-luks.sh:2019`). | §7, NI-2 |
| Never enrolled, any nonempty non-A5 setup | FIRST and teardown hold | §7 |
| A5, pending, active before PREPARE | Live: instance only, no nonce. Stage and custody: empty. FIRST, `activate` and PREPARE proceed under the existing gates. | NI-2, NI-5 |
| PREPARE: `L`, `L+J` | Stage: no marker. Custody: projections as the model says. Typed temporaries on a bound allocation are charged residue, whatever the history; none on a positively virgin root. | NI-3, NI-4 |
| `L+J+A`, marker absent, `install_stage_fence` next | The stage may hold marker temporaries and no marker. The model's authorization lets the publisher resume. | NI-4 |
| `L+J+A+M`, settled `prepared` | Stage: the marker, plus any surviving temporary residue | NI-3, NI-4 |
| Rescission at `L` or `L+J` | The durable canceled prefix through `rescission_clean`, with the marker absent and the journal cleared. This includes the case where the effective head has returned to the previous release, or is absent. | NI-1, NI-3 |
| Fresh registration of each role | Empty, then the recognized set, then the exact final. OD-7 first and renewed intents included. | NI-5 |
| Later PREPARE after a settled no-move release, same persistent roots | The live and stage finals are present from the PREPARE append onward. The journal projection proceeds. | NI-5 |
| Replacement of the non-selected stage under RELEASED | The new stage is empty at authorization and at `re_registration`; its registration cuts then run under the released head (`tests/test_gateb_protocol.py:3439–3444`) | NI-5 |
| READER, capture, source running | `postmaster.pid` and source writes beneath `pg` while the source session is live. Stopped probes before and after. | §4.5 |
| Stopped READER and first-write observation | The system identifier is read beneath the pin, with the stopped proof | §4.4, §4.5 |
| START, WRITE and the writable session | Model evidence only (HP-7). A written tree with a failed or unproved completion is fenced residue, and owner exits remain. | §4.7, §5.1 |
| ABANDON (realized) or FORWARD (model evidence) through ACCOUNT | The existing prerequisites. OD-5 holds before the first covered effect, including the `.partial` unlink. | §5.2 |
| RELEASE, before settlement | Both fences are required; a missing fence is uncertainty | NI-3 |
| After `released_settled` | All four fence combinations. Both present: clear the journal first. Journal only: clear the journal. Marker only: clear the marker. Neither: done. Each step runs under the exact release check, with the exact journal digest and marker ordinal (`gateb_protocol.py:1423–1439`). | NI-1, NI-3 |
| Supervisor-first policy incident at any cut | Proceeds on its anchor, with no PGDATA pin | §4.4, NI-8 |
| A configured-root alias with an agreeing child | Classified as protected; admission refused | §4.6 |

### 10.2 Coverage check of F-LAY3-01 to -03

| Finding | Case | Covered by | Witness row |
|---|---|---|---|
| F-LAY3-01, F-LAY4-01 | A marker or custody temporary at any cut of a bound allocation, including after rescission and into a later attempt; virgin and wrong-root temporaries | NI-4 (an observational rule on bound allocations; no history inference; no authority), NI-3 | Rows 4 to 7; §10.4 |
| F-LAY3-02 | A later PREPARE reusing registered bindings; replacement re-registration under RELEASED | NI-5 (the binding the model applies, whether reused, fresh or replacement), NI-1 | Rows 9 and 10 |
| F-LAY3-03 | Journal-only after settlement | NI-3 with NI-1: the projection is whatever the model's release rules admit. The model clears the surviving fence. | The post-settlement row |

### 10.3 Other D4 obligations

D4 must bind:
- the live-root and stage inventories in `gateb_recovery.py` and the setup helper, under NI-1 to NI-8;
- a plain identity read of the live system identifier, separate from the stopped observer;
- the full-identity consumers of §4.4, each with the child pin;
- the restricted observers without it;
- the path-only and configured entries with §4.6 and its negatives;
- the launcher and native helper;
- E19's production operands and first effects;
- the staged credentials and archive inventory;
- the three capacity readings of §6, taken independently.

The ordinary-restore refusal before sibling work is kept. The existing holds stay: SC-8/W28, formatter qualification, real topology and quota evidence, later ID reuse, installed `setup` and `open`, the initializers and the full verifier restore, installed READER, and every fault and reboot approval.

### 10.4 Discriminating witnesses (F-LAY4-05)

These are additional D4 witnesses, not cut-table rows. An effect earns credit only with exact installed-shaped fixture paths and the real in-scope entry.
- **Publisher and rescission.**
  - A custody authority temporary surviving before its rename, then RESCIND, the journal clear, `rescission_clean` and the next PREPARE.
  - The same with a journal temporary.
  - Virgin-root and wrong-root negatives.
  - Role replacement under RELEASED, including custody.
  - Survivors are charged but never treated as proof.
  - An interrupted START or selection intent inside `custody/authority`, and ABANDON refused while a START intent is durable (`gateb_adapter.py:400–439`).
  - An interrupted external-ledger publication, with its own parent and lease.
- **Reused bindings.** The later-PREPARE witness includes custody as well as live and stage.
- **Source and stop.**
  - A positive source run with `pg/postmaster.pid` and both stopped bookends.
  - Charged source crash residue kept when the stop is unproved, with the independently authorized incident and reconciliation paths intact.
  - Complete forward execution is credited only once HP-7 binds.
- **OD-5.**
  - A no-write release with positive absence of recovery names.
  - The post-selection `.partial` unlink refused while both names are present.
- **E19 and archives.**
  - E19 refusing before its first parent and direct-child effects, using production-derived `data_dir` and PGDATA with off-allocation `OWNER_DIR/backup`.
  - Agreeing-child aliases, prospective and unknown targets, and staged-credential negatives.
  - The archive writer stays held.
  - A recognized immutable archive input as a positive, and a stopped `archive-staging` residue negative.
  - W's ordinary builder puts its finished final inside an archive-ID work directory (`archive.py:441–452,669–683`). That wrapper is not a direct final-file positive, and it is not swept to make the inventory pass. If it must be an admitted resident, its exact type and finished contents are bound with the archive owner (OI-10).
- **Capacity.** The application, physical, project and ledger readings, each taken separately, against both block and inode limits.

## 11. Realized-record statement and scope

**O1.** None material. This is storage, security and deployment architecture. No scientific results or retained realized records are produced, changed or exposed. Product inspectability surfaces: none.

**Examined.**
- Sol's r4 and r3 reviews in full, and the owner decision record.
- Sol's citations of `archive.py:441–452,669–683`, `upgrade.py:169–172,290–322,695–704` and `gateb_adapter.py:400–439` are carried as Sol cited them, with their files bound by hash in §1. I did not re-read those lines.
- `gateb_protocol.py` at lines 805–898, 1351–1482, 1830–1862, 2020–2095 and 2118–2172.
- `gateb_ledger.py` at lines 17–35, 170–202 and 350–392.
- `gateb_entry.py` at lines 410–428 and 545–577.
- `gateb_first_write.py` at lines 28–103.
- `archive.py` at lines 310–348.
- `resources.py` at lines 58–72.
- `tests/test_gateb_protocol.py` at lines 3399–3444.
- The r3 inputs as cited there.

**Not examined.**
- Real kernel, ext4, LUKS or PostgreSQL behaviour.
- Installed state.
- The object-store, archive and credential grammars beyond the lines cited.
- `gateb_b3_helper.py` beyond the lines Sol cited.

**Runs.** None.

**Independence.** Claude author; the integrating session is also Claude. Independent review by GPT-6.2 Sol is required before the owner ratifies.

## 12. Change map from r4

| Finding | Change in r5 |
|---|---|
| F-LAY4-01 (High) | NI-4 is rewritten as an observational rule. A typed, safely observed temporary on any allocation bound by a PREPARED or `re_registration` binding is charged residue, whatever the history, including after rescission. Wrong-root, wrong-shape and positively virgin cases hold. It never infers which projection was reached or which attempt wrote it, and it grants no projection, fence, advance or removal. The model's current authorization governs new publication. The external ledger is excluded. §10.1 rows 4 and 5 are reworded, not added. |
| F-LAY4-02 (High) | New HP-7 holds the in-place writer and the forward terminal mirror on `live/pg` until Gate C binds their live PGDATA, endpoint, diagnostic sink, running contents, stop checks and charge. The written route is model evidence only. START is not taken outside model evidence. §4.5 admits no other running session. The no-write route can be realized. |
| F-LAY4-03 (Medium) | §5.2 inherits 0.42 lines 171–177 without narrowing. The hold covers removing any known inventory name after settled selection, including the `.partial` unlink while the final survives, any byte removal after selection, and the sole-copy rule. Positive absence and prior authorized disposition are kept, and the seal stays an append after the disposition proofs. |
| F-LAY4-04 (Low) | NI-8 states the dependency rule once, and both lists are examples. The `pg.log` type and link-count rule is restated in §4.1, its cross-reference is fixed to §7, and M5 is written as insertions into `R` and `H`. |
| F-LAY4-05 | §10.4 adds the witnesses: publisher and rescission, the custody reuse case, source and stop, OD-5, E19 and archives, capacity. OI-10 covers the archive wrapper. The cut table keeps its length. |

r4's change map from r3 stands as history in r4 §12.
