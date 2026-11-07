"""Planted mutants for the host check's unit tests (evidence HC-1(a)).

Each mutant changes one decision in a temporary copy of upms_hostcheck.py and runs
the unit tests against it; every mutant must be killed (a failing or hung test run).
Run from this directory: python3 -B mutants.py   (about two minutes; writes only to a temporary directory)
"""
import os, shutil, subprocess, sys, tempfile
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
 ("        if len(r) != 5 or not r[2].isdigit() or not r[3].isdigit() or not r[4].lstrip(\"-\").isdigit():", '        if len(r) < 5:', 'swap row fields not validated'),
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
survived = 0
for a, b, name in muts:
    assert src.count(a) >= 1, name
    w = os.path.join(M, 'w'); shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
    shutil.copy(os.path.join(here, 'test_upms_hostcheck.py'), w)
    open(os.path.join(w, 'upms_hostcheck.py'), 'w').write(src.replace(a, b, 1))
    p = subprocess.Popen([sys.executable, '-B', '-m', 'unittest', 'test_upms_hostcheck'], cwd=w, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        rc = p.wait(timeout=60)
        print(('killed' if rc else 'SURVIVED') + ': ' + name); survived += not rc
    except subprocess.TimeoutExpired:
        print('killed (hung): ' + name)
    finally:
        try:
            os.killpg(p.pid, 9)  # also any check process a hung mutant left behind
        except ProcessLookupError:
            pass
        p.wait()
shutil.rmtree(M, ignore_errors=True)
sys.exit(1 if survived else 0)
