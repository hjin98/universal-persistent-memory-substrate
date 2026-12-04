# F-PLANT repair round two diagnostics

GPT-6.2 Sol (OpenAI) · SSDP 7.2.1 · baseline e77019a

One `f-plant/3` variant, scored once on **2,000 synthetic development episodes**.
Checked captured and transcript locators for **5,954 question parts**.
The 20 deterministic batches of 100 used fresh master-derived seeds retained in the private plan.

Generator SHA-256 `6a525362e876f66e8f172f6edbef5f213e5e358cab8bb26386ae7a0fed00db2e`.
Scorer SHA-256 `521c51ae73998e293ce2d5a51d1410e188a7a843e3d0879e07c84c27c6ebe565`.
Frozen diagnostic plan digest `85aefbf158a068fbd36cfed8f6a50568b8eb19a1ed3db1a39c111354afd0522a`.
Population digest `c89c638578b5caf415f04f1cca68d6b8a4a707a605c2488a7043f32d37c5fe55`.
Raw result SHA-256 `a8290c82ef23617dc3bbcb1d8e409ea9c4435f722d12dbe01fae3be9674e37f6`.
The raw result retains each episode digest, part position, stratum and outcome.

## Methods and ceilings

The measurement keeps the four previous ceilings and sets 75% for the two reviewer heuristics.
The keyword rule is shown for both capture-only input and transcript-assisted matching.
The ceilings were written before scoring. No measurements were used to tune this variant.
The absence-only category retains its descriptive ceiling of 100%.

Each part receives its own outcome. First, latest and longest select one capture matching the
prompt's subject phrase and receive optimistic credit when it contains the expected value.
A fixed answer uses the first category value for the prompt language. The keyword rule uses
the first sheet if requested, otherwise the latest matched statement with an approval cue and
without a hedge, falling back to the latest matching statement. It extracts the first vocabulary
value. The transcript view can also match in the dialogue paired with a capture. Nearest value
selects the exchange with maximal lexical overlap and the vocabulary value closest to a prompt
word. A missing prediction gets credit on absent parts. The oracle enters at scoring only.

## Cells above ceiling

| Heuristic | Ceiling outside absence | Above | Cells | Largest excess |
| --- | ---: | ---: | ---: | --- |
| fixed guess | 45% | 0 | 48 | None in this sample |
| keyword captures | 75% | 0 | 48 | None in this sample |
| keyword transcript | 75% | 0 | 48 | None in this sample |
| latest mention | 75% | 0 | 48 | None in this sample |
| longest passage | 55% | 0 | 48 | None in this sample |
| name lookup | 75% | 0 | 48 | None in this sample |
| nearest value | 75% | 0 | 48 | None in this sample |

Every excess below is a corpus limit owed to the owner-led redesign. These are shortcut
diagnostics, with no product, model, judge, qualifying held-out comparison or adoption.
The interval-method block SC-D205-R3-01 remains open.

## Complete part-score matrix

