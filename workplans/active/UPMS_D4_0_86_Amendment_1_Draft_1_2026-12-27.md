# D4 0.86 and evidence 1.90 · Amendment 1, draft 1: three contradictions

27 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** An author cannot accept its own text. Codex reviews it, then the owner decides.

D-242 put D4 0.86 and evidence 1.90 in force with three known contradictions, C1 to C3 of the change map. This text settles them, and one leftover of the same kind (K14 of the map). For each point only one reading fits the other ratified sentences, so the owner has no choice between readings to make. There is no new rule and no new mechanism. The four points do not depend on each other.

| File changed by reading, not edited | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` | §18 (point 2) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` | §4.10: W-11, W-58, W-64 (points 1, 3, 4) |

Each old text stands exactly once in its file (checked by script). Only the texts under "Old" and "New" would bind.

## 1. W-11: which commit a refusal may make (C1)

**Place.** Evidence §4.10, W-11, trajectory cell.

Old:
> omit it and require refusal without commit (D4 names no code).

New:
> omit it and require refusal (D4 names no code) with no commit except the size-only entry where §13.1 requires one.

**Why.** Read literally, W-11 forbids the entry that D4 demands before the refusal goes out:

- D4 §13.1: "Every other reply needs a size-only entry with its `E_ref` before send, except as listed below." The list exempts many refusals to the direct owner, but not refusals to an agent session or a captured turn.
- D4 §6.2 already separates the two: "Staging and content-free attempt accounting may remain under their own rules."

The other way out, a refusal without an entry, would change §13.1 and reopen D-240. So W-11 means the call's own commit.

**Program.** No change. `daemon.py:2495–2499` refuses a missing number with `plan_invalid{reason: request_id}`. For an agent the refusal then commits a size-only entry (`daemon.py:1606–1632`, `release.py:569–592`).

**Tests.** No change. `test_p74.py:280` already asks for this: the stored results, events, controls and the recovery log stay as they were, and the number of commits grows only by the number of release and accounting rows.

## 2. §18: who must clear before a removal is confirmed (C2)

**Place.** D4 §18, row `barrier_deadline_failed`.

Old:
> Confirmation awaits proof that the affected earlier sends and index workers holding old keys have cleared (§13.2).

New:
> Confirmation awaits proof that the affected earlier sends and every holder of affected keys or content, workers included, have cleared (§13.2).

**Why.** The row summarizes §13.2 and points to it, but names only one kind of holder:

- D4 §13.2: "One deadline of 2 s, on a monotonic clock from the barrier commit, covers both waits: for the send owners and for the holders, workers included."
- D4 §13.2: "Register each holder before it can receive or open a covered key or protected content", and "This applies even without a lease."
- Core §9.4, as Amendment 21 changed it (D-232): "Confirm only when the applicable decision is durable and both holder clearance and send clearance are proved."

Amendment 28, point 7, which brought the row, wanted to explain and not to narrow: "The code and fields stay as they are".

**Program.** No change to the code. Beside the sends, it waits for index workers (`release.py:32–40, 827–838`) and for readers inside the service (`committer.py:462–481, 550–552`; `release.py:723, 753–763`), and gives the same code for each. The reply shows only the code, so no message changes. I did not check that every kind of holder is registered. That is W-90 R4, which stays open.

**Tests.** No change. W-90 R4, W-66 and T02 ask for this already. `test_lifecycle.py:767` holds only a reader, `test_worker_leases_db.py:408–447` only a worker.

## 3. W-58: the program it runs on (C3)

**Place.** Evidence §4.10, W-58, part "Search".

Old:
> **Search.** Run on the D-224 base with S and 4 only. Run W-56's mixed

New:
> **Search.** Run W-56's mixed

**Why.** The sentence comes from Amendment 13, when other texts still waited for a vote. It meant: Amendment 12 with Amendment 13's Texts S and 4, and nothing undecided. That program cannot pass the row today:

- The same part now asks for "the exact hint sentence of §9.1, in data and text". Its words on traditional Chinese came with Amendment 20.
- The part "Read faults" asks for `payload_unavailable{reason:key_deadline}`, which came with Amendment 15.
- Evidence 1.90 "is bound with D4 0.86", and by its §1 "Every contract case runs against a real `upmsd`". D-242 replaced the earlier base.

Every check of the row stays.

**Program.** No change. It has the hint (`search.py:3353–3354`).

**Tests.** No change. They already run on the merged program: `test_increment16c8a_db.py:731–939`, with the exact hint at 602–603, and `test_increment16c6b_db.py:112–235`, with the time check at 180.

