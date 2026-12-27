#!/usr/bin/env python3
"""Build D4 0.86 and evidence 1.90 from 0.85, 1.89 and the ratified amendments.

usage: python3 -B apply.py [INPUT_DIR] [--out DIR] [--upto NN] [--check]

INPUT_DIR is the folder that holds the inputs named in records/inputs.txt, and
--out the folder of the three results. Each is the parent folder of this one if
it is not given.
Each file records/NN_*.txt holds the records of one amendment, in the order of
ratification. A record names its amendment, point, target and place, the old
words and the new words. The build stops if an input has another SHA-256, if
the old words do not stand exactly once at the place, or if an "exact" record
has new words that do not stand in the binding draft, or a "prose" record a
cause that does not stand there. It then compares old and new texts line by
line and stops if a changed line has no record. With --check it ends with exit
status 1 if a file differs or is missing. File 30 holds the corrections after
the first outside review (F-B72-01 to -10 and Q1), file 31 those after the
second (F-B73-01 to -03), and file 32 those after the third (F-B74-01 to -04 and
the paragraph on D2). File 33 holds the words that the fourth names (F-B75-01 to
-06) and the status lines.

Record format, one field per "%" line, its text on the lines below it:
  %% ID | exact|prose|frame | D4|EV | place
  %line    optional: the words with which the one line begins that is changed
  %old     the old words            (with %new)
  %new     the new words; may be empty (a deletion)
  %after   an anchor that stays     (with %insert, put right behind it)
  %before  an anchor that stays     (with %insert, put right before it)
  %insert  the new words
  %cause   the words of the amendment that ask for the change
  %note    remark for the change map
Empty lines at the end of a field do not count, unless a line "%." closes it.
"""
import argparse
import array
import difflib
import hashlib
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
FIELDS = {"line", "old", "new", "after", "before", "insert", "cause", "note"}


