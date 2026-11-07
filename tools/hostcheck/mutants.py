"""Planted mutants for the host check's unit tests (evidence HC-1(a)).

Each mutant changes one decision in a temporary copy of upms_hostcheck.py and runs
the unit tests against it. The unchanged checker must first pass through the same
assembly and invocation (the control); a mutant is killed only when named tests fail
(or the run hangs), and each kill lists the tests that caught it. A run that fails to
assemble or import is a harness failure, never a kill.
Run from this directory: python3 -B mutants.py   (about two minutes; writes only to a temporary directory)
"""
import os, re, shutil, subprocess, sys, tempfile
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
HARNESS = ('ImportError', 'ModuleNotFoundError', 'SyntaxError', 'Failed to import', 'FileNotFoundError')


def suite(code):
    """Assemble a package with `code` as the checker and run the unit tests on it:
    (exit status or None when hung, the failing test names, the full output)."""
    w = os.path.join(M, 'w'); shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
    for f in ASSETS:
        shutil.copy(os.path.join(here, f), w)
    open(os.path.join(w, 'upms_hostcheck.py'), 'w').write(code)
    log = open(os.path.join(M, 'log'), 'w+')
    p = subprocess.Popen([sys.executable, '-B', '-m', 'unittest', 'test_upms_hostcheck'], cwd=w, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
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
    failing = sorted(set(re.findall(r'^(?:FAIL|ERROR): (test_\w+)', out, re.M)))
    return rc, failing, out


# the unchanged checker must pass through exactly the same assembly and invocation
rc, failing, out = suite(src)
if rc != 0:
    print('HARNESS: the unchanged checker does not pass in the mutant package; no mutant is scored')
    print(out[-3000:])
    sys.exit(2)
print('control: unchanged checker passes')
survived = harness = 0
for a, b, name in muts:
    assert src.count(a) >= 1, name
    rc, failing, out = suite(src.replace(a, b, 1))
    if rc is None:
        print('killed (hung): ' + name)
    elif rc == 0:
        print('SURVIVED: ' + name); survived += 1
    elif any(x in out for x in HARNESS) and not failing:
        print('HARNESS: ' + name); harness += 1; print(out[-1500:])
    elif not [t for t in failing if t != 'test_matrix_names_real_tests']:
        print('HARNESS (only the matrix test failed): ' + name); harness += 1
    else:
        print('killed: %s, by %s' % (name, ', '.join(failing[:4]) + (' and %d more' % (len(failing) - 4) if len(failing) > 4 else '')))
shutil.rmtree(M, ignore_errors=True)
sys.exit(1 if survived or harness else 0)