## 4. W-64: a case that can no longer happen (K14)

**Place.** Evidence §4.10, W-64.

Old:
> With 8c alone require one checkpoint sentence in each form on each content page and no warning in a bare recovery reply. With the rule of core Amendment 1 question 5 in force, alone and with 8c, require the two sentences once per form

New:
> Under core Amendment 1 question 5, require the two sentences once per form

**Why.** 8c was the shorter warning of Amendment 12. Its record (D-224) says: "Vote 8c holds until core question 5 (D-223) takes effect with its texts; then that longer notice replaces it." Amendment 16 (D-228) supplied those texts. D4 §11.1 now says: "Every agent overview or context page, including a genuinely empty page, takes both sentences." A program cannot pass both cases.

The control for a bare recovery reply is not lost. The row still requires "no notice when only the envelope fits", and D4 §11.1 says that such an envelope carries none. The outside review named this replacement (`UPMS_D4_0_86_Evidence_1_90_Sol_Review_2026-12-27.md`, K14).

**Program.** No change: the notice has both sentences (`overview.py:46`).

**Tests.** No change. `test_hidden_changes.py:1635` checks the two sentences and, for the bare envelope, that neither stands there.

## Looked at and left as it is

- **K13, a sentence that stands twice** (evidence, below T180 and below W-90). The two do not conflict. Each keeps its own cases open, and without the second the parts of W-90 would lose that note.
- **Row 3 of `UPMS_Increment_16c_Ratified_Text_Gaps_2026-12-26.md`** (an unfinished fence against a failed read of the log). The gap was in the code. D4 §14.2 is clear: at the deadline "select `barrier_deadline_failed` without waiting for a recovery-log append or result read", and "Authorization and post-restore admission still come first." The merged program now looks for the fence in the main database when the log fails (`restore.py:1538–1541, 1613–1647`). If the entry of the old request cannot be read either, the right to the answer cannot be checked, and the log refusal stays (`restore.py:1640–1642`). That follows the order of §14.2.
- **Section 6 of the map.** No item there is a contradiction that a few words would settle.
- **New, not in the map: W-56** says "Run with Amendment 12 vote 2 declined and with it adopted." Vote 2 was adopted (D-224), so "declined" is a leftover like point 4. It is outside this task and not changed here.

## Limits

- By reading only. No test was run, and no code was changed.
- Codex has not reviewed this draft.
- A yes accepts no code and no test, and closes no evidence row.
- **Scientific record:** none material. No meaning of D1 and no method of D2 changes. No realized results were produced, run or reviewed.

**Code read.** The merged working tree of increment 16c on 27 December 2026, under `src/upms` and `tests`:

| File | SHA-256 |
| --- | --- |
| `daemon.py` | `e5fc93a4522e40027683f725f52b4247125e3b4d7719f66500a75a1311d4e08a` |
| `release.py` | `82c541190b98385a29418bf897d2edf4ec0bddf4f9444987782ad0ba08c7d659` |
| `committer.py` | `1850aa4590c318b146525c5cec5decef8cdbce72dab7f60800c524e34ecb9c9e` |
| `restore.py` | `f632b5baeb4c34c5a1be2c147e0753fe1f6d4c80fadfdbc0498706bc013533e5` |
| `search.py` | `c1795046a10efe79b467c5c05f4245015713eefef6d72780033d761842e11502` |
| `overview.py` | `5934a55f20fbd0d9ddf8fc0a7de13e1cd2a78929a732756e3a69aca6ff0100c8` |
| `test_p74.py` | `74cdd3732dcaad065127cce55e5712c7e79645a82c75da3979e99b24fd1f088c` |
| `test_lifecycle.py` | `32122d35ca9a079dd9e36a948c19084f3f3e64ddaa6f25c1e97648c5ccf8cf30` |
| `test_worker_leases_db.py` | `b3610dd5712579038b449703014487e1b1a0ead1ebb92fba9ce87f6e67fa957d` |
| `test_increment16c8a_db.py` | `7bf5bebaac30c374e39a3f416b07686101ce41cc019235855a93b01b34856fa4` |
| `test_increment16c6b_db.py` | `764b402194e8ae1534d1e5ae17d396cf7384481e8082d0b7f9a910ed292ecfc0` |
| `test_hidden_changes.py` | `a8443105f4b9f40e7321651324e5055178d35c0652e7ca9f678df2ea7381d94c` |