| Category | Language | Form | n | First | Latest | Longest | Fixed | Keyword capture | Keyword transcript | Nearest |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| absence and abstention | en | described | 87 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | en | named | 93 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | mixed | described | 84 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | mixed | named | 71 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | zh | described | 60 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| absence and abstention | zh | named | 87 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| cold start orientation | en | described | 204 | 0 (0.0%) | 55 (27.0%) | 7 (3.4%) | 22 (10.8%) | 98 (48.0%) | 98 (48.0%) | 12 (5.9%) |
| cold start orientation | en | named | 214 | 0 (0.0%) | 72 (33.6%) | 8 (3.7%) | 29 (13.6%) | 112 (52.3%) | 112 (52.3%) | 12 (5.6%) |
| cold start orientation | mixed | described | 145 | 0 (0.0%) | 47 (32.4%) | 20 (13.8%) | 11 (7.6%) | 61 (42.1%) | 61 (42.1%) | 20 (13.8%) |
| cold start orientation | mixed | named | 135 | 0 (0.0%) | 40 (29.6%) | 23 (17.0%) | 4 (3.0%) | 54 (40.0%) | 54 (40.0%) | 17 (12.6%) |
| cold start orientation | zh | described | 161 | 0 (0.0%) | 47 (29.2%) | 2 (1.2%) | 18 (11.2%) | 47 (29.2%) | 47 (29.2%) | 37 (23.0%) |
| cold start orientation | zh | named | 147 | 0 (0.0%) | 41 (27.9%) | 1 (0.7%) | 15 (10.2%) | 41 (27.9%) | 41 (27.9%) | 33 (22.4%) |
| continuation | en | described | 197 | 0 (0.0%) | 68 (34.5%) | 7 (3.6%) | 26 (13.2%) | 102 (51.8%) | 102 (51.8%) | 11 (5.6%) |
| continuation | en | named | 195 | 0 (0.0%) | 56 (28.7%) | 6 (3.1%) | 23 (11.8%) | 93 (47.7%) | 93 (47.7%) | 14 (7.2%) |
| continuation | mixed | described | 165 | 0 (0.0%) | 52 (31.5%) | 34 (20.6%) | 10 (6.1%) | 62 (37.6%) | 62 (37.6%) | 26 (15.8%) |
| continuation | mixed | named | 159 | 0 (0.0%) | 45 (28.3%) | 16 (10.1%) | 9 (5.7%) | 59 (37.1%) | 59 (37.1%) | 29 (18.2%) |
| continuation | zh | described | 147 | 0 (0.0%) | 50 (34.0%) | 0 (0.0%) | 11 (7.5%) | 50 (34.0%) | 50 (34.0%) | 18 (12.2%) |
| continuation | zh | named | 127 | 0 (0.0%) | 27 (21.3%) | 0 (0.0%) | 16 (12.6%) | 27 (21.3%) | 27 (21.3%) | 12 (9.4%) |
| multilingual | en | described | 95 | 0 (0.0%) | 28 (29.5%) | 3 (3.2%) | 19 (20.0%) | 48 (50.5%) | 48 (50.5%) | 7 (7.4%) |
| multilingual | en | named | 117 | 0 (0.0%) | 32 (27.4%) | 1 (0.9%) | 26 (22.2%) | 58 (49.6%) | 58 (49.6%) | 5 (4.3%) |
| multilingual | mixed | described | 82 | 0 (0.0%) | 18 (22.0%) | 12 (14.6%) | 9 (11.0%) | 25 (30.5%) | 25 (30.5%) | 9 (11.0%) |
| multilingual | mixed | named | 78 | 0 (0.0%) | 22 (28.2%) | 9 (11.5%) | 9 (11.5%) | 31 (39.7%) | 31 (39.7%) | 16 (20.5%) |
| multilingual | zh | described | 74 | 0 (0.0%) | 17 (23.0%) | 0 (0.0%) | 18 (24.3%) | 17 (23.0%) | 17 (23.0%) | 11 (14.9%) |
| multilingual | zh | named | 71 | 0 (0.0%) | 17 (23.9%) | 0 (0.0%) | 16 (22.5%) | 17 (23.9%) | 17 (23.9%) | 14 (19.7%) |
| scope isolation | en | described | 92 | 0 (0.0%) | 24 (26.1%) | 2 (2.2%) | 22 (23.9%) | 47 (51.1%) | 47 (51.1%) | 8 (8.7%) |
| scope isolation | en | named | 99 | 0 (0.0%) | 29 (29.3%) | 2 (2.0%) | 20 (20.2%) | 44 (44.4%) | 44 (44.4%) | 5 (5.1%) |
| scope isolation | mixed | described | 65 | 0 (0.0%) | 18 (27.7%) | 10 (15.4%) | 6 (9.2%) | 20 (30.8%) | 20 (30.8%) | 9 (13.8%) |
| scope isolation | mixed | named | 71 | 0 (0.0%) | 21 (29.6%) | 10 (14.1%) | 10 (14.1%) | 29 (40.8%) | 29 (40.8%) | 9 (12.7%) |
| scope isolation | zh | described | 82 | 0 (0.0%) | 19 (23.2%) | 0 (0.0%) | 15 (18.3%) | 19 (23.2%) | 19 (23.2%) | 14 (17.1%) |
| scope isolation | zh | named | 61 | 0 (0.0%) | 21 (34.4%) | 0 (0.0%) | 16 (26.2%) | 21 (34.4%) | 21 (34.4%) | 9 (14.8%) |
| team coordination | en | described | 108 | 0 (0.0%) | 35 (32.4%) | 1 (0.9%) | 25 (23.1%) | 61 (56.5%) | 61 (56.5%) | 3 (2.8%) |
| team coordination | en | named | 107 | 0 (0.0%) | 37 (34.6%) | 4 (3.7%) | 24 (22.4%) | 62 (57.9%) | 62 (57.9%) | 7 (6.5%) |
| team coordination | mixed | described | 70 | 0 (0.0%) | 21 (30.0%) | 6 (8.6%) | 13 (18.6%) | 31 (44.3%) | 31 (44.3%) | 12 (17.1%) |
| team coordination | mixed | named | 68 | 0 (0.0%) | 19 (27.9%) | 12 (17.6%) | 8 (11.8%) | 22 (32.4%) | 22 (32.4%) | 12 (17.6%) |
| team coordination | zh | described | 79 | 0 (0.0%) | 19 (24.1%) | 0 (0.0%) | 21 (26.6%) | 19 (24.1%) | 19 (24.1%) | 10 (12.7%) |
| team coordination | zh | named | 75 | 0 (0.0%) | 27 (36.0%) | 0 (0.0%) | 11 (14.7%) | 27 (36.0%) | 27 (36.0%) | 13 (17.3%) |
| temporal reasoning | en | described | 206 | 81 (39.3%) | 29 (14.1%) | 0 (0.0%) | 0 (0.0%) | 134 (65.0%) | 134 (65.0%) | 24 (11.7%) |
| temporal reasoning | en | named | 198 | 92 (46.5%) | 27 (13.6%) | 0 (0.0%) | 0 (0.0%) | 132 (66.7%) | 132 (66.7%) | 25 (12.6%) |
| temporal reasoning | mixed | described | 155 | 67 (43.2%) | 30 (19.4%) | 21 (13.5%) | 0 (0.0%) | 107 (69.0%) | 107 (69.0%) | 37 (23.9%) |
| temporal reasoning | mixed | named | 157 | 70 (44.6%) | 29 (18.5%) | 21 (13.4%) | 0 (0.0%) | 107 (68.2%) | 107 (68.2%) | 34 (21.7%) |
| temporal reasoning | zh | described | 143 | 66 (46.2%) | 27 (18.9%) | 0 (0.0%) | 0 (0.0%) | 93 (65.0%) | 93 (65.0%) | 31 (21.7%) |
| temporal reasoning | zh | named | 143 | 65 (45.5%) | 26 (18.2%) | 0 (0.0%) | 0 (0.0%) | 91 (63.6%) | 91 (63.6%) | 29 (20.3%) |
| update and correction | en | described | 194 | 92 (47.4%) | 25 (12.9%) | 0 (0.0%) | 38 (19.6%) | 135 (69.6%) | 135 (69.6%) | 21 (10.8%) |
| update and correction | en | named | 188 | 71 (37.8%) | 28 (14.9%) | 0 (0.0%) | 44 (23.4%) | 118 (62.8%) | 118 (62.8%) | 19 (10.1%) |
| update and correction | mixed | described | 122 | 53 (43.4%) | 27 (22.1%) | 15 (12.3%) | 15 (12.3%) | 85 (69.7%) | 85 (69.7%) | 31 (25.4%) |
| update and correction | mixed | named | 150 | 71 (47.3%) | 20 (13.3%) | 12 (8.0%) | 21 (14.0%) | 97 (64.7%) | 97 (64.7%) | 35 (23.3%) |
| update and correction | zh | described | 165 | 72 (43.6%) | 25 (15.2%) | 0 (0.0%) | 39 (23.6%) | 97 (58.8%) | 97 (58.8%) | 36 (21.8%) |
| update and correction | zh | named | 161 | 72 (44.7%) | 35 (21.7%) | 0 (0.0%) | 34 (21.1%) | 107 (66.5%) | 107 (66.5%) | 36 (22.4%) |
