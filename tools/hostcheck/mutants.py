"""Planted mutants for the host check's unit tests (evidence HC-1(a)).

Each mutant changes one decision in a temporary copy of upms_hostcheck.py and runs
the unit tests against it.

- The unchanged checker must first pass through the same assembly and invocation (the
  control).
- A small runner placed in each package records, for every failure, its kind, whether it
  happened in the test's body, its exception, its call path through the test module, its
  subtest, and where. Whether a failure is in the body is read from its traceback: it runs
  through the test method itself and, inward of it, through no unittest machinery but the
  assertion helpers (so setup, teardown, cleanups, and unittest's own handling of a test
  part's exception, at any nesting, are never the body). A hang is placed the same way, from
  the stacks faulthandler writes just before the timeout: the thread running the test method
  must be inside a checker call made from it, with no unittest machinery in between.
- A mutant is caught only when the whole suite loaded and ran as many tests as the
  control, a behavioral test failed or raised inside its own body, and that same failure
  (test, kind, exception, call path through the test module and subtest; failures sharing
  that fingerprint are not told apart) recurs when the failing tests are rerun alone against the
  mutant while the same test's body runs to its end when they are rerun alone against the
  unchanged checker; both reruns must run exactly the failing tests, and both are
  recorded; a hang also counts as caught. Every run starts from freshly created
  directories for everything the runner gives the tests (the package, TMPDIR, CODEX_HOME
  and CLAUDE_CONFIG_DIR), so state a test leaves there cannot carry into the next run; the
  two reruns then differ only in the checker's bytes, provided the tests keep no state
  elsewhere (outside those directories) and the host does not change between the runs. A
  catch is differential evidence under that assumption, not proof of causation.
- Anything else that fails is a harness failure, never a catch: a module that fails to
  load, a different test count, a failure only in setup or teardown or only of the
  matrix test, or a body failure that does not recur, or whose test body does not run to
  its end against the unchanged checker.
- Before the mutants, the classifier is checked on thirty-four packages whose answer is known
  (among them setup, teardown, skip-then-teardown and one-time and permanent fixture
  failures, a skipped subtest whose description would stall if formatted (not caught,
  since nothing formats it), a recurring body fault whose unchanged-checker rerun fails in setup, a skipped
  comparison, and a one-time fixture failure, or a failing subtest, that a different failure
  of the same test and exception replaces in the rerun, also through one shared assertion
  helper, and a fixture fault carried into a rerun by state left in an outer directory,
  which must be harness failures;
  stalls in setup, in unittest's own handling of an exception (a skip whose reason stalls,
  raised by the body, by a cleanup the body runs, or inside a subtest), a new exception
  raised inside that handling,
  or in a body that also stalls unchanged, and failing subtests in setup,
  teardown, a cleanup or a cleanup the body runs itself, also harness failures; and a real mutant, a real mutant with a teardown failure, a failing
  subtest, a checker exception and a genuine hang, also after a cleanup the body ran and
  after a completed subtest, which must be caught); the run stops if
  any is misclassified.

Run from this directory: python3 -B mutants.py   (a few minutes; writes only to a temporary directory)
"""
import json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'upms_hostcheck.py')).read()
M = tempfile.mkdtemp(prefix='hcmut')
muts = [
 ('if key and devname_of(h, key).startswith("zram"):', 'if os.path.basename(name).startswith("zram"):', 'zram by basename'),
 ('if kind == "file":', 'if kind == "file" and not os.path.basename(name).startswith("zram"):', 'file named zram skips file branch'),
 ('            if len(kids) > 1:\n                return None', '            if len(kids) > 1:\n                return kids[0]', 'ambiguous stack picks first'),
 ('    cur = top(roots[0], "/")', '    return max(((e[2], e[3], e[4]) for e in ents if real == e[2] or real.startswith(e[2].rstrip("/") + "/")), key=lambda x: len(x[0]))', 'longest prefix, first wins'),
 ('real = os.path.realpath(path, strict=True)', 'real = os.path.realpath(path)', 'non-strict resolution'),
 ('if not state.split() or not set(state.split()) <= {"freeze", "standby", "mem", "disk"}:', 'if False:', 'empty state as OK'),
 ('elif kexec.strip() not in ("0", "1"):', 'elif False:', 'malformed kexec as OK'),
 ('        os.kill(pid, signal.SIGKILL)', '        pass', 'check process not ended'),
 ('    deadline = time.monotonic() + timeout  # counted', '    deadline = time.monotonic() + 3 * timeout  # counted', 'deadline too late'),
 ('            elif e == UNREADABLE:\n                unread.append(os.path.join(cur, mk))', '            elif False:\n                pass', 'unreadable marker ignored'),
 ('admins.update(r[0] for r in pw if int(r[3]) in gids)', 'pass', 'primary group dropped'),
 ('(searched: %s)" % ", ".join(p for p, _ in paths)', '" % ()', 'searched locations not listed'),
 ('sys.dont_write_bytecode = True  # first', 'sys.dont_write_bytecode = False  # first', 'bytecode allowed'),
 ('if stat.S_ISBLK(st.st_mode) else None', 'if True else None', 'non-block node accepted'),
 ('                if m and m["check"] not in results and time.monotonic() <= deadline:', '                if m and time.monotonic() <= deadline:', 'later duplicate result overrides'),
 ('    if level in (WARN, UNKNOWN) and not action:\n        raise', '    if False:\n        raise', 'actions not required'),
 ('"This looks for Timeshift, Déjà Dup and restic configuration only; other backups are not excluded."', '""', 'backup limitation dropped'),
 ('                if m and m["check"] not in results and time.monotonic() <= deadline:', '                if m and m["check"] not in results:', 'acceptance not checked after validation'),
 ('                if skipping or len(line) > MAX_MESSAGE:', '                if skipping:', 'over-long message accepted'),
 ('    if not isinstance(fs, list) or not fs or len(fs) > MAX_FINDINGS:', '    if not isinstance(fs, list) or not fs:', 'over-full message accepted'),
 ('    except Exception:  # no thread for the wait', '    except ZeroDivisionError:  # no thread for the wait', 'reaper start failure unhandled'),
 ('    if state != COLLECTED:', '    if state != COLLECTED and len(results) < len(jobs):', 'pending noted only with a timeout'),
 ('    collect_uncollected()\n', '', 'uncollected processes never retried'),
 ('                except Exception:  # any failure to decode or check one message rejects that message only', '                except ValueError:', 'decoder failure aborts the report'),
 ('not re.fullmatch(r"-?[0-9]+", r[4])', 'not r[4].lstrip("-").isdigit()', 'priority with repeated signs accepted'),
 ('len(rparts) != 3 or', 'len(rparts) < 3 or', 'extra mount fields accepted'),
 ('    ok = rows and all(len(r) == width and', '    ok = rows and all(len(r) >= width and', 'extra account fields accepted'),
 ('    is_dm = uuid != ABSENT', '    is_dm = bool(text(uuid))', 'empty dm identity read as plain'),
 ('                    m = valid_result(json.loads(line))', '                    m = json.loads(line)', 'decoded messages not validated'),
 ('        if f["level"] in (WARN, UNKNOWN) and not f["action"]:\n            return None\n    return m', '    return m', 'message without action accepted'),
 ('        if f["check"] != m["check"] or f["level"] not in LEVELS or not f["summary"]:', '        if f["level"] not in LEVELS or not f["summary"]:', 'finding identity not matched to envelope'),
 ('            done, _ = os.waitpid(pid, os.WNOHANG)', '            done, _ = os.waitpid(pid, 0)', 'reaping holds the report'),
 ('        os.close(rfd); os.close(wfd)\n', '', 'descriptors leaked on fork failure'),
 ('    if not lines or lines[0].split() != ["Filename", "Type", "Size", "Used", "Priority"]:', '    if not lines or lines[0].split()[:2] != ["Filename", "Type"]:', 'truncated swap header accepted'),
 ('        if " - " not in l:   # every row must parse: a dropped row could hide the mount that matters\n            return "the mount table is not in the expected form"', '        if " - " not in l:\n            continue', 'malformed mount row skipped'),
 ('    pw, gr = read_table(h, "/etc/passwd", 7, (2, 3)), read_table(h, "/etc/group", 4, (2,))', '    pw, gr = read_table(h, "/etc/passwd", 7, ()), read_table(h, "/etc/group", 4, ())', 'account identifiers not validated'),
 ('            if key and devname_of(h, key) is None:', '            if False:', 'unestablished device name ignored'),
 ('    if any(m in relative for m in ("/session", "iscsi", "nvme-fabrics", "/rport-")):', '    if any(m in relative for m in ("/session", "iscsi")):', 'NVMe-oF and Fibre Channel paths treated as local'),
 ('    if part == "file":   # a partition: judged by the disk that holds it', '    if False:   # a partition: judged by the disk that holds it', 'partitions not followed to their disk'),
 ('        return network_block(h, m[2], seen) if m[1] in LOCAL_FS else UNKNOWN', '        return "local"', 'loop backing storage not examined'),
 ('        return "network" if t in ("tcp", "rdma", "fc") else "local" if t == "pcie" else UNKNOWN', '        return "network" if t in ("tcp", "rdma", "fc") else "local"', 'unrecognized NVMe transport taken as local'),
 ('        return "local" if all(r == "local" for r in results) else UNKNOWN', '        return "local"', 'unestablished slaves taken as local'),
 ('            out.append(finding("crash-dumps", WARN, "Crash dumps of user processes are kept by %s in %s"', '            out.append(finding("crash-dumps", INFO, "Crash dumps of user processes are kept by %s in %s"', 'stored user crash dumps only information'),
 ('            out.append(finding("crash-dumps", WARN, "Crash dumps of user processes are written as files named %r" % pattern,', '            out.append(finding("crash-dumps", INFO, "Crash dumps of user processes are written as files named %r" % pattern,', 'core files only information'),
 ('        if WARN in swap:\n            return [finding("hibernation", WARN,', '        if False:\n            return [finding("hibernation", WARN,', 'hibernation ignores unencrypted swap'),
 ('    if name.startswith(NETWORK_BLOCK):\n        return "network"', '    if False:\n        return "network"', 'network block device names ignored'),
 ('            where = network_block(h, dev)', '            where = "local"', 'device under a local file system not examined'),
 ('right.split(" ")   # the source may be empty', 'right.split()   # the source may be empty', 'empty mount source rejected'),
 ('            paths += [(os.path.join(h.env[var], sub), name) for sub in subs]', '            pass', 'relocated record roots ignored'),
 ('                  (".gemini/antigravity-cli/brain", "Antigravity")]', '                  ]', 'Antigravity transcripts not searched'),
 ('    if handler in ("/usr/lib/systemd/systemd-coredump", "/lib/systemd/systemd-coredump"):', '    if "systemd-coredump" in handler:', 'systemd-coredump identity matched by substring'),
 ('    if handler in ("/bin/false", "/usr/bin/false", "/bin/true", "/usr/bin/true"):', '    if os.path.basename(handler) in ("false", "true", "cat"):', 'discarding handlers matched by basename'),
 ('    relative = unroot(h, real)', '    relative = real', 'transport markers tested on absolute path'),
 ('"Swap %s is entirely on encrypted storage" % label, NULL_CIPHER_LIMIT', '"Swap %s is entirely on encrypted storage" % label', 'swap null-cipher limit omitted'),
 ('            return "local" if any(m in relative for m in markers) else UNKNOWN', '            return "local"', 'a disk name taken as its transport'),
 ('CRYPT_ENCRYPTING = {"LUKS1"', 'CRYPT_ENCRYPTING = {"INTEGRITY", "LUKS1"', 'integrity taken as encryption'),
 ('CRYPT_ENCRYPTING = {"LUKS1"', 'CRYPT_ENCRYPTING = {"VERITY", "LUKS1"', 'verity taken as encryption'),
 ('CRYPT_ENCRYPTING = {"LUKS1"', 'CRYPT_ENCRYPTING = {"SUBDEV", "LUKS1"', 'LUKS2 subdevices taken as encryption'),
 ('            return UNKNOWN          # a cryptsetup type this check does not know', '            return ENCRYPTED          # a cryptsetup type this check does not know', 'unknown cryptsetup types taken as encryption'),
 ('        return "yes"\n    if handler in ("/usr/lib/systemd/systemd-coredump", "/lib/systemd/systemd-coredump"):', '        return "no" if "enabled=0" in (text(h.read("/etc/default/apport")) or "") else "yes"\n    if handler in ("/usr/lib/systemd/systemd-coredump", "/lib/systemd/systemd-coredump"):', 'an unapplied apport setting taken as effective'),
 ('    if bad:   # the table is accepted only whole', '    if False:   # the table is accepted only whole', 'the swap table accepted in part'),
 ('        if parent == cur or cur == os.path.realpath(h.top):', '        if parent == cur:', 'the sync search ignores its boundary'),
 ('    bad = [r for r in rows if len(r) != 5 or not is_decimal(r[2]) or not is_decimal(r[3]) or not re.fullmatch(r"-?[0-9]+", r[4])]', '    bad = [r for r in rows if len(r) < 5]', 'swap row fields not validated'),
 ('    return UNKNOWN\n\n\ndef key_of_node', '    return "local"\n\n\ndef key_of_node', 'unrecognized device kinds taken as local'),
 ('NULL_CIPHER_LIMIT = (', 'NULL_CIPHER_LIMIT = "" if True else (', 'null-cipher statement emptied'),
 (' + (" " + NULL_CIPHER_LIMIT if any(NULL_CIPHER_LIMIT in f["detail"] for f in swap_findings) else "")', '', 'hibernation drops the null-cipher statement'),
 ('            if f["detail"]:\n                print', '            if f["detail"] and f["level"] != OK:\n                print', 'text report hides OK details'),
 ('        for n in (names if names != ABSENT else []):\n            paths.append((d + "/coredump.conf.d/" + n, True))', '        for n in (names if names != ABSENT else []):\n            if n.endswith(".conf") and not n.startswith("."):\n                paths.append((d + "/coredump.conf.d/" + n, True))', 'hidden or non-.conf drop-ins not read'),
 ('            paths.append((d + "/coredump.conf.d/" + n, True))', '            pass', 'drop-ins not read'),
 ('    for d in COREDUMP_DIRS:\n        paths.append', '    for d in COREDUMP_DIRS[:1]:\n        paths.append', 'only /etc configuration read'),
 ('        if names == UNREADABLE:\n            return None', '        if names == UNREADABLE:\n            continue', 'an unreadable drop-in directory ignored'),
 ('        t = h.read(path)\n        if t == UNREADABLE or (enumerated and t == ABSENT):\n            return None', '        t = h.read(path)\n        if t == UNREADABLE or (enumerated and t == ABSENT):\n            continue', 'an unreadable configuration file ignored'),
 ('t.replace("\\\\\\n", "").lower().splitlines()', 't.lower().splitlines()', 'continued lines not joined'),
 ('t.replace("\\\\\\n", "").lower().splitlines()', 't.replace("\\\\\\n", "").splitlines()', 'case not ignored'),
 ('        if storage_none and process_zero:\n            return UNKNOWN', '        if storage_none:\n            return UNKNOWN', 'Storage=none alone taken as possibly disabling'),
 ('        if storage_none and process_zero:\n            return UNKNOWN', '        if storage_none and process_zero:\n            return "no"', 'systemd-coredump reported as keeping nothing'),
 ('        storage_none = any("storage" in line and "none" in line for line in lines)', '        storage_none = "storage" in "".join(lines) and "none" in "".join(lines)', 'storage and none on different lines taken as disabling'),
 ('            elif kept in (UNKNOWN, UNREADABLE):', '            elif kept == UNKNOWN:', 'an unreadable systemd-coredump source reported as keeping dumps'),
 ('                if handler in where:\n                    pending +=', '                if False:\n                    pending +=', 'the false-alarm note dropped from the systemd-coredump warning'),
 ('        pattern = pattern.rstrip("\\n")', '        pattern = pattern.strip()', 'a crash pattern trimmed before its pipe character is judged'),
 ('        if t == UNREADABLE or (enumerated and t == ABSENT):', '        if t == UNREADABLE:', 'a listed drop-in that cannot be opened skipped'),
 ('out.append(finding("data-directory", INFO, "%s is on a local %s file system on a device presented', 'out.append(finding("data-directory", OK, "%s is on a local %s file system on a device presented', 'a disk presented as local reported OK'),
 ('"Where its blocks are physically stored is not examined: in a virtual machine, a disk the system sees as local (virtio, Xen, or an emulated SATA or SCSI disk) can be backed by network storage."', '""', 'the unexamined physical backing not stated'),
 ('        home = home if home is not None else self.env.get("HOME")', '        home = home if home is not None else os.path.expanduser("~")', 'an account lookup for the home directory'),
 ('        self.home = home if home and os.path.isabs(home) else None', '        self.home = home or None', 'a relative HOME accepted'),
 ('    if h.home is None:\n        out.append(finding("external-clients"', '    if False:\n        out.append(finding("external-clients"', 'an unknown home not reported by the client-record search'),
 ('    if h.home is None:\n        out.append(finding("external-backups"', '    if False:\n        out.append(finding("external-backups"', 'an unknown home not reported by the backup search'),
 ('    elif not unread and h.home is not None:', '    elif not unread:', 'no backup reported found without searching the home directory'),
 ('    key = normalize_devkey(key)\n    if key is None:\n        return UNKNOWN\n    seen = set() if seen is None else seen\n    if key in seen:\n        return UNKNOWN\n', '    seen = set() if seen is None else seen\n    if key in seen:\n        return UNKNOWN\n', 'a malformed device number followed by the encryption check'),
 ('    return isinstance(s, str) and re.fullmatch(r"[0-9]+", s) is not None', '    return isinstance(s, str) and s.isdigit()', 'non-ASCII digits accepted as numbers'),
 ('re.fullmatch(r"[0-7]{3}", s[i + 1:i + 4])', 's[i + 1:i + 4].isdigit()', 'a mount-point escape decoded from non-octal digits'),
 ('            gids.add(int(r[2])); admins.update', '            gids.add(r[2]); admins.update', 'group numbers compared by spelling'),
 ('    me = next((r[0] for r in pw if int(r[2]) == uid), None)', '    me = next((r[0] for r in pw if r[2] == str(uid)), None)', 'the caller recognized by the spelling of its uid'),
 ('    return "%d:%d" % tuple(int(x) for x in v.split(":")) if is_devkey(v) else None', '    return v if is_devkey(v) else None', 'device numbers compared by spelling'),
]