def die(msg):
    sys.exit("STOP: " + msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_inputs(folder):
    """records/inputs.txt: key | SHA-256 | file name."""
    out = {}
    for ln in (HERE / "records" / "inputs.txt").read_text("utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        key, want, name = [x.strip() for x in ln.split("|")]
        data = (folder / name).read_bytes()
        if sha(data) != want:
            die(f"{name}: SHA-256 is {sha(data)}, not {want}")
        out[key] = (name, want, data.decode("utf-8"))
    return out


def parse(path):
    recs, rec, field = [], None, None
    for n, ln in enumerate(path.read_text("utf-8").split("\n"), 1):
        if ln.startswith("%% "):
            head = [x.strip() for x in ln[3:].split("|")]
            if len(head) != 4 or head[1] not in ("exact", "prose", "frame") or head[2] not in ("D4", "EV"):
                die(f"{path.name}:{n}: bad record head")
            rec = dict(id=head[0], kind=head[1], target=head[2], place=head[3], file=path.name)
            recs.append(rec)
            field = None
        elif ln == "%.":
            rec[field].append(None)
            field = None
        elif ln.startswith("%") and ln[1:].strip() in FIELDS:
            field = ln[1:].strip()
            if field in rec:
                die(f"{path.name}:{n}: field {field} twice in {rec['id']}")
            rec[field] = []
        elif field:
            rec[field].append(ln)
        elif ln.strip():
            die(f"{path.name}:{n}: text outside a field")
    for r in recs:
        for f in FIELDS & r.keys():
            ls = r[f]
            r[f] = "\n".join(ls[:-1]) if ls and ls[-1] is None else "\n".join(ls).rstrip("\n")
        shapes = [{"old", "new"}, {"after", "insert"}, {"before", "insert"}]
        if (r.keys() & {"old", "new", "after", "before", "insert"}) not in shapes:
            die(f"{r['id']}: needs old+new, after+insert or before+insert")
    return recs


def plain(s):
    """Compare words only: quotation marks of a block, bold and spacing aside."""
    s = re.sub(r"(?m)^\s*(?:> ?)+", "", s)
    s = s.replace("\\|", "|").replace("<br>", "\n").replace("**", "").replace("“", '"').replace("”", '"').replace("’", "'")
    return re.sub(r"\s+", " ", s).strip()


def core(old, new):
    """The changed words: the new words without what they share with the old at both ends."""
    a = 0
    while a < min(len(old), len(new)) and old[a] == new[a]:
        a += 1
    b = 0
    while b < min(len(old), len(new)) - a and old[-1 - b] == new[-1 - b]:
        b += 1
    return new[a:len(new) - b]


def edit(text, r):
    old, new, i = locate(text, r)
    return text[:i] + new + text[i + len(old):]


def locate(text, r):
    """Old words, new words and their place; stops unless the old words stand there exactly once."""
    if "old" in r:
        old, new = r["old"], r["new"]
    elif "after" in r:
        old, new = r["after"], r["after"] + r["insert"]
    else:
        old, new = r["before"], r["insert"] + r["before"]
    if not old:
        die(f"{r['id']}: no old words")
    if "line" in r:
        hits = [m.start() for m in re.finditer(r"(?m)^" + re.escape(r["line"]), text)]
        if len(hits) != 1:
            die(f"{r['id']}: {len(hits)} lines begin with {r['line'][:80]!r}")
        a = hits[0]
        b = text.find("\n", a)
        b = len(text) if b < 0 else b
    else:
        a, b = 0, len(text)
    n = text.count(old, a, b)
    if n != 1:
        die(f"{r['id']}: the old words stand {n} times, not once: {old[:120]!r}")
    return old, new, text.index(old, a, b)


class Trace:
    """Which record wrote each character and touched each line."""

    def __init__(self, base):
        self.base, self.text = base, base
        self.by = array.array("H", bytes(2 * len(base)))
        self.lines = [frozenset()] * (base.count("\n") + 1)
        self.over = []  # (later record number, earlier record number, words of the earlier one that go)

    def apply(self, r, num):
        old, new, i = locate(self.text, r)
        a = 0
        while a < min(len(old), len(new)) and old[a] == new[a]:
            a += 1
        z = 0
        while z < min(len(old), len(new)) - a and old[-1 - z] == new[-1 - z]:
            z += 1
        lo, hi, words = i + a, i + len(old) - z, new[a:len(new) - z]
        gone = {}
        for k in range(lo, hi):
            if self.by[k]:
                gone.setdefault(self.by[k], []).append(self.text[k])
        self.over += [(num, e, "".join(c)) for e, c in gone.items()]
        first = self.text.count("\n", 0, lo)
        last = first + self.text.count("\n", lo, hi)
        k = words.count("\n") + 1
        touched = frozenset().union(*self.lines[first:last + 1]) | {num}
        before = self.text.split("\n")[first:last + 1]
        self.text = self.text[:lo] + words + self.text[hi:]
        self.by = self.by[:lo] + array.array("H", [num]) * len(words) + self.by[hi:]
        after = self.text.split("\n")[first:first + k]
        marks = [touched if k == 1 else frozenset({num})] * k
        if k > 1:
            marks[0] = self.lines[first] | ({num} if after[0] != before[0] else set())
            marks[-1] = self.lines[last] | ({num} if after[-1] != before[-1] else set())
        self.lines[first:last + 1] = marks

    def place(self, num):
        """Line of the first surviving word of a record in the new text, or None."""
        for k, x in enumerate(self.by):
            if x == num:
                return self.text.count("\n", 0, k) + 1
        return None

    def explain(self, name):
        """Plain line diff against the base: every new or changed line needs a record."""
        old, new = self.base.split("\n"), self.text.split("\n")
        count = 0
        for tag, a, b, c, d in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if tag == "equal":
                continue
            for n in range(c, d):
                if new[n] and not self.lines[n]:
                    die(f"{name}, line {n + 1} differs from the old text without a record: {new[n][:100]!r}")
                count += bool(new[n])
            if tag == "delete" and any(old[a:b]):
                count += 0 if any(self.lines[max(0, c - 1):c + 1]) else die(f"{name}: lines {a + 1} to {b} of the old text are gone without a record")
        return count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", type=pathlib.Path, nargs="?", default=HERE.parent)
    ap.add_argument("--out", type=pathlib.Path, default=HERE.parent)
    ap.add_argument("--upto", help="stop after the record file with this number")
    ap.add_argument("--check", action="store_true", help="compare with the files in --out, write nothing")
    a = ap.parse_args()
    inp = read_inputs(a.inputs)
    trace = {k: Trace(inp[k][2]) for k in ("D4", "EV")}
    drafts = {k: plain(v[2]) for k, v in inp.items()}
    allrecs, seen = [], set()
    for path in sorted((HERE / "records").glob("[0-9][0-9]_*.txt")):
        if a.upto and path.name[:2] > a.upto:
            break
        for r in parse(path):
            if r["id"] in seen:
                die(f"{r['id']} twice")
            seen.add(r["id"])
            if r["kind"] != "frame":
                key = re.match(r"[AR]\d+", r["id"]).group()
                new = core(r.get("old", ""), r.get("new", r.get("insert")))
                if r["kind"] == "exact" and plain(new).strip(" ;,.") not in drafts[key]:
                    die(f"{r['id']}: marked exact, but its new words do not stand in the draft")
                if r["kind"] == "prose" and "cause" not in r:
                    die(f"{r['id']}: marked prose without a cause")
                for c in r.get("cause", "").split("\n"):
                    if plain(c) not in drafts[key]:
                        die(f"{r['id']}: the cause does not stand in the draft: {c[:100]!r}")
            allrecs.append(r)
            trace[r["target"]].apply(r, len(allrecs))
    text = {k: v.text for k, v in trace.items()}
    changed = {k: v.explain(k) for k, v in trace.items()}
    out = {"UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md": text["D4"],
           "UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md": text["EV"]}
    frame = HERE / "records" / "change_map_frame.md"
    if frame.exists() and not a.upto:
        out["UPMS_D4_0_86_Evidence_1_90_Change_Map_2026-12-27.md"] = change_map(frame.read_text("utf-8"), allrecs, inp, out, trace, changed)
    differ = 0
    for name, t in out.items():
        data = t.encode("utf-8")
        if a.check:
            path = a.out / name
            same = path.exists() and path.read_bytes() == data
            differ += not same
            print("same" if same else "DIFFERENT", sha(data), name)
        else:
            (a.out / name).write_bytes(data)
            print(sha(data), name)
    kinds = [r["kind"] for r in allrecs]
    print({"new or changed lines, each with a record": changed})
    print({k: kinds.count(k) for k in ("exact", "prose", "frame")}, "records")
    if differ:
        sys.exit(f"STOP: {differ} of {len(out)} files differ or are missing")


def cell(s, n=None):
    s = re.sub(r"\s*\n\s*", " ⏎ ", s.strip()).replace("|", "\\|")
    if n and len(s) > n:
        s = s[: n * 2 // 3].rstrip() + " […] " + s[-n // 3:].lstrip()
    return s


def change_map(frame, recs, inp, out, trace, changed):
    later = {}
    for tr in trace.values():
        for num, e, _ in tr.over:
            later.setdefault(e, []).append(recs[num - 1]["id"])
    rows = ["| Record | Kind | Text | Place | New line | Old words | New words | Cause, note |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for num, r in enumerate(recs, 1):
        if "old" in r:
            old, new = cell(r["old"], 180), cell(r["new"], 240) or "(deleted)"
        else:
            old = ("after: " if "after" in r else "before: ") + cell(r.get("after", r.get("before")), 120)
            new = cell(r["insert"], 240)
        at = trace[r["target"]].place(num) or ("replaced by " + ", ".join(dict.fromkeys(later[num])) if num in later else "deletion")
        why = "; ".join(x for x in ("“" + cell(r["cause"]) + "”" if "cause" in r else "", cell(r.get("note", ""))) if x)
        rows.append(f"| {r['id']} | {r['kind']} | {'D4' if r['target'] == 'D4' else 'evidence'} | {cell(r['place'])} | {at} | {old} | {new} | {why} |")
    over = ["| Later record | Earlier record | Place | Words of the earlier one that go | Words that stand now in their place |", "| --- | --- | --- | --- | --- |"]
    for key in ("D4", "EV"):
        for num, e, words in trace[key].over:
            r = recs[num - 1]
            new = core(r.get("old", ""), r.get("new", r.get("insert")))
            over.append(f"| {r['id']} | {recs[e - 1]['id']} | {'D4' if key == 'D4' else 'evidence'} {cell(r['place'])} | {cell(words, 300)} | {cell(new, 300) or '(nothing)'} |")
    ins = ["| Key | File | SHA-256 |", "| --- | --- | --- |"] + [f"| {k} | `{v[0]}` | `{v[1]}` |" for k, v in inp.items()]
    outs = ["| File | SHA-256 |", "| --- | --- |"] + [f"| `{k}` | `{sha(v.encode())}` |" for k, v in out.items()]
    kinds = [r["kind"] for r in recs]
    for mark, val in (("{{RECORDS}}", "\n".join(rows)), ("{{OVERLAPS}}", "\n".join(over)), ("{{INPUTS}}", "\n".join(ins)), ("{{OUTPUTS}}", "\n".join(outs)),
                      ("{{N_EXACT}}", str(kinds.count("exact"))), ("{{N_PROSE}}", str(kinds.count("prose"))),
                      ("{{N_FRAME}}", str(kinds.count("frame"))), ("{{N_OVER}}", str(len(over) - 2)),
                      ("{{LINES_D4}}", str(changed["D4"])), ("{{LINES_EV}}", str(changed["EV"])), ("{{N}}", str(len(recs)))):
        frame = frame.replace(mark, val)
    return frame


if __name__ == "__main__":
    main()
