# UPMS Owner Decision D-185: the tokenizer and embedding-model downloads (25 November 2026)

25 November 2026 · recorded by Claude (AI, Opus 5.5) · the owner's decision, in their words, with what was done under it

## The decision

**D-185.** The owner answered Owner Questions 10, question 4, which asked for two downloads: "Allow both downloads". Claude asked it as: "May I download the o200k_base tokenizer and the e5-small model, hash-checked, into .dev/?"

## What was downloaded

Each file went into its own new, empty directory under `.dev/downloads/`. That directory is local, untracked development state, not repository content. The sizes were confirmed by HEAD requests before fetching.

| File | Source | Size (bytes) | SHA-256 | Pinned by |
| --- | --- | --- | --- | --- |
| `o200k_base/o200k_base.tiktoken` | `openaipublic.blob.core.windows.net/encodings/` | 3,613,922 | `446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d` | D4 §22 and `src/upms/refsize.py` (`ENCODING_SHA256`): **matches** |
| `multilingual-e5-small-614241f/onnx/model.onnx` | `huggingface.co/intfloat/multilingual-e5-small`, revision `614241f622f53c4eeff9890bdc4f31cfecc418b3` | 470,268,510 | `ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665` | Profile 0.60's similarity-index row: **matches** |
| `multilingual-e5-small-614241f/onnx/tokenizer.json` | the same repository and revision | 17,082,730 | `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39` | Bound only through the pinned revision. The hash equals the server's linked ETag. No accepted document pins it separately; the 10b implementation should pin it. |

## What it unblocks

- **Increment 10b:** embeddings and the label-embedding criterion, against the real model instead of the labelled stand-in.
- **Increment 11:** retrieval and pinned sizing, with the real encoding instead of the stand-in sizer.
- **16c and the assembled closure,** which need 10b and 11.

Nothing here accepts an implementation or changes any accepted authority.