ASSETS = ('test_upms_hostcheck.py', 'TEST_MATRIX.md')  # everything the tests need besides the checker
MATRIX_TEST = 'test_matrix_names_real_tests'
HANG = 30  # seconds a single-test rerun may take before it counts as hung

# R27-04: relocated record roots holding records are set in every run's environment, so a
# fixture that inherits the real environment fails the control instead of passing by luck
OUTER = {}
for var, sub in (('CODEX_HOME', 'sessions'), ('CLAUDE_CONFIG_DIR', 'projects')):
    OUTER[var] = os.path.join(M, 'outer-' + var.lower())
    os.makedirs(os.path.join(OUTER[var], sub), exist_ok=True)
OUTER['TMPDIR'] = os.path.join(M, 'Dropbox', 'iscsi', 'session1', 'rport-1', 'nvme-fabrics', 'ata1', 'usb1', 'virtio1', 'tmp')  # outer names must never supply sync or transport evidence
OUTER_SUBDIRS = {'CODEX_HOME': 'sessions', 'CLAUDE_CONFIG_DIR': 'projects', 'TMPDIR': ''}


def reset_outer():
    """SC34-EV-01: recreate every directory the runner gives the tests, empty but for the
    record folders, before each run, so no state a test leaves there reaches the next run."""
    for var, sub in OUTER_SUBDIRS.items():
        shutil.rmtree(OUTER[var], ignore_errors=True)
        os.makedirs(os.path.join(OUTER[var], sub) if sub else OUTER[var])


