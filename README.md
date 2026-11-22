# Universal Persistent Memory Substrate (UPMS)

UPMS is a model-independent memory service for continuing project work by people and agents. It preserves observations, keeps revisable assessments of them, and supplies what an integrated runtime needs to enforce permitted uses of memory.

## Status

The architecture, the Slice 1a-core specification and its evidence specification are accepted (see [`AGENTS.md`](AGENTS.md)); Gate 0 was passed on 22 November 2026 (owner decision D-182, [`workplans/active/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md`](workplans/active/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md)). Implementation of Slice 1a-core has begun in [`src/upms`](src/upms/README.md) and is not accepted. See [`workplans/README.md`](workplans/README.md) for the documents and their lineage.

## Method

Development follows the Scientific Software Development Protocol (SSDP) 7.2.1. Agents and contributors should start with [`AGENTS.md`](AGENTS.md).

## Repository layout

| Path | Contents |
| --- | --- |
| `AGENTS.md` | Instructions for agents and contributors |
| `workplans/active/` | Architecture proposals, manual candidates, reviews and review requests in progress |
| `workplans/archive/` | Completed or superseded workplans |
| `history/SEMANTIC_EVOLUTION.md` | Reasons for material semantic changes |
| `src/upms/` | Slice 1a-core implementation, in progress |
| `tests/` | Tests against a real PostgreSQL server |
| `tools/hostcheck/` | The host confidentiality check (D4 §16.1) |
| `probes/gate0/` | Gate 0 feasibility probes and their retained results |

## License

UPMS is released under the [MIT License](LICENSE).
