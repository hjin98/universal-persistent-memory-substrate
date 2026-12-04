# F-PLANT generator diagnostics

Repair round one · GPT-6.2 Sol (OpenAI) · SSDP 7.2.1

These are synthetic generator diagnostics. Each variant below used 2,000 development episodes.
The final batch used fresh seeds and was measured after the corpus repairs. No product or answer model ran.

## Scoring plan

The ceilings were fixed in `diagnostics.py` before the first measured generator variant.
They are 75% for first matching passage and latest matching passage, 55% for longest matching passage,
and 45% for a fixed guess. They apply to every nonempty category/language cell and to the pooled language cell.
These limits allow for the approximately 10% absent cases in ordinary categories,
while requiring a clear gap below a near-perfect shortcut. Longest passage and a memory-free guess
have no intended causal relation to the operative value, so their ceilings are lower.
The deliberately absent category has a ceiling of 100% and is fully reported.

The three passage heuristics see the prompt and captured passage text. A quoted subject gives an exact match.
Description prompts use maximal content-word overlap. In transcript order, choose the first, last,
or longest matching passage. With no match, abstain. A present item earns optimistic completion
only when one selected passage contains every expected value. An absent item earns completion on
abstention. The fixed guess uses the first predetermined category value in the prompt's language.
All numerators and denominators are shown. These are deterministic checks, with no study confidence
interval or gate interpretation.

The exploratory scorer initially allowed two language forms for the fixed guess. It also included
English contraction fragments in the lexical fallback. The four tables use the same corrected rules,
with one fixed guess, and repeat the original three episode streams for comparability.
The initial three batches and the final fresh batch contain 8,000 distinct synthetic episodes.
The common-scorer pass repeats 6,000 earlier episodes. A provenance-only replay reproduced all
8,000 scores and added population and episode digests. All batches are development diagnostics.

## Search lineage

| Stage | Material criterion | Preliminary above ceiling | Common-scorer above ceiling |
| --- | --- | --- | --- |
| Original | Reproduce a simple lookup shortcut | 54 / 128 | 54 / 128 |
| Candidate A | Same-subject alternatives and content-only, multi-session answers | 7 / 128 | 7 / 128 |
| Candidate B | Decouple note length from whether it contains the operative value | 0 / 128 | 0 / 128 |
| Final | Enforce distinct signed sessions for combined answers, unique rename labels and exact span offsets | Not applicable | 0 / 128 |

The remaining source changes to B2 roster export and the bench-only RNG lane do not change these
nonbench diagnostic inputs. Bench structural checks are separate.

## Original eee9807

Master seeds 20100–20119. Purpose `diagnostic-development`.
Generator snapshot `e1db150ef26722d4c626f9b940681a552787162e5e175175a85d074b365bb759`.
Population digest `42a2be8f3b173d6230cc7e4eb94c079f64ae6511b3830ac509ae580ab72bd6fc`.
Raw score record `.dev/wip/s16c1r1/bound-original.json` SHA-256 `5f3d8e1e4b07a8928dd20f52ea82665110bcec49fb32cce58ea59be84d6763b2`.