reset_outer()

# Placed in each package: runs the suite, or the tests named on its command line, and
# records for every failure its kind, whether its traceback places it in the test's body,
# its exception, its fingerprint and the last traceback lines; for a hang, the stacks.
RUNNER = r"""
import faulthandler, json, os, sys, traceback, unittest
# SC37-EV-01: where a failure or a hang happened is read from the stack itself, not from
# phase marks the runner keeps: a failure is in a test's body only when its traceback runs
# through the test method and, inward of it, through no unittest machinery but its assertion
# helpers. For a hang, faulthandler writes every thread's stack just before the timeout.
faulthandler.dump_traceback_later(float(os.environ['UPMS_DUMP_AFTER']), file=open('stacks.txt', 'w'))
CASE = unittest.case.__file__
HELPERS = ('assert', 'fail', '_baseAssert', '_getAssertEqualityFunc', '_formatMessage', '_truncateMessage', '__exit__', 'handle', '_raiseFailure')
def from_body(method, frames):
    # (file, line, name) frames, outermost first -> the test-module lines from the test
    # method inward, or None when the method is not on the path or unittest's machinery
    # (other than its assertion helpers) lies inward of it
    k = next((n for n, f in enumerate(frames) if f[0].endswith('test_upms_hostcheck.py') and f[2] == method), None)
    if k is None or any(f[0] == CASE and not f[2].startswith(HELPERS) for f in frames[k:]):
        return None
    return [f[1] for f in frames[k:] if f[0].endswith('test_upms_hostcheck.py')]
started, completed, ran_ids, skipped = [], [], [], []
_body = unittest.TestCase._callTestMethod
def _body_run(self, method):
    started.append(self.id())
    with open('current', 'w') as f:
        f.write(self.id())   # which test a hang's stack belongs to
    r = _body(self, method)
    completed.append(self.id())   # the method returned normally
    return r
unittest.TestCase._callTestMethod = _body_run
out = []
class Result(unittest.TextTestResult):
    def startTest(self, test):
        ran_ids.append(test.id()); super().startTest(test)
    def _rec(self, test, kind, err, sub=''):
        frames = [(f.filename, f.lineno, f.name) for f in traceback.extract_tb(err[2])]
        method = getattr(test, '_testMethodName', None)
        out.append({'test': method or str(test), 'id': test.id(),
                    # the fingerprint: every test-module line on the path (SC33-EV-01) and the subtest
                    'path': [f[1] for f in frames if f[0].endswith('test_upms_hostcheck.py')] or None, 'sub': sub,
                    'body': method is not None and from_body(method, frames) is not None,
                    'class': type(test).__module__ + '.' + type(test).__name__, 'kind': kind,
                    'exception': err[0].__name__,
                    'where': ''.join(traceback.format_exception(*err)[-2:]).strip()[-300:]})
    def addFailure(self, test, err):
        self._rec(test, 'FAIL', err); super().addFailure(test, err)
    def addError(self, test, err):
        self._rec(test, 'ERROR', err); super().addError(test, err)
    def addSkip(self, test, reason):
        owner = getattr(test, 'test_case', test)   # a skipped subtest is reported with the subtest
        skipped.append(owner.id())
        super().addSkip(test, reason)
    def addSubTest(self, test, subtest, err):
        if err is not None:
            self._rec(test, 'FAIL' if issubclass(err[0], test.failureException) else 'ERROR', err, subtest._subDescription())
        super().addSubTest(test, subtest, err)
names = sys.argv[1:] or ['test_upms_hostcheck']
suite = unittest.defaultTestLoader.loadTestsFromNames(names)
res = unittest.TextTestRunner(resultclass=Result, verbosity=0).run(suite)
faulthandler.cancel_dump_traceback_later()
# a method that returned completed cleanly only without a failure or error in its body and
# without any skip (R31-03); a teardown or cleanup failure afterwards does not undo that
failed = {f['id'] for f in out if f['body']} | set(skipped)
json.dump({'ran': res.testsRun, 'ids': ran_ids, 'started': started, 'completed': [t for t in completed if t not in failed], 'skipped': skipped, 'failures': out}, open('outcomes.json', 'w'))
sys.exit(0 if res.wasSuccessful() else 1)
"""

