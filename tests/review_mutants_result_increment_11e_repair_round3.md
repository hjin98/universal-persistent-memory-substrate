# Increment 11e differential mutants

Source tree SHA-256 `2cb4d7f3d4a102ae5f1a7ff9d4ef6d4d6b46952d054d1f38e7001837809f3cce`.

Original focused test module SHA-256 `e7b04329d8abbb09d4b898e30df390d5089bc53b8936b082534c97d45ed0c942` and serial runner SHA-256 `c6d15748f26ff35c46b1301af69363d1193b5b73f3fe40882c9690b2cb5ce589`.

Repair test module SHA-256 `4ee952be5a3d02868def64cb62654d413d215b3584a22a793d95bfd894cbbb3b`.

Round-two test module SHA-256 `feec90d8003c8b09413f03f7b4b0a07122e1c8c274c2e6d45402559f63d85a8f`.

Round-three test module SHA-256 `12136a24c037cde0e932f02b32a9c2eba5d68a39c407e953892cdce49e9f4919`. 

Each case runs unchanged and again against one copied source edit. A kill requires a failure in the intended method. The report distinguishes assertions from missing-response errors observed at the test body's terminal stack frame. Fixture errors, skips and timeouts do not count. The fixture uses an isolated local PostgreSQL server and a 6 GB limit. The companion log is `.dev/wip/s11e/round3/final-mutants.log`.

| Mutant | Claim | Edit digest | Intended method | Control | Mutant result | Assessment |
| --- | --- | --- | --- | --- | --- | --- |
| `c11e_context_retrieval_absent` | CM-6 both context layers contain retrieval | `e17f43bb504d` | `test_CM6_T160_context_retrieval_and_overview_citations_at_both_layers` | passed | FAIL test_CM6_T160_context_retrieval_and_overview_citations_at_both_layers | killed |
| `c11e_context_wrong_share` | CM-6 and X21 use a 25/75 allocation | `24b565c899fb` | `test_CM6_hub_and_retrieval_use_their_content_shares` | passed | FAIL test_CM6_hub_and_retrieval_use_their_content_shares | killed |
| `c11e_r2_context_requires_span` | R2-02 context accepts hit records with no span | `23f9c0acf6f0` | `test_R2_02_spanless_coordination_hit_at_both_layers` | passed | FAIL test_R2_02_spanless_coordination_hit_at_both_layers | killed |
| `c11e_r2_context_charges_fixed_structure_to_retrieval` | R2-03 each context layer shares space after fixed structure | `9262e4c9b4e2` | `test_R2_03_first_page_releases_retrieval_at_both_layers` | failed | FAIL test_R2_03_first_page_releases_retrieval_at_both_layers, FAIL test_R2_03_first_page_releases_retrieval_at_both_layers | unscored control |
| `c11e_r3_checkpoint_after_hits` | F-11E-R3-01 checkpoint leads the first context page | `f29914a525f0` | `test_R3_01_default_context_checkpoint_and_bilingual_hits_to_last_page` | passed | FAIL test_R3_01_default_context_checkpoint_and_bilingual_hits_to_last_page, FAIL test_R3_01_default_context_checkpoint_and_bilingual_hits_to_last_page | killed |
| `c11e_r3_long_hit_dropped` | F-11E-R3-01 shorten a long hit to fit beside the checkpoint | `6dd9338fc2d0` | `test_R3_01_long_hit_is_shortened_on_the_checkpoint_page` | passed | FAIL test_R3_01_long_hit_is_shortened_on_the_checkpoint_page | killed |
