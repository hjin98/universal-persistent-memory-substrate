"""Mutant run on the merged 16c tip, sixth version (answers F-S16CM6-09 of Sol's review of contract proposal 0.2).

Differences from mutdriver_merged5.py:
- every input is hashed from the bytes that are then used: the runner, the selection and the bindings
  are read once each, hashed and parsed from those bytes. The work tree's top-level files and its
  ``src/``, ``tests/`` and ``tools/`` (without ``__pycache__`` and recorded ``review_mutants_result_*``)
  are read once each into a pinned snapshot, ``<UPMS_MUT_LOGS>/snapshot`` (outside the tree); the
  snapshot is hashed and compared with a second read of the live tree, and the registry
  (``tests/review_mutants.py``) is compiled from the snapshot's bytes, whose SHA-256 is recorded.
  After the snapshot nothing reads the live tree except the end check;
- every control and every mutant runs from an overlay derived from the snapshot only (the snapshot is
  also the root for overlays without ``tests/``); the report records the SHA-256 of every overlay
  (all its files, by path, executable bit and bytes) and of every control and mutant log, and checks
  at the end that the snapshot itself is unchanged;
- the whole campaign (every label of the selection, before sharding) is validated before any test
  runs: a nonempty selection without duplicates; every label in the registry exactly once with
  unique anchors in the snapshot; every binding key known and every binding for a selected label;
  a binding ``class`` fully qualified (``tests.module.Class``) and one of the classes of the mutant's
  resolved identities; ``kind`` FAIL or ERROR; ``exc`` anchored (``^`` or ``\\A``, then a literal
  character, no top-level alternation); ``subtest`` a valid regex; ``where`` (required with
  UPMS_REQUIRE_SITES=1) ``test_x.py:NNN``, a nonblank line of the snapshot in the bound class's
  module. Any problem exits 2 before anything runs;
- the aggregate is PASS only when at least one mutant was selected, every selected label has exactly
  one row, every mutant was killed at its binding, and the live inputs and the snapshot held. Exit 0
  PASS, 1 FAIL, 2 invalid input, 3 driver error; ``<report>.status`` is RUNNING from the start and
  ends PASS, FAIL, INVALID or ERROR;
- a timed-out child's partial output is kept even when it arrives as bytes; git is read without
  optional locks; UPMS_VALIDATE_ONLY=1 stops after validation (status VALID, exit 0; nothing runs).

Version five (answers F-S16CM5-09 of Sol's review of round two).

Differences from mutdriver_merged4.py:
- a required binding must be complete: ``class``, ``kind`` and ``exc`` non-empty (and ``where``,
  ``test_x.py:NNN``, with UPMS_REQUIRE_SITES=1), and ``class`` must end one of the qualified classes
  selected for the mutant; otherwise the mutant is "binding invalid" and not run;
- inputs are pinned before anything runs: the runner, selection and binding files, and the source and
  test tree digests, are hashed at the start and again at the end, and a change makes the run fail
  ("inputs changed"); each mutant's overlay is hashed before it runs (original and mutated file);
- matched controls: every distinct set of test identities is first run unmutated, in this campaign;
  a mutant whose control did not pass is "uncontrolled" and not credited;
- the aggregate status (exit 0 only when every mutant was killed at its binding and the inputs held)
  is written to ``<report>.status`` and to the report's header.

Versions two to four: failures are credited by qualified identity (``tests.module.Class.method``)
only; a bare intended name that more than one runnable class defines or inherits must be
disambiguated by the binding's ``class``; a binding (UPMS_EXPECT, JSON: label -> {"class", "kind",
"exc", "where", "subtest"}) separates "killed" from "killed off-oracle" and "killed by bound error";
whole output per mutant is kept (UPMS_MUT_LOGS/<label>.log); UPMS_EXPECT_HEAD, if set, must prefix
HEAD; tool and test overlays follow tests/review_mutants.main.

Usage, from the work tree (or with UPMS_TREE=<tree>):
    UPMS_SELECT=<labels> UPMS_EXPECT=<bindings.json> UPMS_MUT_LOGS=<dir outside the tree> \\
        python mutdriver_merged6.py <out.md>
"""
import collections, datetime, hashlib, json, os, platform, re, shutil, stat, subprocess, sys, tempfile  # noqa: E401
import traceback, types, unittest  # noqa: E401
import re._constants as _src  # noqa: E402  (Python 3.11+)
import re._parser as _sre  # noqa: E402

sys.dont_write_bytecode = True       # the in-process test import must not write into the snapshot