import re, unittest.case
CASE = unittest.case.__file__   # the same interpreter runs the packages
HELPERS = ('assert', 'fail', '_baseAssert', '_getAssertEqualityFunc', '_formatMessage', '_truncateMessage', '__exit__', 'handle', '_raiseFailure')


def hang_site(w):
    """Where a hung run stopped, from the stacks faulthandler wrote just before the timeout:
    {'id', 'path'} when the thread running a test method was inside a checker call made from
    that method with no unittest machinery (other than assertion helpers) in between, else
    {'why'}. 'path' is the test-module lines from the method inward."""
    try:
        cur = open(os.path.join(w, 'current')).read().strip()
        dump = open(os.path.join(w, 'stacks.txt')).read()
    except OSError:
        return {'why': 'no stack was written'}
    for block in re.split(r'\n(?=(?:Current thread|Thread) 0x)', dump):
        frames = [m.groups() for m in re.finditer(r'^  File "(.*)", line (\d+) in (.*)$', block, re.M)][::-1]
        k = next((n for n in range(1, len(frames)) if frames[n - 1][0] == CASE and frames[n - 1][2] == '_callTestMethod'), None)
        if k is None:
            continue
        inner = frames[k:]
        if not inner[0][0].endswith('test_upms_hostcheck.py'):
            return {'why': 'the running test method is not in the test module'}
        if any(f[0] == CASE and not f[2].startswith(HELPERS) for f in inner):
            return {'why': 'unittest machinery is inward of %s' % inner[0][2]}
        if not any(f[0].endswith(os.sep + 'upms_hostcheck.py') for f in inner):
            return {'why': '%s was not inside a checker call' % inner[0][2]}
        if not cur.endswith('.' + inner[0][2]):
            return {'why': 'the stack does not match the running test'}
        return {'id': cur, 'path': [int(f[1]) for f in inner if f[0].endswith('test_upms_hostcheck.py')]}
    return {'why': 'no thread was running a test method'}


