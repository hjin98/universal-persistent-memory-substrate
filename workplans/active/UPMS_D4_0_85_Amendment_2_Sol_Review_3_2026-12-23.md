# Review 3 of D4 0.85 Amendment 2

23 December 2026 · SSDP 7.2.1 · D4 · Codex review. **NO-PASS for the assembled Draft 3.** D-209 and D-210 govern the accepted text. The four requested changes carried over. Two conflicts in the proposed text remain open.

## Material findings

**F-A2-10 · SERIOUS CHALLENGE, CM-6.** A checkpoint can fit on page one while the first complete index hit cannot fit beside it. Draft 3 requires the checkpoint-only page. CM-6 still requires the hub, checkpoint and retrieval in the result at each layer. That oracle could reject a conforming page or prompt an implementer to drop or cut the checkpoint. Replace “`get_context`'s result at each layer contains its hub, checkpoint and retrieval components (with a fixture whose retrieval hits occur in neither of the others)” with “At each layer, a fixture whose hub, eligible checkpoint and retrieval-only hits fit on one page returns all three. Under a tighter bound, components may be deferred as specified in §§10.8–10.10.” Add to CM-6’s setup “Request `excerpt` with a bound that holds the whole projected checkpoint and one complete `index` hit, but is too small for any longer exact excerpt of that hit.”

**F-A2-11 · SERIOUS CHALLENGE, §10.8 point 2.** A caller can supply a positive `max_content` below the size of the checkpoint-only page, even when that checkpoint fits at the class limit. “The page carries the checkpoint without a hit” then demands a page §10.10 forbids. The later “fits no page” clause leaves open whether to count pages at a higher bound. Replace “If the checkpoint and the first hit in its smallest form do not fit together, the page carries the checkpoint without a hit.” with “If the checkpoint and the first hit in its smallest form do not fit together, serve the whole projected checkpoint by itself if it fits within the current bound. If the leading checkpoint does not fit by itself, use §10.10 recovery without serving a hit ahead of it.”

## Carryover from Review 2

| Finding | What Draft 3 carries over |
| --- | --- |
| F-A2-06 | The minimum is the complete index item, including citations and qualifications, on a page that still reports `excerpt`. The layer table points to the rule below it. CM-6 has the requested added result, with the existing conflict above. |
| F-A2-07 | The operation row and X21 subtract fixed page content first. C-10.8-1 follows X21's row-room clause, including reuse and priority. |
| F-A2-08 | X21 sets one bound and an unchanged projection, with the deferred hub line and second hit fitting on page two. Wording note. “Exactly one hit, even at the smallest hit form” would make page-one capacity explicit. |
| F-A2-09 | Priority is for the latest eligible checkpoint. A missing payload gets a locator, and an over-limit projection marks its omission. With no eligible checkpoint, ordinary allocation applies. |

## CM-6 witness and runs

`test_CM6_context_serves_whole_index_hit_at_excerpt` shares X21's fixed rows and uses the packer, pinned tokenizer and PostgreSQL-backed delivery. I chose a bound from the compact page's measured size and checked that even a 40-token excerpt costs more with these rows. The test compares the whole index item in JSON, the cited and qualified rendering, and `detail: excerpt` in the delivery envelope. X21 keeps its original inputs and assertions.

| Log | Run | Pass | Fail | Skip |
| --- | ---: | ---: | ---: | ---: |
| `a2d3-cm6-control.txt` | 1 | 1 | 0 | 0 |
| `a2d3-test_increment16c8c_db.txt` | 24 | 24 | 0 | 0 |
| `a2d3-test_increment16c8c.txt` | 5 | 5 | 0 | 0 |
| `a2d3-test_index_e2.txt` | 23 | 23 | 0 | 0 |

The focused control used the same test and unedited product. Each separate registry edit ran one test and failed in its intended assertion, with zero passes, skips or errors.

| Mutant and log stem | Failure |
| --- | --- |
| `a2_cm6_index_hit_loses_metadata` | The JSON item lost its selected span and support field. |
| `a2_cm6_fallback_relabels_page` | The envelope reported `index`. |

The mutant logs end in `.txt`. `a2d3-anchors.txt` records the two edited source hashes and 2,077 definitions with zero invalid anchors. The E2 log records two open-connection cleanup warnings. Runs used Python 3.12.16, PostgreSQL 16.15 over Unix sockets, niceness 19 and at most three test runners at once.

## Evidence limits and lineage

The two text findings and the logged test and mutant outcomes are the material findings. No agents ran. This produced D4 evidence on synthetic records and reviewed the named text, checkpoint selection, recovery, packing and delivery. The witness ends at the delivery envelope. Its scope excludes ranking, real token issuance, transport handover and eligibility changes. Live qualification and the merged full suite are outside this review.

I reviewed one draft against Review 2 and ran one witness revision against three product variants. The two mutants separately modify the supplied product to isolate item metadata loss and an incorrect envelope layer. The fixture, its sizing probes and the assertions were fixed before the runs.

## SHA-256

Draft 3 is `87f23f0144dc0d46aa1de9412098bdf297861d70ef369f682ad6758f1dc3b351`. Review 2 is `720d078eb75636ec5ddca87f4619e43f3d35468120fa6bb7206106e3b5791f7a`. The D4 and evidence inputs match the D-209 hashes and Amendment 1 matches D-210.

| File | Old | New |
| --- | --- | --- |
| `tests/test_increment16c8c_db.py` | `3436fdddeb1232092348a87af823fa0f03caf112c578319066a5b0b25efa79ad` | `171bc9618c899915e34bceaf88a7193efc970720971c8ea094f877d95ab5c239` |
| `tests/review_mutants.py` | `bf57507671204b394d0f6f73dee09a4d86809174e41afdeee34d7d90fa0147e9` | `27357df606fa0aa62dc6f25c76ae51c0280180976aceab26d09eebef6fd92752` |
| This report | Absent | Supplied with delivery |

The two test files have no owner-tool pin. Product code and governing records were read-only.
