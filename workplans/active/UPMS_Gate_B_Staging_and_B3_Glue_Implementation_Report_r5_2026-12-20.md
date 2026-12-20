# UPMS Gate B staging and B-3 glue implementation report r5

## Change map

| Finding | Implementation or evidence |
|---|---|
| SC-R4-1 | Held option (a) fixture implements the anchor, selection and protected streams. Installed qualification is open. |
| F-R4-01 | Version 5 ordered oracle and a 14,049,280-byte table at a zero temporary-file limit. |
| F-R4-02 | Synthetic UID drift and ESRCH tests exercise the scoped sampler. |
| F-R4-03 and F-R4-04 | Added sidecar and PostgreSQL negatives. Walked the reachable program call sites and checked the direct source session. |
| F-R4-05 and F-R5-10 | Added the deferred owner-tool text and helper callers in B-3 rule 8's B-0d carry. |
| F-R4-06 and F-R5-01 | Added recovery-file refusal, startup overrides and all closed launch operations. |
| F-R5-02 and F-R5-03 | Reproduced E1 as refusal followed by stop and drain. E2 now refuses a descendant bootstrap after intake and drain. |
| F-R5-04 | Recorded the single-guard campaign and the real PostgreSQL peer assertion. |
| F-R5-05 and F-R5-06 | Named the sampler and exit order. Bound the key holder's write-phase exclusion and health checks. |
| F-R5-07 through F-R5-09 | Concurrent pipe consumption, private stderr tail, hard-limit close, and separate deadlines. |
| F-R5-11 and F-R5-12 | One dump compression rule and R13 r2 with exclusive creation and observing UID. |
| F-CAP2-01 and F-CAP2-02 | Added manifest ID shape checks and opener limits. Retained profile decisions before full-bound use. |
| F-CAP2-05 | Replaced cut-sized join and sort working sets. Identified remaining catalog, row-width and profile terms. |

20 December 2026 · SSDP 7.2.1 · Codex · Base `8e494f5496c94f4807932d27d3a08d817dca47e2` on `upms-increment-16c-merged`.
Author evidence for cross-family review. Installed E24 is held. SC-R4-1 option (a) is a proposal pending the owner's decision.

## Material findings and Serious Challenges

- **SC-R4-1, carried.** The independent cut test needs the anchor and selection scratch. The candidate exercises the named children and sinks on fixtures. 0.42 §B3 requires the owner's decision before these names become admitted sinks. R13 r2 also needs ratification. The existing installed reader still refuses before intake or creation.
- **SC-R5-INIT, D4 workload closure under 0.42 §B3.2.** `initdb` in the pinned PostgreSQL 16.15 source uses `popen` to start the bootstrap backend. The helper witness shows the top-level fixture launch. Shell and descendant executable attestation remains open. Bind that closure or bind an independently initialized and verified empty cluster before installed use. The owner can keep option (a) with that condition. The variant with an independently initialized cluster still needs a producer and first-access evidence. Option (b) would need a new independent cut oracle and its own review.
- **SC-CAP-02 and F-CAP2-04, carried from capacity review.** Full memory-controller delegation, peak simultaneous bytes and inodes, writer guards and failure amplification need separate capacity authority and evidence. These terms require independent measurements beyond a reader cursor or archive stream. No owner allocation layout change was needed for the fixture work.
- **Tombstone plan.** The first schema-44 regression found two changed refusal outcomes. The `IN` lookup chose an executor outside the initial streaming allowlist. Two correlated equality lookups restored the deletion-residue oracle. The targeted schema-44 tests passed after the change.
- **Pipe close.** A filtered PostgreSQL restore can finish before consuming the trailing parts of a custom-format archive. The child stream now drains output and observes the real exit status even after stdin closes. Verification's full-load route still refuses an early input close.
- **Dump protection and witness.** The holder disables dump access before reading keys. The fixture confirms its synthetic canary byte buffers directly and reads the public helper and paused child envelopes at each birth. The witness records descriptor numbers and classes. The helper's allowed pin and channel descriptors have direct regression coverage, including a descriptor above the lowered soft limit. The native pre-exec states and loader descendants still need installed qualification.
- **B-0d boundaries.** The r4 ratification applies by hash. The model, model tests, 0.42, owner tool allocation layout and L0 kit remain at the base. The deferred caller and fixture-only provisioning text is carried in B-3 r5. No B-0d revision is required for the exercised code.

