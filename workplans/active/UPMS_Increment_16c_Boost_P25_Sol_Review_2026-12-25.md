# P25 merged review · 25 December 2026 · SSDP 7.2.1

**NO-PASS overall.** GPT-6.2 Sol reviewing Claude's P25 on the supplied 29-piece export. D4 implementation review only. The parent still holds an unwrapped key after 60 seconds.

## Findings

**F-B17-01 · Must be repaired before use · Parent key outlives the child deadline.** D4 §§9.6, 15, Amendment 4, S-7 and ENC-1. In a reviewed fixture I delayed the store's read by 62 s after unwrap, with the stock 60 s lease and 5 s margin. At the end of that delay the frame scan still found the key in both deferred_language.py:143–151 and lexical.payload. The attempt then deferred. A shorter 3 s stall with 2 s child budget showed the same separation. The check after I/O prevents late use but leaves a live key during the stall. The normal path starts the armed child before unwrap and releases the request bytes before waiting for the answer. Its timer cannot end the parent's file read, decoding or pipe write. A barrier between the snapshot check and identification can also clear while the identifier retains plaintext. Publication revalidation only prevents a stale write. I did not observe a leaked answer or establish that the text-only child receives a worker key. Put the read, unwrap and identification in one supervised, barrier-registered attempt with confirmed drop or exit and an absolute expiry. Remove the parent text callback, JSON input copy and frame-lifetime workaround from this path. Test a blocked read and a restriction during identification.

**F-B17-02 · Must be repaired before use · A waiting barrier loses priority.** At capture.py:864–872 the clock starts before the first commit attempt. Hold the commit lock for 61 s, queue a capture, then a barrier, then release. Even with zero rollbacks, capture.py:806 disables all yield points. The barrier can wait for the entire write. Several captures can age together. Even before expiry, committer.py:170–178 leaves small batches and the last two batches uninterrupted. D4 §16 puts barriers first. The expired capture's unconditional override needs an owner decision if retained. Remove the firm-time bypass and hand the next commit turn to waiting barriers. Stage expensive work outside that turn while preserving §5.1 and §12.5. No arrival tickets are needed. FairLock orders those already queued for logged work only. The shared commit RLock has no fairness guarantee, so repeated bypass remains possible. I found no requirement for dispatch FIFO. Queue delay can miss the I-5 acknowledgement target without consuming the Amendment 4 postcommit fence interval. No measured two-second bound here.

**F-B17-03 · README limit · An old note can take many successive turns.** In a two-note database fixture I injected a timeout after opening the older note on each step. The first three selections were its spans [0,1,2], [1,2], [2]. Only the fourth selected and completed the younger note. At deferred_language.py:75–89, 246–265 only the first span backs off after an opened failure. A note with many spans can take a lease per span. When earlier retries mature before this pass ends, the oldest revision wins again. A permanent key refusal also retries hourly indefinitely and never counts as stopped. The status counts outstanding work, with no cause for that wait. I found no unconditional completion guarantee or proof of permanent starvation from one finite failure sequence. Rotate revisions after a failed step, retain per-span retry times and expose the last failure class. Delete the claim of isolation under every outage. A one-span injected key failure did back off and let the younger note finish.

**F-B17-04 · README limit · The backup binding boundary remains.** F-B14-06 received documentation only. I-49 assumes no earlier instance exists. A previously recorded refusal under the old digest can still conflict on verbatim retry. State that older receipts are unsupported and require a fresh installation unless the owner authorizes versioned comparison. Remove the unsupported assertion about installations. No live predecessor or migration tested.

**F-B17-05 · Wish · Make the tests distinguish delay from priority.** The endless-barrier test holds a counter and shortens the timer. It observes capture completion without a queued barrier. The lock test sleeps before checking five waiters. The overlapping test iterates returned replies without requiring every thread to have answered, and can retry a deadline failure. Replace the sleep with an enqueue signal, assert all replies and original deadlines, and add the aged-first-attempt and multi-span cases. Drop the redundant reply timestamp collection if it stays unused.

## Answers and earlier findings

1. **NO-PASS.** F-B14-01 repaired for standing tags and session grants, including fresh IDs. Stored repeats reuse the cutoff. Traced scope revisions, correction including language, redaction and confirmed deletion to fences and waits. Obsolete targets or previews can conflict. Permissions do not withdraw release rights. Suppression has a proactive position cutoff. In merged committer.py:441–484 the per-connection marks run before commit, persist boot/time by scope and epoch, publish after success and clear in finally. Ending rights update all overlapping barriers. release.py:664–737 uses one original budget for senders and registered workers, including restart reconstruction. The last look can add response time. Deferred work in F-B17-01 escapes this accounting. F-B14-02 and -03 remain partial, -04 fixes the eleven-failure stop, contained-scope selection and ordinary-lane competition subject to F-B17-03. F-B14-05 is repaired by the first E1 enqueue transaction and live counts. Retry is home-scope wide. F-B14-06 remains conditional.
2. **NO-PASS.** F-B17-02. The claimed single exception extends to captures that never yielded.
3. **NO-PASS.** F-B17-03. Proven payload damage gets a visible stop. Persistent other failures can remain waiting forever. A reserved lane is not fairness between notes.
4. **NO-PASS.** F-B17-01. A launch and answer test misses the stalled parent.
5. **PASS for the exercised assertions.** F-B17-05 limits the inference. Both selected mutants failed where expected. The sender and worker saw success for the mutated repeated tag. The retained-text change exposed raw bytes at answer wait. Neither checks a stalled parent read.