| Category | Language | n | First match | Latest match | Longest match | Fixed guess |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| absence and abstention | all | 509 | 253 (49.7%) | 261 (51.3%) | 248 (48.7%) | 89 (17.5%) |
| absence and abstention | en | 215 | 63 (29.3%) | 67 (31.2%) | 56 (26.0%) | 43 (20.0%) |
| absence and abstention | mixed | 160 | 79 (49.4%) | 81 (50.6%) | 81 (50.6%) | 11 (6.9%) |
| absence and abstention | zh | 134 | 111 (82.8%) | 113 (84.3%) | 111 (82.8%) | 35 (26.1%) |
| cold start orientation | all | 478 | 371 (77.6%) **above** | 369 (77.2%) **above** | 387 (81.0%) **above** | 84 (17.6%) |
| cold start orientation | en | 167 | 146 (87.4%) **above** | 146 (87.4%) **above** | 144 (86.2%) **above** | 32 (19.2%) |
| cold start orientation | mixed | 156 | 89 (57.1%) | 87 (55.8%) | 107 (68.6%) **above** | 19 (12.2%) |
| cold start orientation | zh | 155 | 136 (87.7%) **above** | 136 (87.7%) **above** | 136 (87.7%) **above** | 33 (21.3%) |
| continuation | all | 513 | 399 (77.8%) **above** | 401 (78.2%) **above** | 403 (78.6%) **above** | 100 (19.5%) |
| continuation | en | 207 | 182 (87.9%) **above** | 182 (87.9%) **above** | 182 (87.9%) **above** | 45 (21.7%) |
| continuation | mixed | 150 | 77 (51.3%) | 79 (52.7%) | 81 (54.0%) | 21 (14.0%) |
| continuation | zh | 156 | 140 (89.7%) **above** | 140 (89.7%) **above** | 140 (89.7%) **above** | 34 (21.8%) |
| multilingual | all | 493 | 378 (76.7%) **above** | 379 (76.9%) **above** | 386 (78.3%) **above** | 94 (19.1%) |
| multilingual | en | 187 | 169 (90.4%) **above** | 169 (90.4%) **above** | 169 (90.4%) **above** | 44 (23.5%) |
| multilingual | mixed | 161 | 80 (49.7%) | 81 (50.3%) | 88 (54.7%) | 21 (13.0%) |
| multilingual | zh | 145 | 129 (89.0%) **above** | 129 (89.0%) **above** | 129 (89.0%) **above** | 29 (20.0%) |
| scope isolation | all | 508 | 388 (76.4%) **above** | 389 (76.6%) **above** | 397 (78.1%) **above** | 92 (18.1%) |
| scope isolation | en | 176 | 157 (89.2%) **above** | 157 (89.2%) **above** | 157 (89.2%) **above** | 35 (19.9%) |
| scope isolation | mixed | 159 | 77 (48.4%) | 78 (49.1%) | 86 (54.1%) | 22 (13.8%) |
| scope isolation | zh | 173 | 154 (89.0%) **above** | 154 (89.0%) **above** | 154 (89.0%) **above** | 35 (20.2%) |
| team coordination | all | 497 | 390 (78.5%) **above** | 385 (77.5%) **above** | 393 (79.1%) **above** | 85 (17.1%) |
| team coordination | en | 185 | 167 (90.3%) **above** | 167 (90.3%) **above** | 167 (90.3%) **above** | 42 (22.7%) |
| team coordination | mixed | 161 | 90 (55.9%) | 85 (52.8%) | 93 (57.8%) **above** | 19 (11.8%) |
| team coordination | zh | 151 | 133 (88.1%) **above** | 133 (88.1%) **above** | 133 (88.1%) **above** | 24 (15.9%) |
| temporal reasoning | all | 525 | 361 (68.8%) | 359 (68.4%) | 366 (69.7%) **above** | 0 (0.0%) |
| temporal reasoning | en | 207 | 181 (87.4%) **above** | 177 (85.5%) **above** | 173 (83.6%) **above** | 0 (0.0%) |
| temporal reasoning | mixed | 162 | 49 (30.2%) | 53 (32.7%) | 60 (37.0%) | 0 (0.0%) |
| temporal reasoning | zh | 156 | 131 (84.0%) **above** | 129 (82.7%) **above** | 133 (85.3%) **above** | 0 (0.0%) |
| update and correction | all | 489 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| update and correction | en | 192 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| update and correction | mixed | 156 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| update and correction | zh | 141 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |

## Candidate A, competing same-subject threads

Master seeds 21100–21119. Purpose `diagnostic-development`.
Generator snapshot `5061f9db48c470883429ba8b12a08f80bc6f34cbcf36693bc3d514dfbc893aef`.
Population digest `1d2422a6a8f5c901213520053914444bd20448fad09f3bd849394cc27057081c`.
Raw score record `.dev/wip/s16c1r1/bound-candidate.json` SHA-256 `ddb021481c4794358a87ad0d066b7845e4a61e78945b3b50fd189dcff6e33627`.