MUTANT_TIMEOUT = int(os.environ.get("UPMS_MUTANT_TIMEOUT", "2400"))
_HEAD = re.compile(r"^(FAIL|ERROR): (\w+) \(([\w.]+)\)(.*)$")
EXIT_PASS, EXIT_FAIL, EXIT_INVALID, EXIT_ERROR = 0, 1, 2, 3
SNAPSHOT_DIRS = ("src", "tests", "tools")
BINDING_KEYS = {"class", "kind", "exc", "where", "subtest"}
PASSING = {"killed", "killed by bound error"}
QUALIFIED = re.compile(r"tests(\.\w+){2,}")
SITE = re.compile(r"(test_\w+\.py):(\d+)")
rm = None                                # the registry, compiled from the snapshot's bytes


class Invalid(Exception):
    """An input or the campaign is invalid; nothing (more) runs."""


def read(path):
    with open(path, "rb") as f:
        return f.read()


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return sha_bytes(read(path)) if path else "none"


def tree_digest(src):
    """tests/review_mutants.tree_digest: SHA-256 over the ``.py`` and ``.sql`` files, by relative path."""
    h = hashlib.sha256()
    for dirpath, dirnames, filenames in sorted(os.walk(src)):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for name in sorted(n for n in filenames if n.endswith((".py", ".sql"))):
            path = os.path.join(dirpath, name)
            h.update(os.path.relpath(path, src).encode() + b"\0" + read(path) + b"\0")
    return h.hexdigest()


def within(path, root):
    path, root = os.path.realpath(path), os.path.realpath(root)
    return path == root or path.startswith(root + os.sep)


def link_target(root, rel):
    """The in-scope relative path that the file link ``rel`` resolves to; anything else is refused."""
    resolved = os.path.realpath(os.path.join(root, rel))
    target = os.path.relpath(resolved, os.path.realpath(root))
    if not within(resolved, root) or not os.path.isfile(resolved) or target.split(os.sep)[0] not in SNAPSHOT_DIRS:
        raise Invalid(f"link {rel} does not resolve to a file of the pinned scope ({resolved})")
    return target


def scope(root, exclude=()):
    """Relative paths a run may read: top-level regular files (not ``.git``) and the files of src/,
    tests/ and tools/, without ``__pycache__`` and tests/review_mutants_result_*. A file link is kept
    as a link only if it resolves to another file of the scope; directory and other links are refused."""
    rels = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if name == ".git":
            continue
        if os.path.islink(path):
            if name in SNAPSHOT_DIRS or os.path.isfile(path):
                raise Invalid(f"a link in the pinned scope: {name}")
            continue
        if os.path.isfile(path) and name not in exclude:
            rels.append(name)
    for top in SNAPSHOT_DIRS:
        base = os.path.join(root, top)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            for d in dirnames:
                if os.path.islink(os.path.join(dirpath, d)):
                    raise Invalid(f"a link in the pinned scope: {os.path.relpath(os.path.join(dirpath, d), root)}")
            dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
            for name in sorted(filenames):
                path = os.path.join(dirpath, name)
                rel = os.path.relpath(path, root)
                if os.path.islink(path):
                    link_target(root, rel)
                elif not os.path.isfile(path):
                    raise Invalid(f"a special file in the pinned scope: {rel}")
                if top == "tests" and dirpath == base and name.startswith("review_mutants_result_"):
                    continue
                if rel not in exclude:
                    rels.append(rel)
    have = set(rels)
    for rel in rels:
        if os.path.islink(os.path.join(root, rel)) and link_target(root, rel) not in have:
            raise Invalid(f"link {rel} resolves to {link_target(root, rel)}, which is not pinned")
    return sorted(rels)


def all_files(root):
    """Every file of an overlay, without __pycache__, by relative path."""
    rels = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        rels += [os.path.relpath(os.path.join(dirpath, n), root) for n in filenames]
    return sorted(rels)


def whole_digest(root, rels):
    """SHA-256 over (relative path, executable bit, length, bytes) of the listed files, in path order;
    a file link contributes (relative path, ``l``, its in-scope target) and its target its bytes."""
    h = hashlib.sha256()
    for rel in rels:
        path = os.path.join(root, rel)
        if os.path.islink(path):
            h.update(rel.encode() + b"\0l\0" + link_target(root, rel).encode() + b"\0")
            continue
        data = read(path)
        x = b"x" if os.stat(path).st_mode & stat.S_IXUSR else b"-"
        h.update(rel.encode() + b"\0" + x + b"\0" + str(len(data)).encode() + b"\0" + data)
    return h.hexdigest()


def overlay_digest(root):
    return whole_digest(root, all_files(root))


