# UPMS Architecture Manual, Change History A.42 (Candidate 6.31 → 6.32)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.32 repairs SC-D205-01 of `UPMS_D205_Package_Independent_Astra_Review.md`. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_31.md` | `7b963209f14a223ef2dddeca8927bcd38b7c025eb09a4baf7832640e96635709` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32.md` | `85729d1af6f070818da1cd30c2b1948849b94bbe4bd41448867de65a8551b7bb` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D205-01 | §5.4 |

## Edits

### A.42.1 title

Was:

````text
(Review Candidate 6.31)

````

Now:

````text
(Review Candidate 6.32)

````

### A.42.2 status

Was:

````text
review candidate 6.31; not accepted-current
````

Now:

````text
review candidate 6.32; not accepted-current
````

### A.42.3 revision 6.32

Was:

````text
Its edits are in change history A.41 (`UPMS_Architecture_Manual_Candidate_6_31_Change_History.md`). The review package
````

Now:

````text
Its edits are in change history A.41 (`UPMS_Architecture_Manual_Candidate_6_31_Change_History.md`). **Revision 6.32** bounds §5.4's exception for hidden keys to a slice with one human user (SC-D205-01 of `UPMS_D205_Package_Independent_Astra_Review.md`). Its edits are in change history A.42 (`UPMS_Architecture_Manual_Candidate_6_32_Change_History.md`). The review package
````

### A.42.4 annex file

Was:

````text
takes retrieval annex 6.31. Its edits
````

Now:

````text
takes retrieval annex 6.31 (6.32 since revision 6.32). Its edits
````

### A.42.5 annex reference

Was:

````text
(`UPMS_Architecture_Manual_Review_Candidate_6_31_Annex_Retrieval_Scale.md`, revision 6.31 of the annex of 6.21,
````

Now:

````text
(`UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md`, revision 6.32 of the annex of 6.21,
````

### A.42.6 §5.4 (SC-D205-01)

Was:

````text
so a `write` holder whose new key equals one it cannot read is refused and can learn that such a key exists; as for objections, existence is not promised confidential there, and nothing else of the key is disclosed (D-205).
````

Now:

````text
so a `write` holder whose new key equals one it cannot read is refused and can learn that such a key exists. In a slice with one human user, where that holder is one of the user's own sessions, this is an accepted exception to AC1 and F3, and nothing else of the key is disclosed (D-205). Where several principals share a scope it is not accepted: that slice must first rule on it.
````
