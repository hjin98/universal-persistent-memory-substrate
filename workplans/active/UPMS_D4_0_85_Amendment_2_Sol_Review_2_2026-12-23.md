# Review 2 of D4 0.85 Amendment 2

23 December 2026 · SSDP 7.2.1 · D4 · Codex review of Claude’s draft 2. D-209 and D-210 govern the accepted text. **NO-PASS for draft 2.** The findings and proposed wording go to the D4 and evidence owners.

## Material findings

**F-A2-06 · SERIOUS CHALLENGE to D4 §10.8 and CM-6.** The draft describes cutting the excerpt text. The packer can substitute the entire compact `get_context` `index` item while the page still serves `excerpt` (`overview.py` lines 823–855, 881–895, 967). If the checkpoint and the complete index item fit together but a longer hit does not, a reader enforcing the current layer table and CM-6 could drop the hit, send only its text, or change the entire page to `index`. At `index` the packer never shortens the projected item.

- Replace the shortening sentence with “At `excerpt`, a hit may use a shorter exact excerpt to fit. The smallest form at either layer is the complete `get_context` `index` item for that hit, including its citations and qualifications. An `excerpt` page may carry that item and still serves `excerpt`.”
- In the `get_context` layer table, replace the `excerpt` retrieval phrase with “retrieval hits as excerpts with surrounding text where available, subject to the per-hit fit rule above”. CM-6 already follows the table. Add this witness to CM-6’s expected result to distinguish the two kinds of fallback. “When only the complete `index` item for a hit fits on an `excerpt` page, the item is served in that form and the envelope reports `excerpt`.”

**F-A2-07 · SERIOUS CHALLENGE to D4 and X21.** Draft 2 adds the row-room rule after the existing full-bound rule and leaves X21’s full-bound oracle in place. With a 1,400-token bound, 500 tokens of fixed content and a 300-token checkpoint, the checkpoint exceeds 225 tokens but fits within 350. The two readings decide differently whether other hub lines can be packed while a hit waits. `pack` measures the rowless page, quarters the remainder for packing, then measures the candidate response against the full bound (`overview.py` lines 811–815, 870–889).

- Replace the first sentence of the §10.8 operation row and drop the draft’s separate share definition. “After allowing for the page’s fixed content within the §10.10 bound, the L0 hub and checkpoint have 25% of the room for rows and retrieval has 75%, at either layer. Either part may use room the other leaves, subject to the checkpoint rule below.”
- Replace X21’s full-bound clause and the matching C-10.8-1 summary with “The hub and checkpoint have 25% of the room for rows and retrieval has 75%, with reuse and checkpoint priority as specified in §10.8.” In X21, describe the hits as “the retrieval-only hits appear in both layers in the forms allowed by §10.8”.

**F-A2-08 · X21’s new setup can require an impossible result.** “More hits than the rest of the page holds” includes a page that holds zero hits after its checkpoint. The new oracle still requires hits on that page. The packer can send the checkpoint alone (lines 881–910). Unchanged records also allow a continuation with a smaller `max_content` where no pending row fits. Recovery can restart at page one under §10.10.

- Replace the new X21 setup with “At each layer, use a checkpoint over its quarter, one other hub line and two retrieval-only hits. At a fixed bound the first page has room for the checkpoint and one hit. The other hub line and second hit fit together on page two.”
- Replace the new expected result with “Page one returns the whole projected checkpoint before the first hit and leaves the other hub line pending. In one successful walk at that bound over an unchanged projection, page two returns the other hub line and second hit, and no row repeats.”

**F-A2-09 · The first-page rule needs an eligible checkpoint.** A task can have no readable checkpoint. `latest_rows` filters eligibility, and `assemble` can pass no checkpoint while retrieval still uses the task reference (`checkpoint.py` lines 114–129 and `overview.py` lines 507–522, 572–599). Treating a forbidden checkpoint as a text-unavailable checkpoint could expose its existence. A normal projected line whose payload is unavailable can carry a marked locator. An over-limit `excerpt` projection keeps the headings and marks the omission (lines 238–266).

- Replace the first-page and no-displacement sentences with “On page one of a task continuation, the latest eligible checkpoint selected under §12.2 comes before other rows. Keep a leading checkpoint whole in its projected form when it fits by itself. An unavailable checkpoint payload is shown as a marked locator. An `excerpt` projection beyond its own limits keeps the headings and marks the text omitted. When there is no leading checkpoint, use the ordinary split.” Keep the solo-page rule and the references to §§10.9–10.10.