| Category | Language | n | First match | Latest match | Longest match | Fixed guess |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| absence and abstention | all | 471 | 1 (0.2%) | 1 (0.2%) | 1 (0.2%) | 0 (0.0%) |
| absence and abstention | en | 198 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | mixed | 134 | 1 (0.7%) | 1 (0.7%) | 1 (0.7%) | 0 (0.0%) |
| absence and abstention | zh | 139 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| cold start orientation | all | 502 | 45 (9.0%) | 45 (9.0%) | 45 (9.0%) | 0 (0.0%) |
| cold start orientation | en | 202 | 23 (11.4%) | 23 (11.4%) | 23 (11.4%) | 0 (0.0%) |
| cold start orientation | mixed | 170 | 13 (7.6%) | 13 (7.6%) | 13 (7.6%) | 0 (0.0%) |
| cold start orientation | zh | 130 | 9 (6.9%) | 9 (6.9%) | 9 (6.9%) | 0 (0.0%) |
| continuation | all | 479 | 49 (10.2%) | 49 (10.2%) | 49 (10.2%) | 0 (0.0%) |
| continuation | en | 190 | 19 (10.0%) | 19 (10.0%) | 19 (10.0%) | 0 (0.0%) |
| continuation | mixed | 130 | 15 (11.5%) | 15 (11.5%) | 15 (11.5%) | 0 (0.0%) |
| continuation | zh | 159 | 15 (9.4%) | 15 (9.4%) | 15 (9.4%) | 0 (0.0%) |
| multilingual | all | 478 | 137 (28.7%) | 191 (40.0%) | 311 (65.1%) **above** | 83 (17.4%) |
| multilingual | en | 233 | 70 (30.0%) | 87 (37.3%) | 158 (67.8%) **above** | 49 (21.0%) |
| multilingual | mixed | 123 | 27 (22.0%) | 42 (34.1%) | 58 (47.2%) | 10 (8.1%) |
| multilingual | zh | 122 | 40 (32.8%) | 62 (50.8%) | 95 (77.9%) **above** | 24 (19.7%) |
| scope isolation | all | 481 | 148 (30.8%) | 196 (40.7%) | 300 (62.4%) **above** | 109 (22.7%) |
| scope isolation | en | 193 | 57 (29.5%) | 69 (35.8%) | 132 (68.4%) **above** | 49 (25.4%) |
| scope isolation | mixed | 155 | 45 (29.0%) | 65 (41.9%) | 77 (49.7%) | 19 (12.3%) |
| scope isolation | zh | 133 | 46 (34.6%) | 62 (46.6%) | 91 (68.4%) **above** | 41 (30.8%) |
| team coordination | all | 516 | 97 (18.8%) | 174 (33.7%) | 213 (41.3%) | 97 (18.8%) |
| team coordination | en | 225 | 60 (26.7%) | 97 (43.1%) | 126 (56.0%) **above** | 48 (21.3%) |
| team coordination | mixed | 150 | 17 (11.3%) | 37 (24.7%) | 49 (32.7%) | 17 (11.3%) |
| team coordination | zh | 141 | 20 (14.2%) | 40 (28.4%) | 38 (27.0%) | 32 (22.7%) |
| temporal reasoning | all | 504 | 32 (6.3%) | 32 (6.3%) | 32 (6.3%) | 0 (0.0%) |
| temporal reasoning | en | 201 | 12 (6.0%) | 12 (6.0%) | 12 (6.0%) | 0 (0.0%) |
| temporal reasoning | mixed | 156 | 10 (6.4%) | 10 (6.4%) | 10 (6.4%) | 0 (0.0%) |
| temporal reasoning | zh | 147 | 10 (6.8%) | 10 (6.8%) | 10 (6.8%) | 0 (0.0%) |
| update and correction | all | 535 | 32 (6.0%) | 32 (6.0%) | 32 (6.0%) | 0 (0.0%) |
| update and correction | en | 223 | 16 (7.2%) | 16 (7.2%) | 16 (7.2%) | 0 (0.0%) |
| update and correction | mixed | 169 | 9 (5.3%) | 9 (5.3%) | 9 (5.3%) | 0 (0.0%) |
| update and correction | zh | 143 | 7 (4.9%) | 7 (4.9%) | 7 (4.9%) | 0 (0.0%) |

## Candidate B, independent handoff context

Master seeds 23100–23119. Purpose `diagnostic-final`.
Generator snapshot `f2b6033ed784ff9e2224a5a01e3d7c091080f0192e8eed53cff34cfe3d1dd492`.
Population digest `dbc4cb300ebae9ed2fc236000e635f5978cedaa4882ac95910322aa7ca46d613`.
Raw score record `.dev/wip/s16c1r1/bound-matched.json` SHA-256 `e7438e571882ba13de0bf7d546e7c35fc7cd5dcd6fb55838cafa4f344c2c1d40`.