def pin(live, snap, exclude):
    """Copy the scope of the live tree into the snapshot, one read per file."""
    rels = scope(live, exclude)
    for rel in rels:
        src, dst = os.path.join(live, rel), os.path.join(snap, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.islink(src):              # relink inside the snapshot, never to the live tree
            os.symlink(os.path.relpath(os.path.join(snap, link_target(live, rel)), os.path.dirname(dst)), dst)
            continue
        data = read(src)
        with open(dst, "wb") as f:
            f.write(data)
        shutil.copymode(src, dst)
    return rels


def load_registry(live, snap):
    """Import ``tests`` from the snapshot and compile tests/review_mutants.py from its bytes there."""
    sys.path[:] = [os.path.join(snap, "src"), snap] + [p for p in sys.path if p and not within(p, live)]
    for name in [m for m in sys.modules if m == "tests" or m.startswith("tests.")]:
        del sys.modules[name]
    import tests                                              # noqa: F401  (the snapshot's package)
    if not within(tests.__file__, snap):
        raise Invalid(f"package tests imported from {tests.__file__}, not the snapshot")
    path = os.path.join(snap, "tests", "review_mutants.py")
    blob = read(path)
    mod = types.ModuleType("tests.review_mutants")
    mod.__file__, mod.__package__ = path, "tests"
    sys.modules["tests.review_mutants"] = mod
    exec(compile(blob, path, "exec"), mod.__dict__)
    tests.review_mutants = mod
    return mod, sha_bytes(blob)


def run_suite(src, modules, log):
    """tests/review_mutants.run_suite's environment and overlay rules, with a timeout and a kept log.
    ``rm.ROOT`` is the snapshot, so an overlay without tests/ runs the snapshot's tests."""
    overlay = os.path.dirname(src)
    root = overlay if os.path.isdir(os.path.join(overlay, "tests")) else rm.ROOT
    env = {**os.environ, "PYTHONPATH": f"{src}{os.pathsep}{root}{os.pathsep}{rm.ROOT}", "PYTHONDONTWRITEBYTECODE": "1"}
    native_fixture = os.path.join(overlay, "tools", "egress")
    if os.path.isdir(native_fixture):
        env["UPMS_MUTANT_EGRESS_TOOLS"] = native_fixture
    try:
        p = subprocess.run([sys.executable, "-m", "tests", *modules], cwd=root, env=env, capture_output=True,
                           text=True, timeout=MUTANT_TIMEOUT)
        out, code = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        def text(x):
            return x.decode(errors="replace") if isinstance(x, bytes) else (x or "")
        out, code = text(e.stdout) + text(e.stderr), None
    with open(log, "w") as f:
        f.write(out)
    return code, out, "overlay" if root == overlay else "snapshot"


def failures(out):
    """Every FAIL/ERROR block: (kind, method, subtest, (test file, line) that raised, exception line, class)."""
    blocks, lines = [], out.splitlines()
    for i, line in enumerate(lines):
        m = _HEAD.match(line)
        if not m:
            continue
        body, j = [], i + 1
        while j < len(lines) and not lines[j].startswith("-" * 20):   # a docstring line may come first
            j += 1
        for nxt in lines[j + 1:]:
            if nxt.startswith("=" * 20) or nxt.startswith("-" * 20) or nxt.startswith("Ran "):
                break
            body.append(nxt)
        frames = [j for j, b in enumerate(body) if b.startswith("  File ")]
        tests_frames = [body[j] for j in frames if re.search(r'/tests/test_\w+\.py", line \d+, in ', body[j])]
        where = re.search(r'tests/(test_\w+\.py)", line (\d+)', tests_frames[-1]).group(1, 2) if tests_frames else None
        after = body[frames[-1] + 1:] if frames else body
        exc = next((b.strip() for b in after if b.strip() and not b.startswith(" ")), "")
        qualified = m.group(3)
        cls = qualified[:-len("." + m.group(2))] if qualified.endswith("." + m.group(2)) else qualified
        blocks.append((m.group(1), m.group(2), m.group(4).strip(), where, exc[:220], cls))
    return blocks


def class_map(snap):
    """method name -> qualified classes that define or inherit it as a runnable test (snapshot only)."""
    found, problems = collections.defaultdict(set), []
    loader = unittest.TestLoader()

    def walk(suite):
        for t in suite:
            if isinstance(t, unittest.TestSuite):
                yield from walk(t)
            else:
                yield t
    for f in sorted(os.listdir(os.path.join(snap, "tests"))):
        if f.startswith("test_") and f.endswith(".py"):
            try:
                suite = loader.loadTestsFromName("tests." + f[:-3])
            except Exception as e:             # noqa: BLE001  (its tests then cannot resolve)
                problems.append(f"tests.{f[:-3]}: {type(e).__name__}: {e}")
                print("load problem:", problems[-1], flush=True)
                continue
            for t in walk(suite):
                ident = t.id()
                if ".test_" not in ident:      # a failed import
                    problems.append(ident)
                    print("load problem:", ident, flush=True)
                    continue
                cls, method = ident.rsplit(".", 1)
                found[method].add(cls)
    return found, problems


def resolve(intended, classes, bound):
    """Exact qualified test identities for the intended tests, or None if a bare name is ambiguous.
    A binding's fully qualified ``class`` disambiguates by equality."""
    ids = []
    for t in intended:
        if "." in t:                                   # already qualified: tests.module.Class.method
            cls, method = t.rsplit(".", 1)
            if cls not in classes.get(method, ()):
                return None
            ids.append(t)
            continue
        owners = sorted(classes.get(t, ()))
        if len(owners) > 1 and isinstance(bound, dict) and isinstance(bound.get("class"), str):
            owners = [c for c in owners if c == bound["class"]]
        if len(owners) != 1:
            return None
        ids.append(f"{owners[0]}.{t}")
    return tuple(sorted(set(ids)))


def git(root, *args):
    """Read-only git (no optional index-refresh lock in the work tree's git directory)."""
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True,
                          env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}).stdout.strip()