def suite(code, assets=ASSETS, tests=None, only=(), env=None, limit=60):
    """Assemble a package with `code` as the checker (and `tests` in place of the test
    module, for the classifier checks) and run it, or only the test ids in `only`:
    (exit status or None when hung, the recorded outcome or None, the output)."""
    reset_outer()
    w = os.path.join(M, 'w'); shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
    for f in assets:
        shutil.copy(os.path.join(here, f), w)
    if tests is not None:
        open(os.path.join(w, 'test_upms_hostcheck.py'), 'w').write(tests)
    open(os.path.join(w, 'upms_hostcheck.py'), 'w').write(code)
    open(os.path.join(w, '_run.py'), 'w').write(RUNNER)
    log = open(os.path.join(M, 'log'), 'w+')
    p = subprocess.Popen([sys.executable, '-B', '_run.py'] + list(only), cwd=w, stdout=log, stderr=subprocess.STDOUT,
                         start_new_session=True, env=dict(os.environ, **OUTER, UPMS_DUMP_AFTER=str(limit - 3), **(env or {})))
    try:
        rc = p.wait(timeout=limit)
    except subprocess.TimeoutExpired:
        rc = None
    finally:
        try:
            os.killpg(p.pid, 9)  # also any check process a hung mutant left behind
        except ProcessLookupError:
            pass
        p.wait()
    log.seek(0); out = log.read(); log.close()
    try:
        rec = json.load(open(os.path.join(w, 'outcomes.json')))
    except (OSError, ValueError):
        rec = None
    if rc is None:   # hung: where it stopped, from the stacks written before the timeout
        rec = {'hung_at': hang_site(w)}
    return rc, rec, out


def body_failures(rec):
    """Each body failure of a behavioral test (its traceback runs through the test method
    and, inward of it, through no unittest machinery but its assertion helpers), as its fingerprint (test id, kind, exception,
    call path through the test module, subtest). A failure with no test-module frame cannot
    be fingerprinted, so it is never taken to recur. The fingerprint does not tell apart two
    failures raised at the same call path in the same subtest, such as successive passes of
    one loop without subtests; the claim is limited to that (SC32-EV-01, SC33-EV-01)."""
    return {(f['id'], f['kind'], f['exception'], tuple(f['path']), f['sub']) for f in rec['failures']
            if f['body'] and f['test'] != MATRIX_TEST and f['path']}


