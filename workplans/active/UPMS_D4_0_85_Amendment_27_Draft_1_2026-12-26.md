# D4 0.85 · Amendment 27, draft 1 · Long index work

26 December 2026 · SSDP 7.2.1 · Codex (GPT-6.2 Sol) · **Candidate, not in force.** Claude reviews. The owner decides.

Sealing alone fails. Stage a mixed part, remove its source, then promote it with a new attempt. A fresh key and matching bytes can still publish the removed text. F-B64-02 showed promotion after expiry in all three tiers. F-B64-01 separately found the time check before the last SQL work. Purge already commits one segment at a time. The whole purge has no one-minute limit.

## A. Publish finished sealed parts

**Old, core §14.2, Amendment 15 Text 1:** “Sealing, verification and committing an intermediate staging record renew nothing.”

**New:** Sealing, verification and committing an intermediate staging record renew nothing. A later index commit may publish the exact sealed bytes of finished parts under D4 §15 without using the keys, opened inputs or opened derivatives of their preparation. Every covered act still needs its own live check.

D4 alone cannot make this exception to the core’s submission rule.

**Old, D4 §15, Effects, Amendment 21 Text 2:** “A submission must pass the clock rule at admission and the removal rule at the controlling effect boundary.”

**New:** A covered submission must pass the clock rule at admission. Every effect must pass the removal rule at its controlling boundary.

**Add under Effects:**

> For rebuild, index-key rotation and purge rewrite, stage complete sealed index parts, with their summaries and statistics. Before admitting staging, check the attempt and every applicable input deadline. Bind the accepted bytes and coverage to the job, scope, tier, cut, key identities and versions, program and every input used, including fields, referents and rendering sources. Keep the binding under the committer’s control. Use identities, versions and sealed digests for comparisons. Any protected material used in a comparison keeps its own deadline.
>
> In the publishing transaction, order the decision against changes to those bindings and to authority. Prove that the exact bodies and their keys are present and authorized, the cut and program still apply, and every contributing input is unchanged and eligible for publication. Check record, revision, analysis generation, restrictions, processor eligibility and affected barrier epochs. Check the whole set, including both exact tiers on rotation. A comparison made in advance counts only if proved current at commit. A matching range, an old completion flag or authority for the last batch proves none of this. If proof fails or is unresolved, withhold the part and rebuild from authorized inputs. Omit it only where existing coverage rules allow. Prove the required population at the switch and publish coverage only for the proved set. Use the existing atomic catalog switch, key retirement and recovery rules. Reconcile an uncertain commit before retrying.
>
> A queued barrier takes priority. Never make enforcement or confirmation wait for rebuild completion. Keep the holder and send clearances. Purge may prepare a replacement in bounded work and publish it with the predecessor’s retirement. Authority to filter the old part for cleanup permits only eligible survivors in the replacement. Remove affected staging under the existing purge rules. Time alone proves no damage. Keep pending work, the 24-hour live-purge target and the missed-target report. Any protected registry or hub work at rotation has its own live checks. Leave rotation pending while any required work is unproved.

**Evidence 1.89 §4.5, T180 U3, Amendment 15 Text 4.** Old oracle sentence: “A new submission for publication of the expired output is refused.” Replace that sentence as shown in the full row below. Add U12 after U11 and append “Require evidence U12.” to core T180. These changes need exercise before use.

| Part | What is done | Required | Fault caught |
| --- | --- | --- | --- |
| U3 Renewal | While the inputs are live, separately verify, reseal and commit an intermediate staging record as renewal controls. Let the earlier input deadline pass before the new publication submission. Separately try verification or resealing after expiry wherever that act needs the expired material. Rebuild from reopened inputs, once with one input removed. Reopen a published record | Refuse a new publication submission that relies on expired material. Run U12 for publication of exact sealed index parts. Refuse any newly checked verification or resealing that needs an expired input. Sealing, verification or an intermediate commit supplies no new lifetime. The rebuilt output is published, nothing of the removed input is, and the record opens | A new key, seal or staging commit renews old work |
| U12 Sealed parts | For E1, E2 and A, run X27 rebuild, ENC-1(d) rotation and T155 purge where applicable. Pass 60 s after staging. Separately delete a contributor just before commit (a staged survivor in purge), withdraw eligibility, change a revision, program or key version, substitute sealed bytes, lose a wrap, and crash before and after the switch. Include an E2 referent, an A rendering source, a failure-only last batch and rotation’s first-finished tier | Unchanged parts publish atomically without reopening them. Inspect catalog and bodies as well as search. No invalid part or its coverage enters. Recovery keeps the proved outcome. Compare survivors to the reference. Observe barrier enforcement and outstanding purge separately. Keep U2 for any remaining covered admission | Stale parts promoted, false coverage, split rotation, early purge credit |

