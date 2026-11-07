"""Planted mutants for the host check's unit tests (evidence HC-1(a)).

Each mutant changes one decision in a temporary copy of upms_hostcheck.py and runs
the unit tests against it. The unchanged checker must first pass through the same
assembly and invocation (the control), and the classifier is checked on packages whose
answer is known (an import failure, a syntax error, a missing asset, a setup failure, a teardown
failure, a real mutant and a checker exception inside a test body). A
small runner placed in each package records, for every failure, its kind, the phase it
happened in (setup, test body, teardown), its exception and where it was raised. A
mutant is caught only when the whole suite loaded, ran as many tests as the control,
and a behavioral test failed or raised inside its own body (or the run hangs); each
catch lists every failure with its phase. A module that fails to load, a different test
count, a failure only in setup or teardown, or a failure of only the matrix test is a
harness failure, never a catch.
Run from this directory: python3 -B mutants.py   (about two minutes; writes only to a temporary directory)
"""
import json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'upms_hostcheck.py')).read()
M = tempfile.mkdtemp(prefix='hcmut')
muts = [
 ('if key and devname_of(h, key).startswith("zram"):', 'if os.path.basename(name).startswith("zram"):', 'zram by basename'),
 ('if kind == "file":', 'if kind == "file" and not os.path.basename(name).startswith("zram"):', 'file named zram skips file branch'),
 ('            if len(kids) > 1:\n                return None', '            if len(kids) > 1:\n                return kids[0]', 'ambiguous stack picks first'),
 ('    cur = top(roots[0], "/")', '    return max(((e[2], e[3]) for e in ents if real == e[2] or real.startswith(e[2].rstrip("/") + "/")), key=lambda x: len(x[0]))', 'longest prefix, first wins'),
 ('real = os.path.realpath(path, strict=True)', 'real = os.path.realpath(path)', 'non-strict resolution'),
 ('if not state.split() or not set(state.split()) <= {"freeze", "standby", "mem", "disk"}:', 'if False:', 'empty state as OK'),
 ('elif kexec.strip() not in ("0", "1"):', 'elif False:', 'malformed kexec as OK'),
 ('        os.kill(pid, signal.SIGKILL)', '        pass', 'check process not ended'),
 ('    deadline = time.monotonic() + timeout  # counted', '    deadline = time.monotonic() + 3 * timeout  # counted', 'deadline too late'),
 ('            elif e == UNREADABLE:\n                unread.append(os.path.join(cur, mk))', '            elif False:\n                pass', 'unreadable marker ignored'),
 ('admins.update(r[0] for r in pw if r[3] in gids)', 'pass', 'primary group dropped'),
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
 ('        if len(r) != 5 or not r[2].isdigit() or not r[3].isdigit() or not re.fullmatch(r"-?[0-9]+", r[4]):', '        if len(r) < 5:', 'swap row fields not validated'),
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
]
ASSETS = ('test_upms_hostcheck.py', 'TEST_MATRIX.md')  # everything the tests need besides the checker
MATRIX_TEST = 'test_matrix_names_real_tests'

# Placed in each package: runs the suite and records, for every failure, its kind, the
# phase it happened in (setup, the test body, or teardown), the exception and the last
# traceback lines, so a catch can be required to be a failure inside a test body.
RUNNER = r"""
import json, sys, traceback, unittest
phase = {}
_call = unittest.TestCase._callTestMethod
def _traced(self, method):
    phase[id(self)] = 'body'
    r = _call(self, method)
    phase[id(self)] = 'teardown'
    return r
unittest.TestCase._callTestMethod = _traced
out = []
class Result(unittest.TextTestResult):
    def _rec(self, test, kind, err):
        out.append({'test': getattr(test, '_testMethodName', str(test)), 'class': type(test).__module__ + '.' + type(test).__name__,
                    'kind': kind, 'phase': phase.get(id(test), 'setup'), 'exception': err[0].__name__,
                    'where': ''.join(traceback.format_exception(*err)[-2:]).strip()[-300:]})
    def addFailure(self, test, err):
        self._rec(test, 'FAIL', err); super().addFailure(test, err)
    def addError(self, test, err):
        self._rec(test, 'ERROR', err); super().addError(test, err)
suite = unittest.defaultTestLoader.loadTestsFromName('test_upms_hostcheck')
res = unittest.TextTestRunner(resultclass=Result, verbosity=0).run(suite)
json.dump({'ran': res.testsRun, 'failures': out}, open('outcomes.json', 'w'))
sys.exit(0 if res.wasSuccessful() else 1)
"""