def classify(rc, rec, control_ran, code, assets=ASSETS, tests=None):
    """'pass', 'caught', 'caught (hung)' or 'harness: <why>'. A failure is a catch only when
    the whole suite loaded and ran as many tests as the control, a test other than the
    matrix test failed or raised inside its own body (not in setup or teardown), and that
    body failure is attributed to the mutation: rerun alone it recurs against the mutant,
    and the same test's body runs to its end against the unchanged checker. Both reruns
    must run exactly the failing tests, each from freshly reset directories (see
    reset_outer), so they differ only in the checker's bytes unless a test keeps state
    outside those directories or the host changes between runs (SC34-EV-01).
    The recurrence must have the same fingerprint (test, kind, exception, call path through
    the test module, and subtest); failures with one fingerprint, such as successive passes
    of a loop without subtests, are not told apart."""
    if rc is None:
        # SC28-EV-01, SC37-EV-01: a hang is a catch only when the stack written before the
        # timeout shows a checker call made from a behavioral test's method, that test alone
        # hangs again the same way against the mutant, and against the unchanged checker its
        # method runs to its end without failure, error or skip
        at = (rec or {}).get('hung_at') or {'why': 'no stack was written'}
        if 'why' in at or at['id'].endswith('.' + MATRIX_TEST):
            return 'harness: a timeout not attributed to a checker call from a behavioral test body (%s)' % at.get('why', 'the matrix test')
        rc2, again, _ = suite(code, assets, tests, [at['id']], limit=HANG)
        rc3, base, _ = suite(src, assets, tests, [at['id']], limit=HANG)
        if rc2 is not None or (again or {}).get('hung_at') != at:
            return 'harness: the timeout in %s does not recur the same way when the test is rerun alone against the mutant' % at['id'].split('.')[-1]
        if rc3 is None or base is None or at['id'] not in base.get('completed', []):
            return 'harness: %s does not run to its end against the unchanged checker either' % at['id'].split('.')[-1]
        RERUNS.append({'mutant': 'hung again in a checker call from %s at test lines %s' % (at['id'].split('.')[-1], at['path']), 'unchanged': summary(base)})
        return 'caught (hung) by %s' % at['id'].split('.')[-1]
    if rec is None:
        return 'harness: no outcome was recorded'
    if rc == 0 and not rec['failures']:
        return 'pass'
    fs = rec['failures']
    if any('_FailedTest' in f['class'] or f['class'].startswith('unittest.') for f in fs):
        return 'harness: a module failed to load'
    if rec['ran'] != control_ran:
        return 'harness: %s tests ran, the control ran %s' % (rec['ran'], control_ran)
    if not fs:
        return 'harness: the run failed without a recorded test failure'
    body = sorted(body_failures(rec))
    ids = sorted({b[0] for b in body})
    if not body:
        return 'harness: no failure inside a behavioral test body (%s)' % ', '.join(sorted(set('%s %s' % (f['test'], 'in its body' if f['body'] else 'outside its body') for f in fs)))
    rc2, again, _ = suite(code, assets, tests, ids)
    rc3, base, _ = suite(src, assets, tests, ids)
    for what, r, rec2 in (('mutant', rc2, again), ('unchanged checker', rc3, base)):
        if r is None or rec2 is None:
            return 'harness: the rerun against the %s did not complete' % what
        if sorted(rec2['ids']) != ids or any('_FailedTest' in f['class'] or f['class'].startswith('unittest.') for f in rec2['failures']):
            return 'harness: the rerun against the %s did not run exactly the failing tests' % what
    RERUNS.append({'mutant': summary(again), 'unchanged': summary(base)})
    # the negative comparison counts only where the unchanged checker's body ran to its end
    caused = [b for b in body if b in body_failures(again) and b[0] in base['completed']]
    if not caused:
        return 'harness: no body failure recurs, with the same fingerprint (kind, exception, call path and subtest), against the mutant while the same test body completes against the unchanged checker'
    return 'caught by %s' % ', '.join(sorted({b[0].split('.')[-1] for b in caused}))


RERUNS = []  # the reruns behind the latest classification, kept for the record


def summary(rec):
    short = lambda t: t.split('.')[-1]
    return 'ran %d; bodies started %s, completed %s; failures %s' % (
        rec['ran'], [short(t) for t in rec['started']], [short(t) for t in rec['completed']],
        ['%s %s %s (%s at %s%s)' % (f['test'], f['kind'], 'in its body' if f['body'] else 'outside its body', f['exception'], f.get('path'), ' ' + f['sub'] if f.get('sub') else '') for f in rec['failures']] or 'none')


def described(rec):
    return '; '.join('%s %s %s (%s at %s%s: %s)' % (f['test'], f['kind'], 'in its body' if f['body'] else 'outside its body', f['exception'], f.get('path'), ' ' + f['sub'] if f.get('sub') else '', f['where'].splitlines()[-1][:120] if f['where'] else '') for f in rec['failures'])


# the unchanged checker must pass through exactly the same assembly and invocation
rc, rec, out = suite(src)
if rc != 0 or not rec or rec['failures']:
    print('HARNESS: the unchanged checker does not pass in the mutant package; no mutant is scored')
    print(out[-3000:])
    sys.exit(2)
control_ran = rec['ran']
print('control: unchanged checker passes (%d tests)' % control_ran)

# the classifier itself is checked on packages whose right answer is known
tests_src = open(os.path.join(here, 'test_upms_hostcheck.py')).read()
first = muts[0]
target = 'test_zram_identified_by_number_not_name'  # the test that catches the first mutant
def inject(anchor, code):
    assert tests_src.count(anchor) == 1, anchor
    return tests_src.replace(anchor, anchor + code)