def anchors_ok(src, row):
    path = os.path.normpath(os.path.join(src, row[2]))
    try:
        text = open(path).read()
    except FileNotFoundError:
        return False
    return all(text.count(a) == 1 for a, _b in row[3])


def exc_problem(pattern):
    """None if ``pattern`` is anchored at the start of the exception line and then names a literal."""
    try:
        parsed = list(_sre.parse(pattern))
    except (re.error, TypeError, ValueError) as e:
        return f"exc {pattern!r} is not a regex ({e})"
    starts = (_src.AT_BEGINNING, _src.AT_BEGINNING_STRING)
    i = 0
    while i < len(parsed) and parsed[i][0] == _src.AT and parsed[i][1] in starts:
        i += 1
    if i == 0:
        return f"exc {pattern!r} is not anchored with ^ (or has a top-level alternation)"
    if i >= len(parsed) or parsed[i][0] != _src.LITERAL:
        return f"exc {pattern!r} has no literal character after its anchor"
    return None


def binding_problems(bound, classes, snap, require_sites):
    """Every reason a binding is invalid, independent of the mutant's selected identities."""
    if not isinstance(bound, dict):
        return ["binding is not an object"]
    out = [f"unknown binding key {k!r}" for k in sorted(set(bound) - BINDING_KEYS)]
    required = ("class", "kind", "exc") + (("where",) if require_sites else ())
    out += [f"binding key {k!r} missing or empty" for k in required if not isinstance(bound.get(k), str) or not bound[k]]
    out += [f"binding key {k!r} is not a nonempty string" for k in ("where", "subtest")
            if k in bound and (not isinstance(bound[k], str) or not bound[k])]
    cls = bound.get("class")
    known = {c for owners in classes.values() for c in owners}
    if isinstance(cls, str) and cls:
        if not QUALIFIED.fullmatch(cls):
            out.append(f"class {cls!r} is not fully qualified (tests.module.Class)")
        elif cls not in known:
            out.append(f"class {cls!r} is not a runnable test class of the snapshot")
    if isinstance(bound.get("kind"), str) and bound["kind"] not in ("FAIL", "ERROR"):
        out.append(f"kind {bound['kind']!r} is not FAIL or ERROR")
    if isinstance(bound.get("exc"), str) and bound["exc"]:
        p = exc_problem(bound["exc"])
        if p:
            out.append(p)
    if isinstance(bound.get("subtest"), str) and bound["subtest"]:
        try:
            re.compile(bound["subtest"])
        except re.error as e:
            out.append(f"subtest {bound['subtest']!r} is not a regex ({e})")
    where = bound.get("where")
    if isinstance(where, str) and where:
        m = SITE.fullmatch(where)
        if not m:
            out.append(f"where {where!r} is not test_x.py:NNN")
        else:
            path = os.path.join(snap, "tests", m.group(1))
            lines = open(path).read().splitlines() if os.path.isfile(path) else None
            n = int(m.group(2))
            if lines is None:
                out.append(f"where {where!r}: no such test file in the snapshot")
            elif not 1 <= n <= len(lines) or not lines[n - 1].strip():
                out.append(f"where {where!r}: not a nonblank line of the snapshot's file")
            if isinstance(cls, str) and QUALIFIED.fullmatch(cls) and cls.split(".")[1] + ".py" != m.group(1):
                out.append(f"where {where!r} is not in the module of class {cls}")
    return out