## Code and choices

- `worker.py:463–505,542–585` and `index_jobs.py:733–776,1284–1468,1533–1542`: bind all three sealed bodies and their dependencies at staging. Validate every promoted part on every path. Precompute readiness checks in time. Keep final comparison ordered with barriers. Put covered checks at commit admission (`committer.py:445–455,672–695`). Rotation still opens registry and hub fields in its switch. Measure those steps or design bounded preparation before claiming whole rotation fits.
- `purge.py:139–239,289–301`, `similarity.py:336–349`: keep per-segment replacement. An indivisible rewrite that cannot fit leaves purge pending. Measure the part and the switch.
- Publish each batch immediately with two generations serving. This needs dual-key routing, deduplication, statistics and coverage across both sets, and new retirement rules. It gives up the atomic switch. Extending the minute mostly changes deadline and watchdog paths. It extends use of opened material, still needs barrier ordering and gives no bound on completion under load.

## B. A single slow note · defer

The trace shows repeated E1 refusals, with E2 making progress. E1 reserves 15 seconds of its minute to finish. `worker.py:594–659,696–793` keeps an exact builder within one attempt and starts A with a whole split. `analyzer.py:53–67,151–265` has a cursor, but a run may still be indivisible. `e2.py:40–86` needs intact identifiers and declarations. `index.py:74–95,223–248` seals whole postings and assigns a span one owner. `similarity.py:110–124` needs the same chunks and renderings after resumption.

A later vote needs bounded reopening and preparation, a sealed plan or independently sealed blocks, and a join by reference or bounded fresh reads. Prove whole-span phrase positions, identifiers, statistics, pruning, and chunk and window equality across boundaries. Simply concatenating sealed postings cannot do this. A grants no authority to reopen unfinished work.

**Old-text check.** Each quote occurs once in its named place. Compared later overlays 16–23, 25 and 26 and their joint readings. Amendment 26’s verdict and Amendment 21’s removal rule still apply. D-223’s activation checks remain due.

## Inputs · SHA-256

Bare filenames are in `workplans/active/`.

