# Build of D4 0.86 and evidence 1.90

`apply.py` makes the two texts and their change map from D4 0.85, evidence 1.89 and the ratified amendments. It needs Python 3 and nothing else.

Put this folder beside the three documents, in the folder that holds the inputs (`workplans/active`). From inside this folder:

- `python3 -B apply.py --check` builds in memory, compares with the three files and writes nothing. Exit status 0 means that they are the same.
- `python3 -B apply.py` writes the three files into the parent folder.

If the inputs are elsewhere, name their folder: `python3 -B apply.py INPUT_DIR --check`.

`records/inputs.txt` names each input with its SHA-256. `records/NN_*.txt` holds the replacements, in order. The head of `apply.py` explains their form.