def suite(code, assets=ASSETS, tests=None):
    """Assemble a package with `code` as the checker (and `tests` in place of the test
    module, for the classifier checks) and run it: (exit status or None when hung,
    the recorded outcome or None, the output)."""
    w = os.path.join(M, 'w'); shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
    for f in assets:
        shutil.copy(os.path.join(here, f), w)
    if tests is not None:
        open(os.path.join(w, 'test_upms_hostcheck.py'), 'w').write(tests)
    open(os.path.join(w, 'upms_hostcheck.py'), 'w').write(code)
    open(os.path.join(w, '_run.py'), 'w').write(RUNNER)
    log = open(os.path.join(M, 'log'), 'w+')
    p = subprocess.Popen([sys.executable, '-B', '_run.py'], cwd=w, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        rc = p.wait(timeout=60)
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
    return rc, rec, out


def classify(rc, rec, control_ran):
    """'pass', 'caught', 'caught (hung)' or 'harness: <why>'. A failure is a catch only
    when the whole suite loaded and ran as many tests as the control, and a test other
    than the matrix test failed or raised inside its own body, not in setup or teardown."""
    if rc is None:
        return 'caught (hung)'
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
    body = [f for f in fs if f['phase'] == 'body' and f['test'] != MATRIX_TEST]
    if not body:
        return 'harness: no failure inside a behavioral test body (%s)' % ', '.join(sorted(set('%s in %s' % (f['test'], f['phase']) for f in fs)))
    return 'caught'


def described(rec):
    return '; '.join('%s %s in %s (%s)' % (f['test'], f['kind'], f['phase'], f['exception']) for f in rec['failures'])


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
setup_anchor = '        self.root = tempfile.mkdtemp(prefix="hcroot")\n'
teardown_anchor = '    def tearDown(self):\n'
assert tests_src.count(setup_anchor) == 1 and tests_src.count(teardown_anchor) == 1
target = 'test_zram_identified_by_number_not_name'  # the test that catches the first mutant
setup_fails = tests_src.replace(setup_anchor, '        if self._testMethodName == %r:\n            raise OSError("simulated: no temporary directory")\n' % target + setup_anchor)
teardown_fails = tests_src.replace(teardown_anchor, teardown_anchor + '        if self._testMethodName == %r:\n            raise OSError("simulated: cleanup failed")\n' % target)
checks = [
    ('a module import failure (unittest names it _FailedTest)', 'import upms_no_such_module\n' + src, ASSETS, None, 'harness'),
    ('a syntax error in the checker', src + '\ndef (\n', ASSETS, None, 'harness'),
    ('a missing test asset (only the matrix test fails)', src, ('test_upms_hostcheck.py',), None, 'harness'),
    ('a setup failure before the checker is called, count kept', src, ASSETS, setup_fails, 'harness'),
    ('a teardown failure after the test passed, count kept', src, ASSETS, teardown_fails, 'harness'),
    ('a genuine behavioral failure (%s)' % first[2], src.replace(first[0], first[1], 1), ASSETS, None, 'caught'),
    ('a checker exception inside a test body', src.replace('def check_ptrace(h):\n', 'def check_ptrace(h):\n    raise RuntimeError("planted")\n', 1), ASSETS, None, 'caught'),
]
bad = 0
for what, code, assets, tests, want in checks:
    rc, rec, out = suite(code, assets, tests)
    got = classify(rc, rec, control_ran)
    ok = got.split(':')[0] == want
    bad += not ok
    print('classifier %s: %s -> %s' % ('ok' if ok else 'WRONG', what, got))
if bad:
    sys.exit(3)

survived = harness = 0
for a, b, name in muts:
    assert src.count(a) >= 1, name
    rc, rec, out = suite(src.replace(a, b, 1))
    got = classify(rc, rec, control_ran)
    if got == 'pass':
        print('SURVIVED: ' + name); survived += 1
    elif got.startswith('harness'):
        print('HARNESS: %s (%s)' % (name, got)); harness += 1; print(out[-1500:])
    elif rec is None:
        print('%s: %s' % (got, name))
    else:
        print('%s: %s; %d tests ran; %s' % (got, name, rec['ran'], described(rec)))
shutil.rmtree(M, ignore_errors=True)
sys.exit(1 if survived or harness else 0)