| Category | Language | n | First match | Latest match | Longest match | Fixed guess |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| absence and abstention | all | 493 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | en | 193 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | mixed | 147 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | zh | 153 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| cold start orientation | all | 536 | 46 (8.6%) | 46 (8.6%) | 46 (8.6%) | 0 (0.0%) |
| cold start orientation | en | 232 | 16 (6.9%) | 16 (6.9%) | 16 (6.9%) | 0 (0.0%) |
| cold start orientation | mixed | 141 | 17 (12.1%) | 17 (12.1%) | 17 (12.1%) | 0 (0.0%) |
| cold start orientation | zh | 163 | 13 (8.0%) | 13 (8.0%) | 13 (8.0%) | 0 (0.0%) |
| continuation | all | 499 | 42 (8.4%) | 42 (8.4%) | 42 (8.4%) | 0 (0.0%) |
| continuation | en | 202 | 16 (7.9%) | 16 (7.9%) | 16 (7.9%) | 0 (0.0%) |
| continuation | mixed | 134 | 12 (9.0%) | 12 (9.0%) | 12 (9.0%) | 0 (0.0%) |
| continuation | zh | 163 | 14 (8.6%) | 14 (8.6%) | 14 (8.6%) | 0 (0.0%) |
| multilingual | all | 519 | 129 (24.9%) | 228 (43.9%) | 222 (42.8%) | 83 (16.0%) |
| multilingual | en | 210 | 55 (26.2%) | 95 (45.2%) | 97 (46.2%) | 40 (19.0%) |
| multilingual | mixed | 155 | 32 (20.6%) | 57 (36.8%) | 51 (32.9%) | 16 (10.3%) |
| multilingual | zh | 154 | 42 (27.3%) | 76 (49.4%) | 74 (48.1%) | 27 (17.5%) |
| scope isolation | all | 493 | 140 (28.4%) | 202 (41.0%) | 213 (43.2%) | 77 (15.6%) |
| scope isolation | en | 200 | 59 (29.5%) | 91 (45.5%) | 84 (42.0%) | 35 (17.5%) |
| scope isolation | mixed | 145 | 31 (21.4%) | 41 (28.3%) | 49 (33.8%) | 17 (11.7%) |
| scope isolation | zh | 148 | 50 (33.8%) | 70 (47.3%) | 80 (54.1%) | 25 (16.9%) |
| team coordination | all | 478 | 95 (19.9%) | 192 (40.2%) | 131 (27.4%) | 102 (21.3%) |
| team coordination | en | 209 | 50 (23.9%) | 97 (46.4%) | 74 (35.4%) | 44 (21.1%) |
| team coordination | mixed | 131 | 22 (16.8%) | 40 (30.5%) | 30 (22.9%) | 20 (15.3%) |
| team coordination | zh | 138 | 23 (16.7%) | 55 (39.9%) | 27 (19.6%) | 38 (27.5%) |
| temporal reasoning | all | 526 | 28 (5.3%) | 28 (5.3%) | 28 (5.3%) | 0 (0.0%) |
| temporal reasoning | en | 203 | 9 (4.4%) | 9 (4.4%) | 9 (4.4%) | 0 (0.0%) |
| temporal reasoning | mixed | 160 | 9 (5.6%) | 9 (5.6%) | 9 (5.6%) | 0 (0.0%) |
| temporal reasoning | zh | 163 | 10 (6.1%) | 10 (6.1%) | 10 (6.1%) | 0 (0.0%) |
| update and correction | all | 499 | 31 (6.2%) | 31 (6.2%) | 31 (6.2%) | 0 (0.0%) |
| update and correction | en | 216 | 14 (6.5%) | 14 (6.5%) | 14 (6.5%) | 0 (0.0%) |
| update and correction | mixed | 123 | 6 (4.9%) | 6 (4.9%) | 6 (4.9%) | 0 (0.0%) |
| update and correction | zh | 160 | 11 (6.9%) | 11 (6.9%) | 11 (6.9%) | 0 (0.0%) |

## Final f-plant/2, hard session separation and unique rename labels

Master seeds 24100–24119. Purpose `diagnostic-final-fresh`.
Generator snapshot `83d3393b55de94be8d8879180a51df649f181f4b2f23c87fa0166b98377a0690`.
Population digest `9d5419ca9a2f2cd6a162a46c61aeded90cf62048a7c2cf2b960b6be6ee86e211`.
Raw score record `.dev/wip/s16c1r1/bound-final.json` SHA-256 `6bd1d8fe377aaa3714a3491f0d2ce612bb3b51f0df330251c46049c9be477771`.

