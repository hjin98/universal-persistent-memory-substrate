# F-PLANT round-four development shortcut diagnostics

GPT-6.2 Sol (OpenAI) · SSDP 7.2.1 · D-208, evidence 1.79 §6.6.

One measured generator variant, `f-plant/4`, with `shortcuts/2`.
The batch used **2,000 development episodes**, **3,909 questions** and a **300-reference-token fixture budget**.
**2,612 of 3,909** questions had at least twice the budget in captures naming each of their subjects.
**40 of 40** distinct localized field phrases occurred with both verdicts.

- Phrase bank digest `10a45906c54b1d13da1ea7dd9a3a4dc5433d0838c862064ac3e360dc28ee42da`
- Tokenizer identity `o200k_base/tiktoken-0.14.0/446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`
- Prospective plan SHA-256 `3df7839b889c2df78b53eaf0363e0802ffb45ff05baff6b0ecb8dc4842e58454`
- Input digest `8a0ca67147c9853bd2fdfcf2ecc412afbed3c9266c820147b29b4fb1ff254974`
- Population digest `0edd1d98af707c2b2939c8cec3720e0ed73e06aac410a705fd6ba11f5b2c4faf`
- Raw result SHA-256 `09daefdb8dad11ddee6e837f634fac64072d70f2e0a63f7c2a26dfe8e2b67bd0`

The prospects were fixed before scoring. Each program shares one capture-text budget across a whole question.
A present part needs the correct value with a supporting capture. An absent part needs abstention.
A cell decides at 20 questions and blocks above 75%, compared as exact counts.
Only always-absent in the designated absence category is exempt.
The private plan and results retain seeds, per-question predictions, exclusions implied by the rules, and realized exposures.

| Shortcut | Deciding cells | Cells above ceiling that block | Largest deciding score |
| --- | ---: | ---: | ---: |
| name_lookup | 24 | 0 | 0.0% |
| latest_mention | 24 | 0 | 23.2% |
| longest_passage | 24 | 0 | 17.1% |
| nearest_value | 24 | 0 | 18.3% |
| fixed_guess | 24 | 0 | 0.0% |
| always_absent | 21 | 0 | 58.7% |

| Category | Language | Questions | First | Latest | Longest | Nearest | Fixed | Always absent |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| absence_and_abstention | en | 191 | 0 (0.0%) | 36 (18.8%) | 23 (12.0%) | 0 (0.0%) | 0 (0.0%) | 97 (50.8%) (exempt) |
| absence_and_abstention | mixed | 122 | 0 (0.0%) | 18 (14.8%) | 15 (12.3%) | 16 (13.1%) | 0 (0.0%) | 67 (54.9%) (exempt) |
| absence_and_abstention | zh | 129 | 0 (0.0%) | 26 (20.2%) | 18 (14.0%) | 23 (17.8%) | 0 (0.0%) | 57 (44.2%) (exempt) |
| cold_start_orientation | en | 212 | 0 (0.0%) | 4 (1.9%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 118 (55.7%) |
| cold_start_orientation | mixed | 141 | 0 (0.0%) | 4 (2.8%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 63 (44.7%) |
| cold_start_orientation | zh | 142 | 0 (0.0%) | 3 (2.1%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 69 (48.6%) |
| continuation | en | 189 | 0 (0.0%) | 1 (0.5%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 97 (51.3%) |
| continuation | mixed | 149 | 0 (0.0%) | 1 (0.7%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 77 (51.7%) |
| continuation | zh | 145 | 0 (0.0%) | 2 (1.4%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 78 (53.8%) |
| multilingual | en | 164 | 0 (0.0%) | 25 (15.2%) | 21 (12.8%) | 0 (0.0%) | 0 (0.0%) | 85 (51.8%) |
| multilingual | mixed | 152 | 0 (0.0%) | 29 (19.1%) | 26 (17.1%) | 26 (17.1%) | 0 (0.0%) | 69 (45.4%) |
| multilingual | zh | 166 | 0 (0.0%) | 37 (22.3%) | 11 (6.6%) | 17 (10.2%) | 0 (0.0%) | 84 (50.6%) |
| scope_isolation | en | 184 | 0 (0.0%) | 19 (10.3%) | 17 (9.2%) | 0 (0.0%) | 0 (0.0%) | 108 (58.7%) |
| scope_isolation | mixed | 150 | 0 (0.0%) | 10 (6.7%) | 15 (10.0%) | 15 (10.0%) | 0 (0.0%) | 82 (54.7%) |
| scope_isolation | zh | 156 | 0 (0.0%) | 30 (19.2%) | 24 (15.4%) | 22 (14.1%) | 0 (0.0%) | 73 (46.8%) |
| team_coordination | en | 180 | 0 (0.0%) | 25 (13.9%) | 22 (12.2%) | 0 (0.0%) | 0 (0.0%) | 94 (52.2%) |
| team_coordination | mixed | 151 | 0 (0.0%) | 35 (23.2%) | 16 (10.6%) | 26 (17.2%) | 0 (0.0%) | 76 (50.3%) |
| team_coordination | zh | 153 | 0 (0.0%) | 25 (16.3%) | 23 (15.0%) | 28 (18.3%) | 0 (0.0%) | 74 (48.4%) |
| temporal_reasoning | en | 217 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 104 (47.9%) |
| temporal_reasoning | mixed | 151 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 80 (53.0%) |
| temporal_reasoning | zh | 151 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 63 (41.7%) |
| update_and_correction | en | 204 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 107 (52.5%) |
| update_and_correction | mixed | 157 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 77 (49.0%) |
| update_and_correction | zh | 153 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 72 (47.1%) |

These measurements exercise six known shortcuts. Human phrase and answer-key audit, development power planning, real replay isolation, product, judge, and comparative and bench qualification remain outside this batch.

Earlier measured lineages and their scores are retained in the [round-one report](generator_diagnostics.md) and the [round-two report](generator_diagnostics_r2.md). Round three's comparative shortcuts are reported in the [README](README.md). The historical scorers used different criteria.
