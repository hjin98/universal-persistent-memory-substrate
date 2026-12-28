# Universal Persistent Memory Substrate (UPMS)

UPMS is a model-independent memory service for continuing project work by people and agents. It preserves observations, keeps revisable assessments of them, and supplies what an integrated runtime needs to enforce permitted uses of memory.

## Status

The architecture, the Slice 1a-core specification and its evidence specification are accepted (see [`AGENTS.md`](AGENTS.md)); Gate 0 was passed on 22 November 2026 (owner decision D-182, [`workplans/active/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md`](workplans/active/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md)). The implementation is in [`src/upms`](src/upms/README.md). Only the parts that `AGENTS.md` names are accepted, each within its stated scope. See [`workplans/README.md`](workplans/README.md) for the documents and their lineage.

## Method

Development follows the Scientific Software Development Protocol (SSDP) 7.2.1. Agents and contributors should start with [`AGENTS.md`](AGENTS.md).

## Install, run and test

[`src/upms/README.md`](src/upms/README.md) tells how to create and start an instance, what a refused start means, what `upms status` shows and what to do after an upgrade. [`tests/README.md`](tests/README.md) tells how to run the tests.

## Repository layout

| Path | Contents |
| --- | --- |
| `AGENTS.md` | Instructions for agents and contributors |
| `workplans/active/` | Architecture proposals, manual candidates, reviews and review requests in progress |
| `workplans/archive/` | Completed or superseded workplans |
| `history/SEMANTIC_EVOLUTION.md` | Reasons for material semantic changes |
| `src/upms/` | The Slice 1a-core implementation |
| `tests/` | Tests against a real PostgreSQL server |
| `tools/hostcheck/` | The host confidentiality check (D4 §16.1) |
| `tools/egress/` | The network guard for a role's processes (profile 0.60 §3.1) |
| `tools/study/` | Programs for the studies of the evidence specification |
| `tools/record_schema.py`, `tools/dependency_gate.py` | The recorded database schema, and the check of the dependencies |
| `probes/gate0/` | Gate 0 feasibility probes and their retained results |

## License

UPMS is released under the [MIT License](LICENSE).
