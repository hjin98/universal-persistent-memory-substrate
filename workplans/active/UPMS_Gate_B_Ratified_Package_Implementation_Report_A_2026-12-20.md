# UPMS Gate B ratified package implementation report A r1

20 December 2026 · SSDP 7.2.1 · Codex · D4 fixture candidate

The subject is the Round A working copy on `upms-increment-16c-merged` above
`96e6b2674d4109b911e7c92c13d3426c24363f01`. The [20 December owner ratification](UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md)
binds the governing package and has SHA-256
`5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`.
The candidate and replacement hashes are for independent review and owner binding.

## Change map

| Authority | Round A implementation and fixture boundary |
|---|---|
| Owner §1 D1, R13 r5 | Bind `_OPTION_A_OWNER_DECISION_SHA256` to the ratification. Verify its digest against the tracked record bytes. The exact digest admits the three option (a) names at `scratch:verify`. Missing, malformed and different valid digests refuse. Wrong-root names still refuse. |
| Owner §§1 and 4, F-R9-01 | Missing shell and missing `empty-path` produce the exact `b3_initializer_shell_unproved` and `b3_initializer_path_unproved` labels, each caused by `FileNotFoundError`. The installed READER handoff and the initializer helper's fixture admission retain their distinct refusals. |
| Capacity r6 §4 ordinary archive, B-3 r8 lift condition | Before creating or copying a dump member in Gate B selection, count both apparent member sizes against one 201,326,592-byte ceiling. The over-limit or negative-size refusal names `ordinary_dump_ceiling`. The anchor's provisional 864-second window uses the same ceiling constant. The header fixture admits exactly 192 MiB, refuses one byte over and covers the ordinary legacy path. |
| B-0d r8 §§3 and 5, capacity r6 §4 erratum 228 | PREPARE opens the instance mount root with the readable directory flags and reuses the held scratch roots. The host reader verifies each root's identity against the visible root and the admitted device and mount ID, checks the inherit flag, then takes one availability sample on that same descriptor. It compares mounted block count, inode count and fragment size against the generation's independently bound tuple. The available fragments times fragment size give available bytes, and `f_favail` gives available inodes. Missing geometry, identity mismatch, unreadable flags or counters, and capacity misfit hold. |
| B-0d r8 §§3 and 5, F-B0D7-06 | Require the inherit flag clear on the independently held ledger parent before its fragment or availability read. Preserve its existing file rounding and growing-predecessor charge. PREPARE tests observe descriptor identity and equality between the ioctl and counter samples, and compare the preparation and owner stores across refusals. |
| B-0d r8 §§1 and 5, owner-tool r4 provisioning row | Installed `provision-b0d` refuses at dispatch before process setup, helper load, acquisition, or durable write. The fixture executes the extracted Python dispatch and its real `require` with an effect sentinel. |

The owner record format at the base has no mounted-geometry tuple. Round A carries
the tuple from the generation binding through readiness and holds on absence.
The fixtures inject a tuple independently of the counter sample and simulate the
project-inherit ioctl. The installed geometry producer and project-quota
observation belong to the deferred owner-tool and B-0d work. The archive boundary
fixture injects tar headers and short bodies to exercise the decision and the
order of file creation without a 192 MiB allocation.

## Proposed replacement bindings