| Category | Language | n | First match | Latest match | Longest match | Fixed guess |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| absence and abstention | all | 498 | 1 (0.2%) | 1 (0.2%) | 1 (0.2%) | 0 (0.0%) |
| absence and abstention | en | 203 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | mixed | 140 | 1 (0.7%) | 1 (0.7%) | 1 (0.7%) | 0 (0.0%) |
| absence and abstention | zh | 155 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| cold start orientation | all | 483 | 44 (9.1%) | 44 (9.1%) | 44 (9.1%) | 0 (0.0%) |
| cold start orientation | en | 196 | 18 (9.2%) | 18 (9.2%) | 18 (9.2%) | 0 (0.0%) |
| cold start orientation | mixed | 139 | 13 (9.4%) | 13 (9.4%) | 13 (9.4%) | 0 (0.0%) |
| cold start orientation | zh | 148 | 13 (8.8%) | 13 (8.8%) | 13 (8.8%) | 0 (0.0%) |
| continuation | all | 509 | 43 (8.4%) | 43 (8.4%) | 43 (8.4%) | 0 (0.0%) |
| continuation | en | 220 | 19 (8.6%) | 19 (8.6%) | 19 (8.6%) | 0 (0.0%) |
| continuation | mixed | 160 | 9 (5.6%) | 9 (5.6%) | 9 (5.6%) | 0 (0.0%) |
| continuation | zh | 129 | 15 (11.6%) | 15 (11.6%) | 15 (11.6%) | 0 (0.0%) |
| multilingual | all | 488 | 117 (24.0%) | 200 (41.0%) | 215 (44.1%) | 101 (20.7%) |
| multilingual | en | 198 | 48 (24.2%) | 78 (39.4%) | 92 (46.5%) | 51 (25.8%) |
| multilingual | mixed | 153 | 30 (19.6%) | 51 (33.3%) | 55 (35.9%) | 17 (11.1%) |
| multilingual | zh | 137 | 39 (28.5%) | 71 (51.8%) | 68 (49.6%) | 33 (24.1%) |
| scope isolation | all | 507 | 132 (26.0%) | 223 (44.0%) | 211 (41.6%) | 112 (22.1%) |
| scope isolation | en | 221 | 50 (22.6%) | 96 (43.4%) | 85 (38.5%) | 45 (20.4%) |
| scope isolation | mixed | 136 | 32 (23.5%) | 56 (41.2%) | 55 (40.4%) | 23 (16.9%) |
| scope isolation | zh | 150 | 50 (33.3%) | 71 (47.3%) | 71 (47.3%) | 44 (29.3%) |
| team coordination | all | 505 | 96 (19.0%) | 187 (37.0%) | 128 (25.3%) | 91 (18.0%) |
| team coordination | en | 200 | 54 (27.0%) | 86 (43.0%) | 69 (34.5%) | 41 (20.5%) |
| team coordination | mixed | 153 | 24 (15.7%) | 52 (34.0%) | 36 (23.5%) | 20 (13.1%) |
| team coordination | zh | 152 | 18 (11.8%) | 49 (32.2%) | 23 (15.1%) | 30 (19.7%) |
| temporal reasoning | all | 519 | 28 (5.4%) | 28 (5.4%) | 28 (5.4%) | 0 (0.0%) |
| temporal reasoning | en | 211 | 10 (4.7%) | 10 (4.7%) | 10 (4.7%) | 0 (0.0%) |
| temporal reasoning | mixed | 164 | 7 (4.3%) | 7 (4.3%) | 7 (4.3%) | 0 (0.0%) |
| temporal reasoning | zh | 144 | 11 (7.6%) | 11 (7.6%) | 11 (7.6%) | 0 (0.0%) |
| update and correction | all | 505 | 29 (5.7%) | 29 (5.7%) | 29 (5.7%) | 0 (0.0%) |
| update and correction | en | 207 | 12 (5.8%) | 12 (5.8%) | 12 (5.8%) | 0 (0.0%) |
| update and correction | mixed | 143 | 7 (4.9%) | 7 (4.9%) | 7 (4.9%) | 0 (0.0%) |
| update and correction | zh | 155 | 10 (6.5%) | 10 (6.5%) | 10 (6.5%) | 0 (0.0%) |