## Evidence and limits

Read P25.diff, the P25 report and P20 review, merged paths and tests below, plus release, lifecycle, deletion, lexical, object storage, key lease and replica paths. Checked D-209 and owner-bound amendments 1–6 and 8 against the named file hashes. Read selectively across D4 §§5.1, 6.2, 8.2–8.3, 9.6, 12.5, 13.1–13.2, 15–16 and evidence T02, X15, I-5, S-7, ENC-1 and sweep coverage. Repository guidance used within the brief's access exclusions.

All ten p25 tests passed after shorter fixture paths and normalized model paths fixed setup errors. Also passed the retained-frame and stalled-child controls, 25 identifier tests and seven deadline/overlap tests. One database connection ResourceWarning. TCP fixtures, nice 19, at most two concurrent. No selected socket case left unrun. No full suite, production target, full-window capacity, arbitrary scheduling or large-host latency qualification.

Three source variants examined, the merged control and two independent single-edit descendants from review_mutants.py, p25_standing_tag_confirmed_at_once and p25_text_kept_until_the_answer. Twelve other P25 mutants unrun. Four additional fixture probes used unchanged product source. All material results from my tools are included above. No agents. I produced, ran and reviewed software fixture outcomes only. Null envelope for realized scientific results, owner data, production qualification and gate evidence is empty. No model or parameter selection.

Searched the P20 objections, semantic history, D1 F-46.3 and its ratified reading for concealed waiting losses, stale releases and starvation. Authorized per-scope totals settle listing, while progress remains conditional. Owner stop counts cannot establish search coverage. I could not reach the full accepted D2 1.18 text or its complete objections here. No new D1 or D2 contradiction identified. F-B14-07 remains upstream. Keep the canonical span metadata under §5.1.

## SHA-256 · reviewed inputs

The export differs from the author snapshot. The first three entries identify the patch and records. The rest bind the merged files touched by the patch.

```text
a5f59d0ba474dc728caa47dc71546eb5b530eae5e8ae017eb9d7674519908b6e  P25.diff
3863809b089fd5eff114d03bccff2ce92b6ca970de0ff4062e1bf63ce0563b46  workplans/active/UPMS_Increment_16c_Boost_P25_Report_2026-12-25.md
8f5d73a77427873233c70213b159c2cc03a47010f38000a73c803f858e04ac78  workplans/active/UPMS_Increment_16c_Boost_P20_Sol_Review_2026-12-25.md
33392a4b7b0d00d25f6104e26a2311fd78f64d6a85d31907ba9de5d8bfbb56de  src/upms/capture.py
b8a6a59f39dcca6b740f8ab38b2a28aeb5e553ded61ab21673d653325b5a427c  src/upms/committer.py
bdc0bf5ed3fcaf83d2e605bbe22b233395221db4e1843ef07decf0e23eeb9990  src/upms/daemon.py
9b6628bdcc032d087bf9b209dcde216b2864208120a68995ae0ca34ea4292ca0  src/upms/deferred_language.py
0f90116d6ce4a671abf6896bcb65c3da230367d0fd714561fe00de6b00604a75  src/upms/index_jobs.py
e920a159cf3db3f8203e481a557730127706a6de840c88bcc0d85bc87cff5f9c  src/upms/lang.py
80e297263e64d032461f5cbc0386e8e582da4fbbe7382706152a1154e0615861  src/upms/language_worker.py
6f6420a46221124ff76d92e1f95e307f92e311d64dca50fe82438a91290822b4  src/upms/logged.py
eacfb4d035e3a31a3a6be8375aabb3dd08088b36b0ad5d4c6e78f9b4d6a1246f  src/upms/README.md
d9d387ad72c80a50e5dc43a604178865ca293c3ee1f43c000165d3533e98f62c  src/upms/resources.py
42a067427ee52c2f6e9b12b7e570b4fccea7cc6f1e3ba89c48dfafe81c0eb8f8  src/upms/scope_controls.py
8edea35cb46529244426b120053a3edd9881e7191bfc0929c5aab39bdbc02857  tests/README.md
f0259b9954d6228f4dcdd9f66883569f60e5627793bfefc7f3c720c051339417  tests/review_mutants.py
0f624e941bfcf026a778af2182effac2be73e983561596df199ba3e5b652bd94  tests/test_archive_ops.py
636cea3ab3717836d540973323242db7686f6ac11e01f0ccf01c04c567af68c7  tests/test_contained_restore_db.py
5c8a3e5ed940e9bbb402ab7d4923ef5855a51f0c09e90ad624db7c8f99d634ac  tests/test_deletion.py
789207be5255d8344da04b22e4f035ecdc133f526838527a7fbca2b481c90190  tests/test_increment16b.py
01a6400c9bc17cd40d6065f8f789cbef5eef02e71cae5a3d3c5daaa6c8bad7ef  tests/test_increment16c6b_db.py
201251cae0f634f8010baaedbefa3122fc5b27a25d2e699e8be8254ccd2637db  tests/test_increment16c8b_db.py
898b17b085b2a4d422aa4daf36fa7ba6991f860454ffe6102938dce335a87248  tests/test_language_worker.py
d0b3cdcc595dfcc9cd774d4548bd547c58f4d4b4b2df3188f99e5c43cae0ac86  tests/test_large_capture_db.py
028a6defa1068522a6ff20dcb133bb2c5327019e0307c38b5a9806d7dcfbac93  tests/test_worker_leases_db.py
```