## Draft 1 findings and cuts

| Item | Draft 2 disposition |
| --- | --- |
| F-A2-01 | Closed for bounds. The locator and §10.10 clauses cover projection limits and recovery. F-A2-09 covers the distinct case where there is no eligible checkpoint. |
| F-A2-02 | Closed in the operation text. Priority is on page one and §§10.9–10.10 govern continuation and restart. X21 still needs the qualification in F-A2-08. |
| F-A2-03 | Partly closed. The draft supplies the row-room denominator and limits waiting to hits already found. The conflicting denominator and minimum hit form remain open under F-A2-06 and F-A2-07. |
| F-A2-04 | Open. The checkpoint order, solo page and later split match the ordinary packer. The minimum-hit description still permits a different implementation. |
| F-A2-05 | Closed for the older test’s scope. Its busy-case bound accounts for the oversized checkpoint. The fixed case directly checks that the other hub line waits, at both layers (`test_increment16c8c_db.py` lines 441–445, 700–718). The written X21 oracle still needs F-A2-07 and F-A2-08. |

Delete “Everything else stays.” The change list already gives the scope. Delete “This writes down what `overview.py` has done since increment 11e.” The effect line already states the intent, and the export supplies no history for that claim. With F-A2-09’s replacement, delete “No hit displaces, shortens or precedes this line.” For clarity, replace “none of the hits found so far is waiting” with “no hit in the current retrieval window is waiting”. The reuse check uses the current hit list even when a cursor points to another window (lines 740–747, 870–877).

## Checks and limits

This turn ran 0 test modules and 0 tests (0 passed, 0 failed, 0 skipped), and 0 mutants or controls. The prior review reports one fixed control pass and module runs of 23/23, 5/5 and 23/23 passes, each with 0 skips. It reports four separate one-test mutants against the passing control, each with one expected failure and 0 skips. They omit the checkpoint, cut it, place it after retrieval, or let the other hub line use room while hits wait. These are prior report claims. The original logs were absent from this export’s log directory.

F-A2-06 through F-A2-09 are the material findings from the file reads. No agents ran. This report is D4 review evidence. I examined the bound text and layer rows, the packing and hit projection branches, the fixed X21 test and its mutant definitions, and the prior report’s result summary. The null envelope excludes raw run results, live delivery and token issuance, retrieval ranking, and integration or full-suite behavior. I chose static cases that could change a page or test verdict. The comparison covers two text drafts in order, with draft 1 read for lineage and draft 2 judged as submitted against one product snapshot. No executable variant was evaluated this turn.

## SHA-256

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_2_Draft_2_2026-12-23.md` | `6219e21d090824b471dfac3ea3d250611f2169aac7f67fc1ec53ed825bc58f83` |
| `UPMS_D4_0_85_Amendment_2_2026-12-23.md` | `f43a4a9a83fc3779fbf1f56822ee80b0009ab4d235965f2c23775e2e60dcfd60` |
| `UPMS_D4_0_85_Amendment_2_Sol_Review_2026-12-23.md` | `19d3befca13e16599feb3b8e978f6e0e041f6669ab4bb930f6876f3a7da43843` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md` | `b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_1_2026-12-23.md` | `d4012fcb6326865d977d5441e66cb9e78e08919312210f8c2b9f7c338f8411da` |
| `UPMS_D4_0_85_Amendment_1_2026-12-23.md` | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| `src/upms/overview.py` | `b1c1e33d40722f85dda5d3429d5c52d59f782c9533d8fc57157ceabd13463374` |
| `src/upms/search.py` | `d3c4b64ef8f248183dd656adfb17314b6337efcefd959c5ad4868eb0737c6719` |
| `src/upms/reads.py` | `8175d6c931406f8473b1f29249ace91d0d8ada54ac88090693ce0fb04a6443db` |
| `src/upms/checkpoint.py` | `206622e58cb009039dcae4654c22a435dee26c5ed9713194d63d57ee616d784d` |
| `tests/test_increment16c8c_db.py` | `3436fdddeb1232092348a87af823fa0f03caf112c578319066a5b0b25efa79ad` |
| `tests/review_mutants.py` | `bf57507671204b394d0f6f73dee09a4d86809174e41afdeee34d7d90fa0147e9` |

This report is the sole new file. Its old digest is absent and its new digest is supplied with delivery. No owner-tool pin needed rebinding.