```
f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b  UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md
bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6  UPMS_Architecture_Manual_Review_Candidate_6_34.md
86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4  UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md
6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md
deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md
62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826  UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md
8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5  UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md
2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410  UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md
044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382  UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md
ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc  UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md
17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71  UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md
dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519  UPMS_D4_0_85_Amendment_18_Draft_4_2026-12-26.md
b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e  UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md
0d460470827c7811c0cd9139deeee676985032ac8c8737f6da01a0f039832344  UPMS_D4_0_85_Amendment_20_Draft_5_2026-12-25.md
a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12  UPMS_D4_0_85_Amendment_21_Draft_5_2026-12-25.md
37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c  UPMS_D4_0_85_Amendment_22_Draft_14_2026-12-26.md
bb83a73d7756469e95fc93143a33586b63cf51f052798f596920acad67b5b763  UPMS_D4_0_85_Amendment_23_Draft_13_2026-12-26.md
8d11e529b7944ab7793083c206ce1d019172bbe2c379ffb2be060c07f85dcef6  UPMS_D4_0_85_Amendment_25_Draft_4_2026-12-26.md
c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311  UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md
6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7  UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md
f5bf5f3ba9a9fa8ef7f47e5b2c8a69be22318060e526935858a8b8fb465c48bf  UPMS_Owner_Ratification_D4_0_85_Amendment_11_2026-12-26.md
22ae1f01cd8c807343f83a50f43f7cb9c57bd4f70a8056ee20f60c32b548ffe6  UPMS_Owner_Ratification_D4_0_85_Amendment_18_2026-12-26.md
fa1ab75b5b43758120566ca069ae88d946568a1f86e44972dd4bd881c4863ac2  UPMS_Owner_Ratification_D4_0_85_Amendment_26_2026-12-26.md
c64c267771eaf7c3a1dcc8caecaa8c22604f0fa8c8908ff497609070c4ab7028  UPMS_Owner_Ratification_D4_0_85_Amendment_3_2026-12-23.md
81770dcdfa97b73fa9cfe505098bcb9844b67736e2f8c1e207fa3e0e83e3190d  UPMS_Owner_Ratification_D4_0_85_Amendments_14_15_16_17_19_20_2026-12-26.md
69ca872bb93b65488c452f2c60a753e581e7eb9e163a389ea253fc020791b215  UPMS_Owner_Ratification_D4_0_85_Amendments_21_22_23_25_2026-12-26.md
b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4  UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
56efa65fb2540eb7ca55ff15643b6c3660770bbcd6da80246745eccfb0a9c14b  UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md
d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d  UPMS_Retrieval_Method_D2_Candidate_1_18.md
9b414c694b0950e49bd1aa1e33a51497c52352e5ab5ee01209feac89ae245cfb  UPMS_Increment_16c_Boost_P55B_Test_Repairs_Sol_Review_2026-12-26.md
b6ecaa162354f6d2ab9c76f80cba2a6a47f111631549cf98b67fe6a14d2723c8  scratch/two-large-files.txt
31bfbcb2a0f4812d690137bcee8431d497659fd1207b822f0f619082500d4605  src/upms/index_jobs.py
3fdc734e84921766568fe7cfe40a4834b4cea769e93cfbb2fa9c5b7abcda6cc7  src/upms/worker.py
b79926937b3bbd6db6ec20a0688788103880ea48bcfc92d65b7be81142d31d3c  src/upms/index.py
a371e63c798448b0229b17657376d3082ce26f9ec41b0f6185a726fa3a8dd8cd  src/upms/e2.py
486adf649a2ab87400be73328fa65cde1ef99b51f5e4f1618b8bf9d1c0ac5710  src/upms/similarity.py
e1bdfeba5290bcc505106a9ca4a4637ff104614a19d05bfdc75abd28a016e444  src/upms/purge.py
7f2419521a761801fa0a6dc88e6c2f8e89b88ac56bd2a2ead76332a81ce6de6e  src/upms/analyzer.py
d99204c8cfa7089ee034d43d4f19b43db03262782d94d4c3de3718f37355c854  src/upms/committer.py
61de1c17575f284c5f1b5a3b1a4027acde971ec17af1fd05e1438945101ddf0c  src/upms/coordination.py
29a3ca71353b5898736a9011577efdd296fab7feff4a2b49dfa612281b79cf21  src/upms/hub_storage.py
51918b8ad3d145475a0a7c0adbf856252d2b762989228008a4580a4def919651  src/upms/lexical.py
80395d9b41e1b17f58afb44294772bbd2bfe621b7372f677855001dfe53bfb04  src/upms/chunks.py
f62527970071ad050be556aa7a51b07b9924ff1f11102903431f8c56d42ea5d1  UPMS_Increment_16c_Acceptance_Map_W22_Revision_2_2026-12-25.md
26803c75f0101e20fc4bd34f3e840638ce8ae7705edb16a1e536493ed32d6eab  history/SEMANTIC_EVOLUTION.md
```

## For the owner

**A: Yes.** A big rebuild can take minutes with the same minute for each opened batch. Removals take effect at their barrier. You pay for sealed staging, repeated work after changes, and a wait for the whole switch. A single slow rewrite or rotation step can still stall.

**B: Defer.** A saved note that repeatedly runs out of time can stay unindexed. Search checks it from the note within its budget or reports the gap for readers allowed to know. It cannot infer absence from that gap.
