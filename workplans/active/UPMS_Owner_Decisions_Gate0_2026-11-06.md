# UPMS Owner Decisions on the Gate 0 Questions, 6 November 2026 (D-123 to D-132)

6 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · decision record, not architecture authority

**These are owner decisions.** After sixteen Codex review rounds of the Gate 0 specification package, the author reported the state of the package and the ten questions of `UPMS_Gate0_Owner_Questions_2026-11-06.md`, each with the author's recommendation, and asked "Do you accept the proposed D-123 as written?". The owner answered **"I accept all. Proceed."** (6 November 2026). The author reads "all" as the ten recommendations of that file at the hash below, D-123 among them; the decision text is the author's wording of those recommendations, and where it says more than the owner was shown, the recommendation as shown governs.

## 1. Bound text

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Gate0_Owner_Questions_2026-11-06.md` | `14f95265796956beb409b6f732a8be114813c3c9c78edcc5002de5437bbf77a0` | The ten questions and recommendations the owner accepted |
| `workplans/active/UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` | The proposed D-123, decided here as proposed |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_7.md` | `465acb17e6c3f80637ec4a40470f9585ae134975cde545c6d1bcaa6df45041bf` | The profile whose **OWNER** rows D-125 to D-129 answer, and whose probes D-130 authorizes |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_9.md` | `790ffd765376dacb0b90b0c658d4b8fa180963220b0fc7611fc4cd1bd72aaf21` | D4 specification; technical PASS conditional only on D-123 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_6.md` | `827271d79b9c637fb41e89756a2f446a2862bec10871a934c7fb01cf1023e0a5` | Evidence specification; technical PASS conditional only on D-123 |
| `workplans/active/UPMS_Gate0_Specification_1_6_Independent_Review.md` | `cae0937cc9dbdccc4b59b505dd3c997a9a02be33f4e85d65aa1d09c6fc5e5b7a` | The Codex review giving both conditional PASSes |

## 2. Decisions

| ID | Question | Decision |
| --- | --- | --- |
| **D-123** | 1 | **Accepted as proposed:** for Slice 1a-core and later slices, the restore coverage line (D-65); decision status limited to `reported` and `recorded` with their labels (the `validated` states, signatures and the late-objection delta stay unaccepted until the slice that introduces them); and the "cites a withdrawn record" label (D-83). Every other surface D1 1.20 §11 marks beyond the requested deliverable stays unaccepted. This closes SC-G0-01 for these three surfaces. |
| **D-124** | 2 | The author prepares one consolidated confirmation record of the proposal and of D-1 to D-100 for the owner to review. Preparing it confirms nothing: each decision is confirmed or changed only by the owner's answer to that record (core §16). |
| **D-125** | 3 | **Secondary node:** a second machine the owner controls, on another site, hosting the data replica (synchronous standby and payload mirror) and the recovery-log copy as separate services, the KMS state and the encrypted backups; the recovery-log copy is put on a third location if practical. **The machine, its site, endpoints and failure domains are not yet named**; they are needed before probes P-2, P-3, P-8 and P-10 can run. |
| **D-126** | 4 | **KMS:** a local OpenBao (or HashiCorp Vault) server with its transit engine, with a replicated storage backend whose second member runs on the secondary node and unseal material held off both nodes by the owner (profile 0.7 §3.6 option (a)). **Where the recovery credentials and unseal material are kept is not yet named.** Per-unit cryptographic erasure stays unclaimed until the KMS is qualified (annex R11). |
| **D-127** | 5 | **Host:** the storage holding UPMS data is encrypted at rest, and 64 GiB is allocated to UPMS as a quota or dedicated volume, with the 12.8 GiB disk-admission reserve. The author observed after this decision that the host's root volume (`/dev/nvme0n1p5`, ext4) is **not** encrypted (no LUKS mapping, no `crypttab`), so this needs an owner action before real memory content is stored (§3). |
| **D-128** | 6 | **Pilot lifecycle workload,** as proposed in profile 0.7 §3.7: deletions 1% of event revisions per month, spread uniformly, with bursts of 1,000 in an hour; corrections and redactions 0.5% per month; one full re-index and one embedding-model change per year; at most 2 concurrent merges, 1 purge rewrite and 1 rebuild per tier, with purge prioritized over merges. |
| **D-129** | 7 | **Capture path** is chosen after probe P-5. **The default session grant is kept:** agent sessions get `read` and `write` on the owner's personal scope; deletion, redaction and correction of records a session did not write need the owner's direct entry. |
| **D-130** | 8 | **Probes P-1 to P-10 are authorized,** with installing PostgreSQL 16, downloading the pinned Python runtime, libraries and local models named by the D4 specification, and connecting to the secondary node and the KMS. The recommendation said "once questions 3 to 5 are answered"; the author reads that as applying to each probe through what it needs: probes that touch neither the secondary node nor the KMS (P-1, P-4 to P-7, P-9) run now on synthetic data within the allocation; P-2, P-3, P-8 and P-10 wait for D-125 and D-126 to be made concrete. No probe uses the owner's memory content; P-5 inspects the structure, not the content, of Codex's local session records. |
| **D-131** | 9 | **P-6 decides first.** If it shows that Codex cannot report remaining input or reserve one allocation per model input, the author asks D3 (with D2) for a different context rule under the memory-service profile rather than accepting that every agent-facing read is unavailable. |
| **D-132** | 10 | **Qualification claims** (classes, languages, workload families, limits, attempt schedule, generation and adjudication resources) are decided after calibration, as D-122 says. |

## 3. Observations after the decisions

These are the author's observations, made with read-only commands after the owner's answer; they decide nothing.

- **Disk encryption (D-127).** `lsblk` shows the root filesystem as plain ext4 on `/dev/nvme0n1p5`, with no device-mapper volume and no `/etc/crypttab`. The other mounted volumes (`/mnt/data`, ext4, 93% used; an external exFAT drive, 96% used) are not encrypted either. Encrypting storage is a system and security change the author may not make. The author recommends a dedicated 64 GiB LUKS2 volume (a partition or a loop-mounted container file) mounted as the UPMS data directory, which meets both the allocation and encryption at rest for UPMS data; swap and temporary files are a residual the owner should decide on.
- **Installation (D-130).** `sudo` cannot run in the author's sandbox ("no new privileges"), so packages cannot be installed from the distribution repository as profile 0.7's P-1 says. A PostgreSQL 16 build installed without root into a user environment (for example conda-forge) is the practical route; that is an instance binding the next profile revision records.

## 4. What this record does not decide

It ratifies no text. The D4 specification 0.9 and the evidence specification 1.6 now have a technical PASS whose only condition D-123 meets, but they become accepted-current only when the owner ratifies them. Gate 0 is not passed: the profile needs D-125 and D-126 made concrete, D-127 carried out, the probes run and reviewed, and the proposal and D-1 to D-100 confirmed (D-124). D-1 to D-122 stand as recorded.
