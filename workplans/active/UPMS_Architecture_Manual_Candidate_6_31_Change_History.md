# UPMS Architecture Manual, Change History A.41 (Candidate 6.30 → 6.31)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.31 states three rulings of owner decision D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`) at D3 and repairs F629-01. The anonymous-review annex 6.7 is unchanged; the retrieval annex has its own change map. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_Architecture_Manual_Review_Candidate_6_31.md` | `7b963209f14a223ef2dddeca8927bcd38b7c025eb09a4baf7832640e96635709` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-205 A3 | T04 |
| D-205 A8 | §7.4 |
| D-205 A10 | §5.4 |
| F629-01 (Astra, core 6.29) | T177 |

## Edits

### A.41.1 title

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.30)

````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.31)

````

### A.41.2 date

Was:

````text
Nov 28, 2026 · drafted by Claude
````

Now:

````text
Dec 3, 2026 · drafted by Claude
````

### A.41.3 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.30; not accepted-current and not implementation-qualified.** Core 6.29 with retrieval-and-scale annex 6.28 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`).
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.31; not accepted-current and not implementation-qualified.** Core 6.30 with retrieval-and-scale annex 6.28 and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md`).
````

### A.41.4 revision 6.31

Was:

````text
Its edits are in change history A.40 (`UPMS_Architecture_Manual_Candidate_6_30_Change_History.md`). The review package
````

Now:

````text
Its edits are in change history A.40 (`UPMS_Architecture_Manual_Candidate_6_30_Change_History.md`). **Revision 6.31** states three rulings of owner decision D-205 (`UPMS_Owner_Decision_Open_Rulings_2026-12-03.md`): restriction tags apply to each index entry (§7.4), a duplicate key's refusal may reveal that the key exists (§5.4), and a redaction's replacement whose copies are all lost is listed as missing (T04). It repairs T177's wording (F629-01) and takes retrieval annex 6.31. Its edits are in change history A.41 (`UPMS_Architecture_Manual_Candidate_6_31_Change_History.md`). The review package
````

### A.41.5 annex reference

Was:

````text
(`UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md`, revision 6.28 of the annex of 6.21, changed only in T148 (6.26) and in R11, R12 item 1 and T156 (6.28))
````

Now:

````text
(`UPMS_Architecture_Manual_Review_Candidate_6_31_Annex_Retrieval_Scale.md`, revision 6.31 of the annex of 6.21, changed only in T148 (6.26), in R11, R12 item 1 and T156 (6.28), and in R4, R6, R14, R15 and T159 (6.31))
````

### A.41.6 §5.4 hidden keys (A10)

Was:

````text
that any `write` holder may extend and `curate` holders curate.
````

Now:

````text
that any `write` holder may extend and `curate` holders curate. A key's identifier is unique in its scope, so a `write` holder whose new key equals one it cannot read is refused and can learn that such a key exists; as for objections, existence is not promised confidential there, and nothing else of the key is disclosed (D-205).
````

### A.41.7 §7.4 tags per index entry (A8)

Was:

````text
so it carries the union of its inputs' tags, and every reader, processor and destination must satisfy them (A.3 check U9).
````

Now:

````text
so it carries the union of its inputs' tags, and every reader, processor and destination must satisfy them (A.3 check U9). For an index, the representation is the single index entry, not the segment or file that stores it: a shared structure may hold entries a reader cannot satisfy, and they affect nothing the reader is shown (retrieval annex R5; D-205).
````

### A.41.8 T04 (A3)

Was:

````text
retained spans survive only via the replacement; removed spans and old UPMS-derived representations never return.
````

Now:

````text
retained spans survive only via the replacement, which is listed as missing where no copy of it survives; removed spans and old UPMS-derived representations never return.
````

### A.41.9 T177 (F629-01)

Was:

````text
or attests that no target was added |
````

Now:

````text
or attests that no target was used after archive A |
````
