# Build of core 6.35, annex 6.33 and pilot profile 0.61

`apply.py` makes the three texts and their change map from core 6.34, annex 6.32, profile 0.60, the core's Amendment 1 and the ratified amendments of D4 0.85 and evidence 1.89. It needs Python 3 and nothing else.

Put this folder beside the four documents. The inputs stand in two folders if core 6.34 and annex 6.32 are not on the branch of the amendments; name both. From inside this folder:

- `python3 -B apply.py INPUT_DIR INPUT_DIR --check` builds in memory, compares with the four files and writes nothing. Exit status 0 means that they are the same.
- `python3 -B apply.py INPUT_DIR INPUT_DIR` writes the four files into the parent folder; `--out DIR` names another.

Without INPUT_DIR the script looks in the parent folder.

`records/inputs.txt` names each input with its SHA-256. `records/NN_*.txt` holds the replacements, in order: 01 to 13 the amendments, 14 the conditions of use, 15 the frame. `records/change_map_frame.md` is the text of the change map. The head of `apply.py` explains the form of the records.
