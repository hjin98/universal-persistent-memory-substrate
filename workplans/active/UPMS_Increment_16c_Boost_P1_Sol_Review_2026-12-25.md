# P1 language identification · Sol review · 25 December 2026

**NO-PASS overall. Q1 NO-PASS · Q2 NO-PASS · Q3 NO-PASS · Q4 NO-PASS · Q5 NO-PASS.** SSDP 7.2.1, D4 implementation review of Claude's merged export. No acceptance decision.

## Serious challenges and shortest repairs

**F-B6-01 · Q1, Q4 · Decrypted text can be used after expiry.** In deferred_language.py:178 the remaining lease is sampled before slicing and decoding. language_worker.py:47–85 encodes before starting its clock and gives subprocess.run a relative timeout that starts communication after process creation. With a 0.5 s budget and 0.6 s injected before real spawn, a real child received the note and returned English after 0.71 s. The final lease.use can prevent publication, too late to prevent processing (§9.6, R-14, §15). A stalled parent also stops enforcing the timeout. Pass one absolute deadline from unwrap, refuse expired work before spawning or feeding it, arm an independent expiry kill before input, and check again on receipt. Preserve the publication fence.

**F-B6-02 · Q4 · Deferred revisions can retry forever.** _spans selects every due span of one revision. Each gets a fresh interpreter under the same lease, with all outputs discarded on failure. Even a tiny alternating-script note captured under containment can require hundreds of launches. Twelve separate short calls took 3.35 s here. At that rate 300 need about 84 s, then the next attempt starts at span zero. This is a projection. Early mixed exit helps only within a span. Batch distinct spans in a lease-bounded child and commit bounded progress with per-span generation checks, fresh manifests and fresh leases (§8.3, §16, BK-3). Never pass the rest of a revision as one mixed answer.

**F-B6-03 · Q3 · A restriction can wait behind the entire capture.** A delete arriving just after COPY starts waits on committer.py:551 and the tenant row. The author's 27 s for 182,909 rows suffices to miss §13.2's 2 s acknowledgement target before release.wait_for_senders even starts its clock. The 1 s is a send owner's output timeout (X15, C-13.2-11). Ping and disk status bypass the contested write. No false acknowledgement demonstrated. Give barriers priority and bound total foreground lock occupancy, including rollback, with margin for fencing and sending. Cancel and retry large work on contention. If a capture alone cannot fit, measure a safe span limit with concurrent barriers and route any narrower admission envelope to the owner. Splitting COPY inside the lock does nothing for the waiter. Test I-5 from request arrival.

COPY itself passes inspection for canonical.span. Same transaction, tenant, position, timestamp and fixed column order. Text adaptation retains rounded numeric confidence and NULLs. The live schema keeps checks, keys, GiST exclusion, foreign keys and defaults. No applicable row-security policy, rewrite rule or statement trigger found. Row triggers and constraints still apply. A bad row aborts the transaction. The database comparison passed. Keep a negative overlap and late-row rollback test under the product role.

**F-B6-04 · Q2 · Changed citations under the same processor identity.** Reverse-applying the language hunk and comparing with P1, `"the recovery log " * 118 + "bonjour mon ami"` (2,021 ASCII bytes) went from English through byte 2006 then und to one English span. With 117 repetitions the boundary moved from 1989 to 1997, separating “bonjour” from “mon” for §10.3 exact matching. Long alphabetic sentences prefer CR/LF then whitespace, absorbing following spaces. Unbroken words keep their coordinates but receive synthetic detector spaces. CJK and neutral runs bypass this rule. Equal adjacent tags may merge with changed confidence. No exhaustive short-input equivalence established.

§8.3 leaves detector choice open. I found no binding 2,000-character prohibition or mandatory embedding rebuild for this change alone. §§5.2, 9.1 and 14.6 require traceable outputs and exact review. capture.py:644 still says I-12 and lang.binding hashes only the library binary. An old restore approval still matches changed code. Version the wrapper and its parameters in both processing paths, manifest and reviewed binding. Require fresh approval, preserve old citations and test old/new boundaries including mixed runs across cuts.

**F-B6-05 · Q4 · A retry can reverse the first error.** Two occupied turns leave a third large capture waiting up to 600 s after its manifest and uncertain attempt commit. A timeout or child death after input also returns processing_deferred. §18 reserves that answer for saturated nonessential work with nothing started. §16 gives capture priority over indexing and embedding. A process-local semaphore above 64 KiB gives no priority or sweep reservation, and smaller jobs bypass it. I found no capture-specific 600 s deadline. A 10 MiB call can spend another 660 s identifying. Reserve capacity before admission, bound backlog and short-job concurrency, and specify a retryable capture failure with the D4 owner. Distinguish pre-admission transport failure from a first mutating result under §6.2. Record known failures and replay terminal results. The database test shows an error then success on the same ID, one event and multiple attempts. The final locked replay and duplicate checks protect committed captures. An unacknowledged caller must retain the input and retry with the same identity. Repeated deterministic timeouts can prevent storage indefinitely.