setup_a = '        self.root = tempfile.mkdtemp(prefix="hcroot")\n'
teardown_a = '    def tearDown(self):\n'
body_a = '    def %s(self):\n' % target
when = '        if self._testMethodName == %r:\n' % target
fault = lambda what: when + '            raise OSError("simulated: %s")\n' % what
setup_fails = tests_src.replace(setup_a, fault('no temporary directory') + setup_a)
teardown_fails = inject(teardown_a, fault('cleanup failed'))
skip_then_teardown = inject(teardown_a, fault('cleanup failed')).replace(body_a, body_a + '        self.skipTest("simulated skip")\n')
fixture_once = inject(body_a, '        if os.environ.get("UPMS_FAULT_ONCE"):\n            raise OSError("simulated: fixture write failed once")\n')
fixture_always = inject(body_a, '        raise OSError("simulated: fixture write always fails")\n')
# only the injected subtest can tell the marked variant from the unchanged checker
sub_check = '            with self.subTest(stage="fixture"):\n                self.assertFalse(hasattr(hc, "UPMS_VARIANT"))\n'
setup_subtest = tests_src.replace(setup_a, when + sub_check + setup_a)
teardown_subtest = inject(teardown_a, when + sub_check)
cleanup_subtest = tests_src.replace(setup_a, when + '            def _upms_check():\n                with self.subTest(stage="cleanup"):\n                    self.assertFalse(hasattr(hc, "UPMS_VARIANT"))\n            self.addCleanup(_upms_check)\n' + setup_a)
# R31-02: the body itself runs a cleanup whose subtest fails; the phase is cleanup, not body
early_cleanup_subtest = inject(body_a, '        def _upms_check():\n            with self.subTest(stage="cleanup"):\n                self.assertFalse(hasattr(hc, "UPMS_VARIANT"))\n        self.addCleanup(_upms_check)\n        self.doCleanups()\n')
# R31-03: against the unchanged checker the comparison subtest is skipped and the body returns
skipped_comparison = inject(body_a, '        with self.subTest(stage="comparison"):\n            if not hasattr(hc, "UPMS_VARIANT"):\n                self.skipTest("comparison was not exercised")\n            self.fail("fixture fault")\n')
# SC32-EV-01: an assertion fixture fault once, then the mutant's own assertion (same exception) in the rerun
fixture_assert_once = inject(body_a, '        if os.environ.get("UPMS_FAULT_ONCE"):\n            self.fail("simulated fixture assertion failed before checker")\n')
# SC32-EV-01: one subtest fails in the first run, a different subtest at the same line in the rerun
subtest_swap = inject(body_a, '        for stage in ("fixture", "check"):\n            with self.subTest(stage=stage):\n                self.assertFalse(hasattr(hc, "UPMS_VARIANT") and stage == ("fixture" if os.environ.get("UPMS_FAULT_ONCE") else "check"))\n')
# SC33-EV-01: the fixture fault and the mutant's own failure both pass through one shared helper
tb0 = tests_src.index(body_a); tb1 = tests_src.index('\n    def ', tb0 + 1)
helper_body = tests_src[tb0:tb1].replace('        self.assertEqual(', '        check_equal(').replace(body_a, body_a + '        def check_equal(actual, expected):\n            self.assertEqual(actual, expected)\n        if os.environ.get("UPMS_FAULT_ONCE"):\n            check_equal("fixture unavailable", "fixture ready")\n', 1)
assert helper_body.count('check_equal(') >= 4
helper_collision = tests_src[:tb0] + helper_body + tests_src[tb1:]
# SC35-EV-01: the body raises a skip whose reason stalls while unittest records it, after the body
slow_skip = inject(body_a, '        if hasattr(hc, "UPMS_VARIANT"):\n            class SlowSkip(unittest.SkipTest):\n                def __str__(self):\n                    time.sleep(600)\n                    return "fixture unavailable"\n            raise SlowSkip()\n')
# SC36-EV-01: the same stall while unittest handles a skip raised by a cleanup the body runs,
# and by a subtest inside the body; and a genuine hang after a normally completed cleanup
slow_skip_cls = '            class SlowSkip(unittest.SkipTest):\n                def __str__(self):\n                    time.sleep(600)\n                    return "unavailable"\n'
slow_cleanup_skip = inject(body_a, '        if hasattr(hc, "UPMS_VARIANT"):\n' + slow_skip_cls + '            def cleanup():\n                raise SlowSkip()\n            self.addCleanup(cleanup)\n            self.doCleanups()\n')
slow_subtest_skip = inject(body_a, '        if hasattr(hc, "UPMS_VARIANT"):\n' + slow_skip_cls + '            with self.subTest(stage="skip"):\n                raise SlowSkip()\n')
hang_a = '    def test_next_run_does_not_wait_for_a_still_pending_process(self):\n'
assert tests_src.count(hang_a) == 1, hang_a
hang_after_cleanup = tests_src.replace(hang_a, hang_a + '        self.addCleanup(lambda: None)\n        self.doCleanups()\n')
# SC37-EV-01: a subtest whose description stalls while it is formatted; a cleanup skip whose
# formatting raises a new exception inside unittest's handling; a genuine hang after a subtest
slow_repr_subtest = inject(body_a, '        if hasattr(hc, "UPMS_VARIANT"):\n            class SlowRepr:\n                def __repr__(self):\n                    time.sleep(600)\n                    return "unavailable"\n            with self.subTest(stage=SlowRepr()):\n                raise unittest.SkipTest("fixture unavailable")\n')
broken_cleanup_skip = inject(body_a, '        if hasattr(hc, "UPMS_VARIANT"):\n            class BrokenSkip(unittest.SkipTest):\n                def __str__(self):\n                    if not getattr(self, "format_failed", False):\n                        self.format_failed = True\n                        raise RuntimeError("skip formatting failed")\n                    return "cleanup unavailable"\n            def cleanup():\n                raise BrokenSkip()\n            self.addCleanup(cleanup)\n            self.doCleanups()\n')
hang_after_subtest = tests_src.replace(hang_a, hang_a + '        with self.subTest(stage="ready"):\n            pass\n')
# SC34-EV-01: a fixture fault that arms a marker in an outer directory and fires once more
# from it, scored against a checker whose only change is a comment
stateful_fixture = inject(body_a, '        marker = os.path.join(os.environ["CODEX_HOME"], "classifier-transient")\n        if os.environ.get("UPMS_FAULT_ONCE"):\n            with open(marker, "w") as stream:\n                stream.write("armed")\n            fault = True\n        else:\n            fault = os.path.exists(marker)\n            if fault:\n                os.unlink(marker)\n        if fault:\n            raise OSError("simulated fixture unavailable")\n')
body_subtest = inject(body_a, '        with self.subTest(stage="body"):\n            self.assertFalse(hasattr(hc, "UPMS_VARIANT"))\n')
setup_stall = tests_src.replace(setup_a, when + '            time.sleep(600)\n' + setup_a)        # stalls before the checker is called
body_stall = inject(body_a, '        time.sleep(600)\n')                                             # stalls with any checker
# the body fault recurs under a marked variant, and under the unchanged checker setup fails, so its body never runs
baseline_setup_fails = fixture_always.replace(setup_a, '        if self._testMethodName == %r and not hasattr(hc, "UPMS_VARIANT"):\n            raise OSError("simulated: no temporary directory for the baseline")\n' % target + setup_a)
variant = src + '\nUPMS_VARIANT = 1\n'