## Source query and storage accounting

| Growing read | Working set and evidence |
|---|---|
| `_projection` and `logical_digest` | Use server cursors over a selected full unique non-null B-tree key. Refuse an unsupported key or cursor plan. Sequence state is read once. The large-table test checks both row equality and digest. |
| `_payloads` | Read events through a cursor. Look up the record by tenant and revision and look up each tombstone identity independently. Check the plan. Check canonical ID shapes before producing payload entries. Key inventory checks use point or presence reads. |
| `_log_rows` | Read by cursor. A correlated result-record lookup avoids a whole-cut join. The Python map remains proportional to the authenticated log count. |
| `_key_refs` | Use `UNION ALL` and a correlated key-version lookup. Check both cursors. Validate every observed purpose and deduplicate the resulting key references in the holder. Keep the previous deterministic final key order. |
| Cut and suffix reads | Tenant cardinality check, three archive-copy results, current backup configuration and latest revision, point reads of canonical operations, key matches and presence scans. Latest-revision reads have a top-one limit. The accepted schema supplies the revision index. |
| Schema, roles and database inventory | Registry, extension, relation and key catalog checks grow with catalog size. PostgreSQL's pinned `pg_dump` also has native catalog queries. Full profile relation, routine, configuration and role bounds and their actual source plans still need B-5b evidence. |
| One-row data and holder memory | A cursor does not bound a large field or the whole Python log, ID, key or payload indexes. The capture checks the two payload ID fields as canonical IDs. Largest row, authenticated log, key-list and full dump content bounds still need the capacity owner's admission terms. |

The source settings are `work_mem=4MB`, `hash_mem_multiplier=1`, zero parallel workers and `temp_file_limit=0`. The forced-sort control recorded a zero-byte temporary entry and no verification scratch change. SQL cursor safety covers the checked plan per query. Gate B full-demand evidence still has to bind the total active working set, row widths, catalog scale, native tools and host memory charge.

The ordinary opener can enforce the expanded-byte limit over the entire zstd stream and a material member count before each extraction. The fixture proposal requires explicit ceilings. The ordinary legacy caller keeps optional limits for compatibility. The image opener's plaintext writer has a separate ceiling no larger than its existing image limit. The capacity owner must charge the compressed ordinary spool, expanded parts and both clusters concurrently under the held anchor option, including block rounding, temp data, file metadata and partials.

## Fixture tests and mutants

- `b3-r5-final.log` records 96 passing B-3 and B-0d tests. The pinned PostgreSQL 16.15 fixture exercised all 19 birth slots in 22.88 seconds for the combined birth and workload sequence. The table was 14,049,280 bytes under `temp_file_limit=0`. The forced-sort control recorded zero bytes and unchanged verification scratch.
- `legacy-final.log` records 91 passing schema-44, image and archive tests using the schema-capable fixture PostgreSQL. `archive-r5-final.log` repeats the archive operations, the expansion cap and the image round trip against the final archive parser. It records 33 passing tests. These 33 overlap the earlier 91.
- Each of the three runs recorded zero real-host probes. All 26 final-review variants were killed in `final-mutants/mutation-summary.tsv`. The 15 ratification hash rows and 31 B-0d amendment hash rows match the working tree.