**F-B6-06 · Q5 · The tests miss these trajectories.** The serial oracle encodes the new split. The lease test stops one child with nine seconds left and permits 25 s elapsed. The turn test mocks the call. The dump test withholds input until protection is visible. Add old-rule differentials, delayed spawn, expired multi-span jobs, real barrier contention and concurrent identical retry during saturation. Separate execs, private pipes, closed unrelated descriptors, suppressed stderr, dump checks before read, parent-death signal plus parent check and timeout reaping passed focused checks or inspection. No cross-capture mixing, key delivery or logged payload observed. The child inherits service identity and import path, so separate pipes give no filesystem privilege separation. Pin imports and restrict worker access to model and runtime files. Parent-death coverage starts after protection. No proof of erasure, mid-start orphan freedom or production log isolation.

## Evidence and limits

Read P1.diff, the P1 report, changed implementation and tests, reference, process protection, restore binding, canonical migrations, commit/replay and release paths. Checked owner hashes for D4 0.85, evidence 1.89 and Amendments 1–6. Applied §§5–6, 8–9, 10.3, 13.2, 14.6, 15–16, 18, I-5, X15, ENC-1 and BK-3. Nine of twelve author digests match. Both READMEs and review_mutants.py differ.

I produced, ran and reviewed synthetic results and reviewed the author's timings. All material tool findings appear above or here. No agents. 22 distinct controls passed at nice 19, including 19 worker tests, stored spans, lost-child retry and the deferred lease test. Fixture setup initially failed on path length, database initialization and model path normalization. Reruns used a short working-directory alias for the daemon fixture and normalized paths. Two isolated exported p1_ mutants ran once each and failed their intended controls, p1_long_sentence_ignores_lines and p1_wait_outside_the_callers_time. No full campaign claim.

Null envelope limited to those fixtures, six old/new strings, one delayed launch and one delayed-encoding probe with a stubbed child call. Two detector generations from the same lineage, two negative mutants and two timing perturbations. The author selected four lengths on 13 reused text kinds, four row writers and two batching forms. No held-out quality inference. No full-size timing rerun, real off-site barrier, production data or live service. Unix sockets were available. I omitted both Processes tests because their fixture explicitly writes outside the allowed tree.

I searched active decisions, ledgers, reviews and semantic history for D1 F-46.3, SC-16C8C-01, D2 same-span retrieval, processor identity, language boundaries and capacity. D-209 resolves counting waiting spans. Amendment 6 records the mixed-script W-23 limitation. Neither resolves detector versioning. No new D1/D2 contradiction established. D2 1.18, core 6.34 full texts, external issues and other branches were beyond this export. Route the error contract and lease enforcement to D4 and sustained barrier capacity to D3 if the target cannot be met.

## Input SHA-256

Active texts by basename.

```text
d495195f823085f6f7d521a435e799f6378e31882c0c1cc27fdf9680675b91c9 P1.diff
25dc65a363663de883d949914ef6a73e8f86ebd82dab296b6461d6ed919099a2 UPMS_Increment_16c_Boost_P1_Report_2026-12-24.md
2d40d33e5c90ac642a89d9dec035f1c427a283f03a0f26d1085189d885635bed src/upms/lang.py
86b89629edb545c7b716f91cf3ab8860122b31fb96a14b3309e708eafac800a8 src/upms/language_worker.py
e9a560cc742f3cf11a65e5ba2f0c2f53bb933f9d4048685a5dfb4267a903120b src/upms/capture.py
007d68c081c0be650fc2fbefbdc00049afb8aaec72cd182be9c61d8395443300 src/upms/committer.py
d4be36f2e704347607f38b56b5f77487152bb7a932f91671ddf598b16616671d src/upms/deferred_language.py
5823cfd264ea9d65f55e64ebbbcf2614949d9c4234bd252d016dbecdb4845437 tests/test_language_worker.py
fd112ab4471143b9e79fccc80a828e63a1df7514bec889b821d95b1a6e8c7f6a tests/test_large_capture_db.py
4962ef6b652b58cc84b1e1d97e0631758108d2f674b495d08118dc6a6542317b tests/test_increment16c6b_db.py
407f8296f577440e2750ed13b30701a8e343b56902fe2a050d57274ba68e2180 tests/reference_language.py
e4677e2081d92f0e515a3b363d15c8e5a2beb44623b42204016a7fc8135bb2a5 tests/review_mutants.py
bfd8eda81f1c4aae4185b037c18520229f1c1115d3b4c13d168b316b2094c466 src/upms/README.md
36bac84a4b45f93fdc0b3a5448859a83a057afca1b2b597889cd5f4ae5d5ff46 tests/README.md
6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md
deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8 UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md
ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820 UPMS_D4_0_85_Amendment_1_2026-12-23.md
2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md
62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826 UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md
790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485 UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md
89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md
530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md
```