def validate(wanted, by, counts, classes, expect, require, require_sites, snap):
    """Validate the complete campaign; return label -> resolved identities, or raise Invalid."""
    errors, resolved = [], {}
    if not wanted:
        errors.append("the selection is empty")
    for label, c in sorted(collections.Counter(wanted).items()):
        if c > 1:
            errors.append(f"{label}: selected {c} times")
        if not re.fullmatch(r"\w+", label):
            errors.append(f"{label!r}: not a label")
    if not isinstance(expect, dict):
        raise Invalid("the bindings file is not a JSON object")
    for label in sorted(set(expect) - set(wanted)):
        errors.append(f"{label}: bound but not selected")
    src = os.path.join(snap, "src")
    for label in dict.fromkeys(wanted):
        row = by.get(label)
        if row is None:
            errors.append(f"{label}: not in the registry")
            continue
        if counts[label] > 1:
            errors.append(f"{label}: defined {counts[label]} times in the registry")
        if not anchors_ok(src, row):
            errors.append(f"{label}: stale (an anchor in {row[2]} does not occur exactly once in the snapshot)")
        bound = expect.get(label)
        if bound is None and require:
            errors.append(f"{label}: unbound (UPMS_REQUIRE_BINDINGS=1)")
        if bound is not None:
            errors += [f"{label}: {p}" for p in binding_problems(bound, classes, snap, require_sites)]
        modules = resolve(row[4], classes, bound)
        if modules is None:
            errors.append(f"{label}: intended tests {list(row[4])} do not resolve to one runnable identity each"
                          + (" (the binding's class does not disambiguate)" if bound is not None else ""))
        elif isinstance(bound, dict) and isinstance(bound.get("class"), str) and bound["class"] \
                and bound["class"] not in {m.rsplit(".", 1)[0] for m in modules}:
            errors.append(f"{label}: class {bound['class']} is not a class of its selected identities {list(modules)}")
        resolved[label] = modules
    if errors:
        raise Invalid("campaign invalid:\n  " + "\n  ".join(errors))
    return resolved


def set_status(out, text):
    with open(out + ".status", "w") as f:
        f.write(text.rstrip("\n") + "\n")