| Path | Ratified rows or baseline | Previous SHA-256 | Round A SHA-256 |
|---|---|---|---|
| `ops-draft/upms-luks.sh` | B-0d r8 §6, owner-tool r4 inputs | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` | `7697bcc64fc5e8f5a1030ab58f9bb2d89b4b22cf0cf495356d53f2da7387c4b1` |
| `src/upms/archive.py` | B-3 r8 staging manifest | `ebd83c02ab4edf3c6889dd857e3d837fae01278b6cc82e484abcdefff2fe69a8` | `4e9fc45b70dbb16c008d0b86a1575d344b4a1307880618428aa540eb1da98718` |
| `src/upms/gateb_b3_capacity.py` | B-3 r8 staging manifest | `bf9ca0e5bfbfdab0258c290f99b4befd44b5452432e6699393eb493abc7651ee` | `71fa923c81be2438b1ab1085d9bc88efd9557201b2d34c05a39ba3e4b9127592` |
| `src/upms/gateb_b3_helper.py` | B-0d r8 §6 as rebound by owner §3, B-3 r8 staging manifest | `758bdf4a83c4f3fa19edf030b9bbf765c73f8d3fd475b6de2c718891e6905400` | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |
| `src/upms/gateb_entry.py` | B-0d r8 §6, owner-tool r4 inputs | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` | `591ca6cac46fd946c507d0bea7b818d0d2f0e69626938fcacaf706c91865a902` |
| `src/upms/gateb_host.py` | B-0d r8 §6, owner-tool r4 inputs | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` | `95da24d88832775caecc00b1127ae6192bfe5363ea74a1cee5feb02792f34394` |
| `src/upms/gateb_recovery.py` | B-3 r8 staging manifest | `88b2b615aa64799496978106149d8f58ab77cab610a7d626761eb866e888d62d` | `42b42b43fcd39f3ae36991d5868c1dbe0c2ea86244fbd167f0142092a9a24e41` |
| `tests/test_gateb_b3_glue.py` | B-3 r8 staging manifest | `a1abc66b0cec3c7355e19b0a17b3485e95db63e8cff9a0cb524e1e5156deae1b` | `a02bdb9bf6915d284e2f8b91bf4edb4a6a2fbb16e585e7fc91e5f597a98f720e` |
| `tests/test_gateb_host.py` | HEAD, added witness binding | `d8d482078100565a99751e5a1c01dcf4462569004622ea33679608c0f8ed448c` | `be69b129e9792bfcd9eee86bece791790f9000974c38ec08bed4841246d76733` |
| `tests/test_gateb_integration.py` | HEAD, added witness binding | `9347341b3a590ddee7bd8d8d19782abc24aee0c38bbfa739fc247b64d1728fff` | `baa806c6d52500f821e658cb0a90202440c18e5133ca4fe31f43f34c6127a215` |
| `tests/test_gateb_owner.py` | HEAD, added witness binding | `9cf0da0fd3b9090f0c0230e834d922acad03ab65e49188a61fa7ca33d23815cc` | `bc3f7cc29a6e1a47aed3d11e21bf41702fd37070998e76d0cf0bd80b925eb76a` |

The printed B-0d r8 helper row starts at
`c1715130f28ae5ea2294fad9de3c862625d4ae7106a7b31c79da9a4b01f0462c`.
Owner §3 already replaces it with the previous hash in the table. The Round A
helper edit shares the numeric ceiling used by the timeout calculation and
leaves the ratified §1 caller edges intact.

## Fixture verification

- The initial focused control passed all 12 tests.
- The final affected regression passed all 139 tests, including the host reader, B-3
  endpoint and helper lifecycle fixtures, PostgreSQL capacity fixtures,
  installed provisioning dispatch, and PREPARE plan and apply. Two additional
  legacy archive validations passed with disposable PostgreSQL.
- With relocatable PostgreSQL, the supervisor's existing anchor-init
  fixture failed with `b3_initializer_shell_unproved` on both Round A and
  unmodified `96e6b26`. This environment supplies no passing full initializer
  witness for that case. SC-R5-INIT's D4 qualification owner retains it.
- The supplemental five-module regression was interrupted after partial
  progress and a failure indicator. It supplied no completed suite result.

Each single edit ran with `nice -n 19 python -m tests` against a fresh copy of
the final fixture candidate. All 31 failed the named test. The completed
controls and mutant runs reported zero real-host probes. The exact edits,
fixture snapshot hashes, and logs are under `R/.dev/logs/s16cimpA`. The result
TSV hashes to `83802f40a1f9d8103ef4cdec6f3e69d781f43f0d0a25d0cbdfa0f9846b305d1b`
and the snapshot index hashes to
`0423bb0e18ea94dbae6c4ab1ea881912ca3e5f45ac64b007d90c7bc14e948eaf`.

| Edit | Single change | Failing witness |
|---|---|---|
| A01 | Reset activation hash to `None` | `test_option_a_inventory_requires_owner_binding_and_exact_root` |
| A02 | Accept arbitrary hex digest | same |
| I01 | Drop `OSError` from component mapping | `test_initializer_maps_missing_shell` |
| I02 | Drop `OSError` from search-path mapping | `test_initializer_maps_missing_empty_path` |
| D01 | Omit combined ceiling | `test_selection_enforces_combined_ordinary_dump_ceiling` |
| D02 | Refuse equality | same |
| D03 | Count tenant dump alone | same |
| D04 | Count canonical dump alone | same |
| D05 | Count every ordinary archive member | same |
| D06 | Allow negative member size | same |
| D07 | Apply Gate B limit to legacy path | same |
| D08 | Raise shared ceiling to 193 MiB | same |
| P01 | Permit missing geometry binding | `test_prepare_physical_capacity_refuses_before_writes` |
| P02 | Omit root inode match | `test_allocation_availability_rejects_unproved_mount_root` |
| P03 | Omit device match | same |
| P04 | Omit held descriptor mount ID | same |
| P05 | Omit visible descriptor mount ID | same |
| P06 | Accept unsuccessful ioctl reply | `test_physical_capacity_refuses_unproved_inherit_flag_before_statvfs` |
| P07 | Permit set inherit flag | same |
| P08 | Omit ioctl `OSError` mapping | same |
| P09 | Ignore mounted block total | `test_prepare_physical_capacity_refuses_before_writes` |
| P10 | Ignore mounted inode total | same |
| P11 | Ignore mounted fragment size | same |
| P12 | Restore custody subdirectory as the physical sample source | `test_prepare_physical_capacity_samples_only_held_roots_and_ledger_parent` |
| P13 | Open instance descriptor with `O_PATH` | same |
| P14 | Bypass the external ledger parent check | `test_prepare_physical_capacity_refuses_before_writes` |
| P15 | Use total free fragments in place of available fragments | `test_capacity_bound_and_write_fault_are_distinct` |
| P16 | Use total free inodes in place of available inodes | same |
| P17 | Ignore block shortage | same |
| P18 | Ignore inode shortage | same |
| O01 | Remove early installed provisioning refusal | `test_installed_provision_refuses_before_owner_effects` |

## Review boundary

No new Serious Challenge to the ratified clauses was found. Round B owns the
control memory leaf and `MemoryMax=`, quota observation tripwire, owner-tool
formatter geometry and `upms-project-quota`, shared parser, stopped-source Q1
counters, per-operation verifier restore and between-attempts route. The
installed initializer qualification and installed READER remain held.
