# Owner decisions waiting — Gate B (20 December 2026)

Written by Claude (the integrating session) for the product owner. Each item gives the choice, my recommendation and where the detail is. All files are in `workplans/active/` on branch `upms-increment-16c-merged` unless noted. Nothing here is accepted until you say so.

## 1. Two design choices that unblock most of the rest

**D1 · May the comparison database and the unpacked archive live on the verification scratch disk?** (SC-R4-1; capacity r6 Q6)
- (a) Yes. The key-free helper creates and runs them there, under the verifier's locks, and the space checks count all three.
- (b) No. Redesign how the capture proves its starting data matches the archive.
- *Recommend (a).* It keeps the independent comparison. B-3 and R13 are built for it and held until you decide.

**D2 · How may the empty comparison and verifier databases be created?** (SC-R5-INIT; capacity r6 Q7)
PostgreSQL's setup program starts the system shell, which loads the system loader and C library.
- (i) Allow it. Pin the shell, loader and C library by fingerprint, hide `locale`, and contain the setup program's helpers in the job's group.
- (i′) As (i), but run the shell on the package's own loader and C library, so only the shell file comes from the host.
- (ii) Build two empty databases ahead of time by a separate checked process and copy them in.
- *Recommend (i′) if it is cheap to supply; otherwise (i).* (ii) adds a new producer and a copy step.

## 2. Capacity amendment r6 (`UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md`)

Recommend **ratify**, answering yes to its questions:
- Q1 stopped-source limits (1 GiB space, 80,000 files, 5,000 relations, 98,304 pages, 10,000 payloads);
- Q2 a separate 1 GiB memory limit for the control processes;
- Q3 owner-tool fixed disk geometry with hard space and file-count quotas;
- Q4 reserve at READER, then check the fit before START;
- Q5 content checks just after read-only startup;
- Q6 = D1; Q7 = D2;
- Q8 measured, quota-backed WAL limits.

Adopt with it the **errata** in `findings-r8.md` ("Capacity r6 errata": the §4 line 228 and 232 replacements). Also decide **F-B0D9-02**: a next attempt while the previous attempt's retained original still exists does not fit the disk (972 MiB over). *Recommend: the retained original must be disposed of (or shown small enough) before the next attempt starts.* The drafts already refuse that case.

## 3. B-0d amendment r8 and owner-tool amendment r4 (held drafts)

- **Now:** B-0d r8 §1 (caller-list corrections F-R4-05 and F-R5-10) can be ratified on its own. *Recommend ratify.*
- **After yes to capacity Q2 and Q3:** ratify the rest with these choices:
  - B-0d Q1 control memory cap: root-created leaf, unit-level `MemoryMax=`, or both. *Recommend both.*
  - B-0d Q2 out-of-memory policy for the control group: `0` (kill one task) or `1` (kill the whole group). *Recommend 0.*
  - B-0d Q3 (shared with owner tool) quota observation: unprivileged tripwire, or a restricted root observer. *Recommend the tripwire.*
  - Owner-tool Q1 formatter geometry (4 KiB blocks, 256-byte inodes, 16 KiB ratio, 64 MiB journal): *recommend yes.*
  - Owner-tool Q2 old disk generations that need retrofitting stay held for separate handling: *recommend yes.*
  - Owner-tool Q3 one shared policy parser for the owner tool and the model reader: *recommend yes.*
  - Bind F-B0D9-01 in the ratification record: the initial live tree takes the bound live limits.

Reviews: final recheck PASS for both (`UPMS_Gate_B_B0d_R8_and_Owner_Tool_R4_Claude_Mechanical_Recheck_2026-12-20.md`).

## 4. B-3 glue and R13

**B-3 r8 and R13 r5 (commit `4889425`): Claude delta review PASS / PASS** (`UPMS_Gate_B_B3_Glue_R8_and_R13_Sidecar_R5_Claude_Delta_Review_2026-12-20.md`). Full suite: 553 tests OK, 4 skipped. Mutation controls: all review edits killed (one argued equivalent and confirmed). One Low finding left (F-R9-01: two error labels untested; fails closed).

*Recommend: ratify B-3 r8 with R13 r5, together with D1 = (a).* The ratification record would:
- keep D2's installed path held until you decide D2;
- keep the full verifier restore held (no verified-image path exists yet) until per-operation restore limits and the fuller inventory check exist;
- mark the 864-second anchor window, 30-second stage limit and 32 MiB template ceiling as provisional;
- make dump-size enforcement a condition for lifting the D2 hold or opening READER;
- carry F-R9-01.

If you choose D1 = (b), r8 is not ready.

New fact for D2: on this host the package's own loader and C library are byte-identical to the system ones, so route (i) adds only the shell file.

## 5. Host and housekeeping

- **Reboot** when your other work allows. Nothing of mine needs to be running. Afterwards I check `nohibernate` read-only and record it, and you take the L0 sample.
- **Weekly push** to GitHub is due by 25 December (fast-forward of `upms-increment-16c-merged` only, never `main`).