def main(out):
    global rm
    here = os.path.abspath(__file__)
    runner_sha = sha(here)
    live = os.path.realpath(os.environ.get("UPMS_TREE") or os.getcwd())
    for var in ("UPMS_MUT_LOGS", "UPMS_SELECT"):
        if not os.environ.get(var):
            raise Invalid(f"{var} is not set")
    logs = os.path.realpath(os.environ["UPMS_MUT_LOGS"])
    out_abs = os.path.realpath(out)
    os.makedirs(logs, exist_ok=True)
    if within(logs, live):
        raise Invalid(f"UPMS_MUT_LOGS {logs} is inside the work tree {live}")
    # 1. Inputs: hash the bytes, then parse those bytes.
    select_path, expect_path = os.environ["UPMS_SELECT"], os.environ.get("UPMS_EXPECT")
    try:
        select_blob = read(select_path)
        expect_blob = read(expect_path) if expect_path else b"{}"
    except OSError as e:
        raise Invalid(f"cannot read an input: {e}")
    select_sha = sha_bytes(select_blob)
    wanted = [l.strip() for l in select_blob.decode().splitlines() if l.strip()]
    expect_sha = sha_bytes(expect_blob) if expect_path else "none"
    try:
        expect = json.loads(expect_blob)
    except ValueError as e:
        raise Invalid(f"bindings {expect_path}: not JSON ({e})")
    require = os.environ.get("UPMS_REQUIRE_BINDINGS") == "1"
    require_sites = os.environ.get("UPMS_REQUIRE_SITES") == "1"
    head, dirty = git(live, "rev-parse", "HEAD"), git(live, "status", "--porcelain")
    if os.environ.get("UPMS_EXPECT_HEAD") and not head.startswith(os.environ["UPMS_EXPECT_HEAD"]):
        raise Invalid(f"checkout {head} is not {os.environ['UPMS_EXPECT_HEAD']}")
    # 2. The pinned snapshot: one read per live file; then a second read of the live tree must agree.
    snap = os.path.join(logs, "snapshot")
    if os.path.lexists(snap):
        shutil.rmtree(snap)
    os.makedirs(snap)
    exclude = tuple(os.path.relpath(p, live) for p in (out_abs, out_abs + ".status") if within(p, live))
    rels = pin(live, snap, exclude)
    snap_whole = whole_digest(snap, rels)
    if scope(live, exclude) != rels or whole_digest(live, rels) != snap_whole:
        raise Invalid("the live tree changed while it was being pinned")
    pins = {"runner": runner_sha, "selection": select_sha, "bindings": expect_sha,
            "src": tree_digest(os.path.join(snap, "src")), "tests": tree_digest(os.path.join(snap, "tests")),
            "tree": snap_whole, "head": head}
    # 3. The registry and the test classes, from the snapshot only.
    rm, registry_sha = load_registry(live, snap)
    if not within(rm.ROOT, snap):
        raise Invalid(f"registry root {rm.ROOT} is not the snapshot")
    if hasattr(rm, "tree_digest") and rm.tree_digest(os.path.join(snap, "src")) != pins["src"]:
        raise Invalid("the registry's tree_digest disagrees with the driver's (digest definitions diverged)")
    classes, load_problems = class_map(snap)
    leaked = sorted(n for n, m in list(sys.modules.items())
                    if isinstance(getattr(m, "__file__", None), str) and within(m.__file__, live))
    if leaked:
        raise Invalid(f"modules imported from the live tree: {leaked}")
    by, counts = {m[0]: m for m in rm.MUTANTS}, collections.Counter(m[0] for m in rm.MUTANTS)
    # 4. The complete campaign, validated before anything runs.
    resolved = validate(wanted, by, counts, classes, expect, require, require_sites, snap)
    k, n = int(os.environ.get("UPMS_SHARD", "0")), int(os.environ.get("UPMS_SHARDS", "1"))
    if not (n >= 1 and 0 <= k < n):
        raise Invalid(f"shard {k} of {n}")
    selected = [by[w] for i, w in enumerate(wanted) if i % n == k]
    if not selected:
        raise Invalid(f"shard {k + 1} of {n} selects no mutant")
    if os.environ.get("UPMS_VALIDATE_ONLY") == "1":    # preflight: validate the campaign, run nothing
        print(f"VALID: campaign of {len(wanted)} mutants; shard {k + 1} of {n}: {len(selected)}; snapshot "
              f"{snap_whole} ({len(rels)} files); registry {registry_sha}; selection {select_sha}; bindings {expect_sha}",
              flush=True)
        set_status(out, "VALID")
        return EXIT_PASS
    print(f"{len(selected)} mutants selected (campaign {len(wanted)}); {sum(map(len, classes.values()))} runnable "
          f"test identities; snapshot {snap_whole[:16]} ({len(rels)} files)", flush=True)
    pg = subprocess.run([os.path.join(os.environ.get("UPMS_PG_BIN", ""), "postgres"), "-V"],
                        capture_output=True, text=True).stdout.strip() if os.environ.get("UPMS_PG_BIN") else "no UPMS_PG_BIN"
    rows, tally = [], collections.Counter()
    # 5. Matched controls: each distinct set of selected identities, unmutated, from a snapshot overlay.
    controls = {}
    for label, finding, rel, edits, intended in selected:
        modules = resolved[label]
        if modules in controls:
            continue
        work = tempfile.mkdtemp(prefix="upmsctl")
        try:
            shutil.copytree(os.path.join(snap, "src"), os.path.join(work, "src"), ignore=shutil.ignore_patterns("__pycache__"))
            ov = overlay_digest(work)
            log = os.path.join(logs, f"control_{len(controls)}.log")
            code, _output, root = run_suite(os.path.join(work, "src"), modules, log)
            controls[modules] = {"ok": code == 0, "n": len(controls), "code": code, "overlay": ov, "log": sha(log), "root": root}
            print(f"control {len(controls) - 1} {'passed' if code == 0 else 'FAILED'}: {', '.join(modules)}", flush=True)
        finally:
            shutil.rmtree(work, ignore_errors=True)
    # 6. Mutants, each from its own overlay of the snapshot.
    overlays = {}
    for i, (label, finding, rel, edits, intended) in enumerate(selected, 1):
        edit_digest = hashlib.sha256(repr(edits).encode()).hexdigest()[:12]
        bound = expect.get(label)
        modules = resolved[label]
        if not controls[modules]["ok"]:
            rows.append((label, finding, rel, edit_digest, intended, modules, [], 0, "uncontrolled"))
            tally["uncontrolled"] += 1
            print(f"[{i}/{len(selected)}] {label}: uncontrolled", flush=True)
            continue
        work = tempfile.mkdtemp(prefix="upmsmut")
        try:
            shutil.copytree(os.path.join(snap, "src"), os.path.join(work, "src"), ignore=shutil.ignore_patterns("__pycache__"))
            egress_mutant = rel.startswith("../tools/egress/")
            tools_mutant = rel.startswith("../tools/") and not egress_mutant
            if egress_mutant:
                shutil.copytree(os.path.join(snap, "tools", "egress"), os.path.join(work, "tools", "egress"),
                                ignore=shutil.ignore_patterns("__pycache__"))
            if tools_mutant:
                shutil.copytree(os.path.join(snap, "tools"), os.path.join(work, "tools"),
                                ignore=shutil.ignore_patterns("__pycache__"))
            if rel.startswith("../tests/") or tools_mutant:
                shutil.copytree(os.path.join(snap, "tests"), os.path.join(work, "tests"),
                                ignore=shutil.ignore_patterns("__pycache__", "review_mutants_result_*"))
            path = os.path.join(work, "src", rel)
            text = open(path).read()
            original = hashlib.sha256(text.encode()).hexdigest()
            if any(text.count(a) != 1 for a, _b in edits):
                raise RuntimeError(f"{label}: an anchor changed between validation and its overlay")
            for a, b in edits:
                text = text.replace(a, b, 1)
            with open(path, "w") as f:
                f.write(text)
            ov = overlay_digest(work)
            log = os.path.join(logs, label + ".log")
            code, output, root = run_suite(os.path.join(work, "src"), modules, log)
            overlays[label] = {"file": (original[:16], hashlib.sha256(text.encode()).hexdigest()[:16]),
                               "overlay": ov, "log": sha(log), "root": root}
            blocks = failures(output)
            run = set(modules)
            mine = [b for b in blocks if f"{b[5]}.{b[1]}" in run]

            def meets(b):
                if bound is None:
                    return True
                return ((bound.get("kind") in (None, b[0]))
                        and (bound.get("class") is None or b[5] == bound["class"])
                        and (bound.get("where") is None or (b[3] is not None and ":".join(b[3]) == bound["where"]))
                        and (bound.get("exc") is None or re.search(bound["exc"], b[4]) is not None)
                        and (bound.get("subtest") is None or re.search(bound["subtest"], b[2]) is not None))
            hit = [b for b in mine if meets(b)]
            if code is None:
                outcome = "timeout"
            elif code == 0:
                outcome = "survived"
            elif any(b[0] == "FAIL" for b in hit):
                outcome = "killed"
            elif hit:
                outcome = "killed by bound error" if bound is not None else "killed by error"
            elif mine:
                outcome = "killed off-oracle" if bound is not None else "killed by error"
            else:
                outcome = "incidental"
            tally[outcome] += 1
            rows.append((label, finding, rel, edit_digest, intended, modules, mine, len(blocks) - len(mine), outcome))
            print(f"[{i}/{len(selected)}] {label}: {outcome}", flush=True)
        finally:
            shutil.rmtree(work, ignore_errors=True)

    # 7. End checks: the live inputs (re-read, not used), the snapshot, the account of every label.
    def end_digest(f, *args):
        try:
            return f(*args)
        except (Invalid, OSError) as e:
            return f"unreadable: {e}"

    def tree_end(root):
        return whole_digest(root, rels) if scope(root, exclude) == rels else "file set changed"
    after = {"runner": end_digest(sha, here), "selection": end_digest(sha, select_path),
             "bindings": end_digest(sha, expect_path), "src": end_digest(tree_digest, os.path.join(live, "src")),
             "tests": end_digest(tree_digest, os.path.join(live, "tests")), "tree": end_digest(tree_end, live),
             "head": git(live, "rev-parse", "HEAD")}
    held = after == pins
    snap_held = end_digest(tree_end, snap) == snap_whole
    accounted = [r[0] for r in rows] == [m[0] for m in selected]
    reasons = []
    if not rows:
        reasons.append("no mutant ran")
    if not accounted:
        reasons.append("selected labels unaccounted: "
                       + ", ".join(sorted(set(m[0] for m in selected) ^ set(r[0] for r in rows))))
    if not held:
        tally["inputs changed"] += 1
        reasons.append("live inputs changed: " + ", ".join(k for k in pins if pins[k] != after[k]))
    if not snap_held:
        tally["snapshot changed"] += 1
        reasons.append("the pinned snapshot changed during the run")
    bad = sorted(o for o in tally if o not in PASSING and o not in ("inputs changed", "snapshot changed"))
    if bad:
        reasons.append("outcomes not killed at their binding: " + ", ".join(f"{o} {tally[o]}" for o in bad))
    ok = not reasons

    def cell(s):
        return str(s).replace("|", "\\|").replace("\n", " ")
    repo = os.path.dirname(os.path.dirname(live))
    with open(out, "w") as f:
        f.write(f"# {os.environ.get('UPMS_RUN_TITLE', 'Mutant run')}\n\n")
        f.write(f"- Aggregate status: **{'PASS' if ok else 'FAIL'}** (at least one mutant, every selected label "
                f"accounted, every mutant killed at its binding, the live inputs and the snapshot unchanged: {ok})"
                f"{'' if ok else '; ' + '; '.join(reasons)}; inputs pinned at start {json.dumps(pins, sort_keys=True)}; "
                f"{'unchanged at end' if held else 'CHANGED at end: ' + json.dumps(after, sort_keys=True)}\n")
        f.write(f"- Pinned snapshot: `{snap}`, {len(rels)} files (top-level files, `src/`, `tests/`, `tools/`), "
                f"SHA-256 `{snap_whole}` (path, executable bit, length, bytes); registry `tests/review_mutants.py` "
                f"compiled from its snapshot bytes, SHA-256 `{registry_sha}`; snapshot "
                f"{'unchanged' if snap_held else 'CHANGED'} at end; every control and mutant ran from an overlay of it\n")
        f.write("- Matched controls (unmutated, this campaign, each from a snapshot overlay): "
                + "; ".join(f"control {c['n']} {'passed' if c['ok'] else 'FAILED'} ({len(m)} tests; overlay "
                            f"`{c['overlay'][:16]}`, log `{c['log'][:16]}`)"
                            for m, c in sorted(controls.items(), key=lambda x: x[1]["n"])) + "\n")
        f.write(f"- Time: {datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}\n")
        f.write(f"- Runner: `{os.path.relpath(here, repo)}` (SHA-256 `{runner_sha}`) over `tests/review_mutants.py`'s definitions and overlay rules\n")
        f.write(f"- Checkout: `{live}` HEAD `{head}`; working-tree status digest `{hashlib.sha256(dirty.encode()).hexdigest()[:16]}` "
                f"({len(dirty.splitlines())} changed paths) at start\n")
        f.write(f"- Selection: `{select_path}` (SHA-256 `{select_sha}`, hashed before parsing); "
                f"{os.environ.get('UPMS_SELECT_NOTE', '')}; campaign {len(wanted)} mutants, validated whole before any run; "
                f"shard {k + 1} of {n}: {len(selected)} mutants\n")
        f.write(f"- Bindings: `{expect_path or 'none'}` (SHA-256 `{expect_sha}`, hashed before parsing); required: {require}; "
                f"required keys: {', '.join(('class', 'kind', 'exc') + (('where',) if require_sites else ()))}; "
                f"class fully qualified; exc anchored with a literal prefix\n")
        f.write(f"- Source code (`src/**/*.py`, `*.sql`) SHA-256: `{pins['src']}`; tests (`tests/*.py`) SHA-256: "
                f"`{pins['tests']}` (the snapshot that ran)\n")
        f.write(f"- Environment: Python {platform.python_version()}, {pg}, test transport "
                f"{'TCP 127.0.0.1' if os.environ.get('UPMS_PG_TCP') == '1' else 'Unix socket'}"
                f"{'; test-load problems: ' + ', '.join(load_problems) if load_problems else ''}\n")
        f.write(f"- Control: {os.environ.get('UPMS_CONTROL_REF', 'recorded separately')}\n")
        f.write("- Tests run per mutant: exactly the qualified test identities of its intended tests; whole output per mutant in "
                f"`{logs}/<label>.log`\n")
        f.write(f"- Outcomes: {dict(sorted(tally.items()))}\n\n")
        f.write("| Mutant | Finding | File | Edits digest | Intended test | Tests run | Intended failures: kind, raising line, exception | Other failing tests | Outcome |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
        for label, finding, rel, dig, intended, modules, mine, others, outcome in rows:
            fl = "; ".join(f"{kind} `{cls}.{name}`{(' ' + sub) if sub else ''}"
                           f"{f' at {where[0]}:{where[1]}' if where else ''}: {exc}"
                           for kind, name, sub, where, exc, cls in mine) or "none"
            if expect.get(label):
                fl += f" [bound: {json.dumps(expect[label], sort_keys=True)}]"
            ov = overlays.get(label)
            dig = f"{dig}; file {ov['file'][0]} to {ov['file'][1]}; overlay {ov['overlay'][:16]}" if ov else dig
            f.write(f"| `{label}` | {cell(finding)} | `{rel}` | `{dig}` | {', '.join(f'`{t}`' for t in intended)} | "
                    f"{', '.join(f'`{m}`' for m in modules)} | {cell(fl)} | {others} | **{outcome}** |\n")
        f.write("\nOverlay and log SHA-256 (overlay: every file of the runnable overlay; tests root: the overlay's own "
                "`tests/` or the snapshot's):\n\n| Run | Overlay SHA-256 | Tests root | Log SHA-256 |\n| --- | --- | --- | --- |\n")
        for m, c in sorted(controls.items(), key=lambda x: x[1]["n"]):
            f.write(f"| control {c['n']} | `{c['overlay']}` | {c['root']} | `{c['log']}` |\n")
        for label, o in overlays.items():
            f.write(f"| `{label}` | `{o['overlay']}` | {o['root']} | `{o['log']}` |\n")
        f.write("\nEquivalent mutants (cannot be killed):\n\n")
        for label, finding, reason in getattr(rm, "EQUIVALENT", []):
            f.write(f"- `{label}` ({finding}): {reason}\n")
    if os.environ.get("UPMS_KEEP_SNAPSHOT", "1") == "0":
        shutil.rmtree(snap, ignore_errors=True)
    print("outcomes:", dict(tally), "aggregate:", "PASS" if ok else "FAIL", flush=True)
    set_status(out, "PASS" if ok else "FAIL")
    return EXIT_PASS if ok else EXIT_FAIL


def entry(argv):
    if len(argv) != 2:
        print("usage: mutdriver_merged6.py <out.md>", file=sys.stderr)
        return EXIT_INVALID
    out = argv[1]
    try:
        set_status(out, "RUNNING")
    except OSError as e:
        print(f"INVALID: cannot write {out}.status ({e})", file=sys.stderr)
        return EXIT_INVALID
    try:
        return main(out)
    except Invalid as e:
        print(f"INVALID: {e}", flush=True)
        set_status(out, f"INVALID\n{e}")
        return EXIT_INVALID
    except BaseException as e:                       # noqa: BLE001  (a crash is never a result)
        traceback.print_exc()
        set_status(out, f"ERROR\n{type(e).__name__}: {e}")
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(entry(sys.argv))