mutant = src.replace(first[0], first[1], 1)
checks = [
    ('a module import failure (unittest names it _FailedTest)', 'import upms_no_such_module\n' + src, ASSETS, None, None, 'harness'),
    ('a syntax error in the checker', src + '\ndef (\n', ASSETS, None, None, 'harness'),
    ('a missing test asset (only the matrix test fails)', src, ('test_upms_hostcheck.py',), None, None, 'harness'),
    ('a setup failure before the checker is called, count kept', src, ASSETS, setup_fails, None, 'harness'),
    ('a teardown failure after the test passed, count kept', src, ASSETS, teardown_fails, None, 'harness'),
    ('a skipped body followed by a teardown failure', src, ASSETS, skip_then_teardown, None, 'harness'),
    ('a one-time fixture failure inside the body, unchanged checker', src, ASSETS, fixture_once, {'UPMS_FAULT_ONCE': '1'}, 'harness'),
    ('a one-time fixture failure inside the body, before the checker is called, with a mutant', mutant, ASSETS, fixture_once, {'UPMS_FAULT_ONCE': '1'}, 'harness'),
    ('a fixture failure inside the body that occurs with the unchanged checker too', mutant, ASSETS, fixture_always, None, 'harness'),
    ('a recurring body fixture failure whose unchanged-checker rerun fails in setup', variant, ASSETS, baseline_setup_fails, None, 'harness'),
    ('a genuine behavioral failure (%s)' % first[2], mutant, ASSETS, None, None, 'caught'),
    ('a genuine behavioral failure followed by a teardown failure', mutant, ASSETS, teardown_fails, None, 'caught'),
    ('a stall in setup, before the checker is called', src, ASSETS, setup_stall, None, 'harness'),
    ('a stall in a test body that also stalls with the unchanged checker', variant, ASSETS, body_stall, None, 'harness'),
    ('a stall in unittest\'s handling of a skip the body raised, after the body', variant, ASSETS, slow_skip, None, 'harness'),
    ('a genuine hang caused by a mutant (reaping holds the report)', src.replace('            done, _ = os.waitpid(pid, os.WNOHANG)', '            done, _ = os.waitpid(pid, 0)', 1), ASSETS, None, None, 'caught'),
    ('a genuine hang caused by a mutant after a cleanup the body ran normally', src.replace('            done, _ = os.waitpid(pid, os.WNOHANG)', '            done, _ = os.waitpid(pid, 0)', 1), ASSETS, hang_after_cleanup, None, 'caught'),
    ('a stall in unittest\'s handling of a skip raised by a cleanup the body runs', variant, ASSETS, slow_cleanup_skip, None, 'harness'),
    ('a stall in unittest\'s handling of a skip raised inside a subtest of the body', variant, ASSETS, slow_subtest_skip, None, 'harness'),
    ('a subtest whose description would stall if formatted, skipped (the runner formats nothing, so nothing stalls or is scored)', variant, ASSETS, slow_repr_subtest, None, 'pass'),
    ('a new exception raised while unittest handles a skip from a cleanup the body runs', variant, ASSETS, broken_cleanup_skip, None, 'harness'),
    ('a genuine hang caused by a mutant after a subtest that completed', src.replace('            done, _ = os.waitpid(pid, os.WNOHANG)', '            done, _ = os.waitpid(pid, 0)', 1), ASSETS, hang_after_subtest, None, 'caught'),
    ('a genuine behavioral failure inside a subtest (systemd-coredump identity matched by substring)', src.replace('    if handler in ("/usr/lib/systemd/systemd-coredump", "/lib/systemd/systemd-coredump"):', '    if "systemd-coredump" in handler:', 1), ASSETS, None, None, 'caught'),
    ('a failing subtest in setup, before the body', variant, ASSETS, setup_subtest, None, 'harness'),
    ('a failing subtest in teardown, after the body', variant, ASSETS, teardown_subtest, None, 'harness'),
    ('a failing subtest in a cleanup', variant, ASSETS, cleanup_subtest, None, 'harness'),
    ('a failing subtest in a cleanup the body runs itself (doCleanups)', variant, ASSETS, early_cleanup_subtest, None, 'harness'),
    ('a body failure whose unchanged-checker comparison skips a subtest and returns', variant, ASSETS, skipped_comparison, None, 'harness'),
    ('a one-time fixture assertion that the mutant\'s own assertion of the same exception replaces in the rerun', mutant, ASSETS, fixture_assert_once, {'UPMS_FAULT_ONCE': '1'}, 'harness'),
    ('a failing subtest that a different subtest of the same test replaces in the rerun', variant, ASSETS, subtest_swap, {'UPMS_FAULT_ONCE': '1'}, 'harness'),
    ('a one-time fixture failure that the mutant\'s own failure through the same shared helper replaces in the rerun', mutant, ASSETS, helper_collision, {'UPMS_FAULT_ONCE': '1'}, 'harness'),
    ('a fixture fault carried into the first rerun by state left in an outer directory, against a comment-only change', src + '\n# a harmless comment\n', ASSETS, stateful_fixture, {'UPMS_FAULT_ONCE': '1'}, 'harness'),
    ('the same failing subtest inside the body', variant, ASSETS, body_subtest, None, 'caught'),
    ('a checker exception inside a test body', src.replace('def check_ptrace(h):\n', 'def check_ptrace(h):\n    raise RuntimeError("planted")\n', 1), ASSETS, None, None, 'caught'),
]
bad = 0
for what, code, assets, tests, env, want in checks:
    rc, rec, out = suite(code, assets, tests, env=env)
    got = classify(rc, rec, control_ran, code, assets, tests)
    ok = got.split(':')[0].split(' by ')[0].replace(' (hung)', '') == want
    bad += not ok
    print('classifier %s: %s -> %s' % ('ok' if ok else 'WRONG', what, got))
if bad:
    sys.exit(3)

survived = harness = 0
for a, b, name in muts:
    assert src.count(a) >= 1, name
    code = src.replace(a, b, 1)
    rc, rec, out = suite(code)
    got = classify(rc, rec, control_ran, code)
    if got == 'pass':
        print('SURVIVED: ' + name); survived += 1
    elif got.startswith('harness'):
        print('HARNESS: %s (%s)' % (name, got)); harness += 1; print(out[-1500:])
    elif rec is None or 'ran' not in rec:   # a hang: no outcome, only where it stopped
        print('%s: %s' % (got, name))
        if RERUNS and got.startswith('caught (hung)'):
            print('    rerun against the mutant: ' + RERUNS[-1]['mutant'])
            print('    rerun against the unchanged checker: ' + RERUNS[-1]['unchanged'])
    else:
        print('%s: %s; %d tests ran; %s' % (got, name, rec['ran'], described(rec)))
        if got.startswith('caught by') and RERUNS:
            print('    rerun against the mutant: ' + RERUNS[-1]['mutant'])
            print('    rerun against the unchanged checker: ' + RERUNS[-1]['unchanged'])
shutil.rmtree(M, ignore_errors=True)
sys.exit(1 if survived or harness else 0)