| Variant | Guard or boundary | Final result |
|---|---|---|
| H01 | Helper peer credentials | Killed |
| H02 | Holder alive after request parse | Killed |
| H03 | Public helper thread gate | Killed |
| H04 | Close inherited descriptors | Killed |
| H05 | Zero helper core limits | Killed |
| H06 | Stop and cancel target kinds | Killed |
| H07 | One-use slot | Killed |
| H08 | Live postmaster required before a client request | Killed |
| H09 | Holder thread and process ownership | Killed |
| H10 | Reply descriptor type | Killed |
| H11 | Holder expects credentials of the exact helper | Killed |
| H12 | Empty argument where required | Killed |
| H13 | Live-slot drain refusal | Killed |
| H14 | Helper liveness check before a send | Killed |
| H15 | Closed snapshot grammar | Killed |
| H16 | Installed handoff fallthrough hold | Killed |
| MY3 | One port per sidecar | Killed |
| MY4 | Sidecar device, owner and link guard | Killed |
| MY5 | Sidecar type and mode guard | Killed |
| MY7 | UID reread inside observation | Killed |
| MY9 | Capture's own catalog admission | Killed with PostgreSQL |
| MY10 | Dump session reread | Killed with PostgreSQL |
| MY11 | Verification destination syntax | Killed |
| MY12 | Stable socket identity | Killed |
| MY13 | Catalog function setting check | Killed with PostgreSQL |
| MY15 | Direct libpq peer check | Killed with PostgreSQL on rerun |

The original set is H01–H16 and MY3, MY4, MY5, MY7, MY11 and MY12. The four additional PostgreSQL checks close the cases highlighted by the r3 review. Each variant used a fresh fixture source copy and ran its named test. H11 replaces the expected helper identity with the holder identity to expose the caller check. MY15 survived its first run because the test checked the pathname probe instead of the direct connection. It failed after a direct connection with a wrong PID was added. E1 and E2 ran as synthetic lifecycle regressions. No historical mutant log was counted as a current result.

## Decisions reserved to the owner

1. **May the comparison database and extracted archive live in verification scratch?** Approve option (a) with R13 r2 and an explicit capacity term. Keep it held until the anchor initialization route has a reviewed workload and first-access proof. The existing independent cut comparison can then stay in place.
2. **How may an empty anchor be initialized?** Prefer an attested public initialization path whose entire launch closure and descendants are covered. If that cannot be qualified, approve a bound independent empty-cluster producer and transfer. If neither fits the contract, commission the oracle redesign in option (b).
3. **May the content limits be checked after source startup but before sealing?** Use that phase for the row, dump and key-list checks. Reserve the source's startup and WAL effects at READER and retain the PREPARED hold on refusal. A stopped database content reader would need its own evidence.
4. **When can the bounded fixture work proceed before real Gate C amplification is known?** Reserve the later space with hard writer limits before B-5b. Measure real high-water and failure data before the first Gate C target write. Decide this with SC-8 and the pending capacity and topology amendment.

## Required disclosures

1. **Material findings.** The findings above come from local source review, the pinned PostgreSQL source, isolated test runs and the mutation logs. No agents were launched. The software work produced no scientific findings.
2. **Realized results and null envelope.** The work ran mechanism and schema-44 engineering fixtures and prepared review evidence. It examined helper operations, packet and lock control, death and refusal paths, environment, forks, descriptors, bounded archive and image reads, source executor plans and logical equivalence, and exact file bindings. It did not exercise a sealed installed reader positive, an owner-authorized real cgroup or cross-UID launch, real ext4 or LUKS capacity, public `initdb` descendant attestation, live fault or reboot, or the full admitted profile. The materiality basis is 0.42 §B3 and §B5.4, the E24 decision, the B-0d r4 ratification and C2 F-launch. There is no live acceptance inference.
3. **Variants.** The mutation campaign used 26 distinct single-guard changes from the r4 and r3 review lineages. MY15 first survived, then was killed with the direct-connection assertion. The final 26-variant replay used the final candidate bytes. The run records at least seven successive helper candidate states on the same fixture data. These covered environment and refusal handling, expanded guard coverage, the anchor operation witness, early stream close, dump protection, the repaired witness, and the final parser cwd and authentication readback. A separate schema-44 run first exposed the tombstone lookup plan and a focused rerun checked the repair. An earlier test invocation failed at environment setup. There was no held-out dataset. The user supplied the key-order choice and held anchor placement. The candidate was selected for exact cut equality, bounded source execution and positive hold behavior. Kind and chronology of any earlier unrecorded trials remain unknown.

The full author report is also stored at `R/.dev/runs/s16cb3h/findings.md`.
