"""Tests of the P-15 probe script against a fake rclone (no network, no real credential).

Run from the repository root:
    .dev/env/bin/python -I probes/gate0/test_p15_refresh_token.py
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import stat
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("p15", os.path.join(HERE, "p15_refresh_token.py"))
p15 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p15)

R0 = "R0-refresh-SECRET-0001"
A0 = "A0-access-SECRET-0001"

# The fake reads its behaviour from control.json beside it (the probe passes rclone a PATH-only
# environment, so no variable can carry it). ``steps`` gives one action per lsjson call, in order.
FAKE = textwrap.dedent('''\
    import json, os, re, sys, time
    here = os.path.dirname(os.path.abspath(__file__))
    ctl_path = os.path.join(here, "control.json")
    ctl = json.load(open(ctl_path))
    args = sys.argv[1:]
    def save():
        json.dump(ctl, open(ctl_path, "w"))
    if args[:1] == ["version"]:
        print("rclone v1.76.0"); print("- os/version: fake"); sys.exit(0)
    if args[:2] == ["config", "file"]:
        print("Configuration file is stored at:"); print(ctl["config"]); sys.exit(0)
    conf = args[args.index("--config") + 1] if "--config" in args else None
    ctl.setdefault("calls", []).append({"argv": args, "env": sorted(os.environ), "pid": os.getpid()})
    step = ctl["steps"].pop(0) if ctl["steps"] else "refresh"
    save()
    if "leak" in step:
        print(ctl["valid"]); print("token " + ctl["valid"][0], file=sys.stderr)
    if step.startswith("fail"):
        sys.exit(1)
    if step == "sleep":
        time.sleep(30); sys.exit(0)
    if step == "touch_original":
        with open(ctl["config"], "a") as f:
            f.write("# touched\\n")
        step = "refresh"
    text = open(conf).read()
    m = re.search(r"^token = (.*)$", text, re.M)
    tok = json.loads(m.group(1))
    from datetime import datetime, timezone
    mm = re.fullmatch(r"(.{19})(\\.\\d+)?(Z|[+-]\\d\\d:\\d\\d)", tok["expiry"])
    zone = "+00:00" if mm.group(3) == "Z" else mm.group(3)
    expired = datetime.fromisoformat(mm.group(1) + (mm.group(2) or "")[:7] + zone) <= datetime.now(timezone.utc)
    if expired:
        if tok["refresh_token"] not in ctl["valid"]:
            print("invalid_grant", file=sys.stderr); sys.exit(1)
        if step == "nowrite":
            sys.exit(0)
        n = len(ctl["calls"])
        tok["access_token"] = "A-new-SECRET-%d" % n
        tok["expiry"] = "2999-01-01T00:00:00.123456789+01:00" if step != "pastwrite" else "2001-01-01T00:00:00Z"
        if step.startswith("rotate"):
            new = "R-new-SECRET-%d" % n
            if step != "rotate_keep":
                ctl["valid"].remove(tok["refresh_token"])
            ctl["valid"].append(new)
            tok["refresh_token"] = new
            save()
        line = "token = garbage" if step == "garbage" else "token = " + json.dumps(tok)
        text = text[:m.start()] + line + text[m.end():]
        tmp = conf + ".tmp"
        open(tmp, "w").write(text)
        os.chmod(tmp, 0o600)
        os.replace(tmp, conf)
    sys.exit(0)
''')

CONF = textwrap.dedent('''\
    [other]
    type = local

    [upms-gdrive]
    type = drive
    client_id = cid
    scope = drive.file
    token = {"access_token":"%s","token_type":"Bearer","refresh_token":"%s","expiry":"2999-11-19T10:00:00.5+00:00"}
    team_drive =
''') % (A0, R0)


class P15Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.bin = os.path.join(self.tmp, "bin")
        self.cdir = os.path.join(self.tmp, "conf")
        os.mkdir(self.bin, 0o700)
        os.mkdir(self.cdir, 0o700)
        self.rclone = os.path.join(self.bin, "rclone")
        with open(self.rclone, "w") as f:
            f.write(f"#!{sys.executable} -I\n" + FAKE)
        os.chmod(self.rclone, 0o700)
        self.config = os.path.join(self.cdir, "rclone.conf")
        self.write_conf(CONF)
        self.control(steps=[])

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write_conf(self, text, mode=0o600):
        with open(self.config, "w") as f:
            f.write(text)
        os.chmod(self.config, mode)

    def control(self, **kw):
        ctl = {"config": self.config, "valid": [R0], "steps": []}
        ctl.update(kw)
        with open(os.path.join(self.bin, "control.json"), "w") as f:
            json.dump(ctl, f)

    def ctl(self):
        with open(os.path.join(self.bin, "control.json")) as f:
            return json.load(f)

    def go(self, *extra, config=True, extra_config=None):
        argv = [*extra, "--rclone", self.rclone] + (["--config", self.config] if config else [])
        if extra_config:
            argv += ["--config", extra_config]
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = p15.main(argv)
        self.assertEqual(err.getvalue(), "")
        text = out.getvalue()
        for secret in ("SECRET", "cid"):
            self.assertNotIn(secret, text)
        self.assertNotIn(self.tmp, text)          # no machine path
        import hashlib
        self.assertNotIn(hashlib.sha256(CONF.encode()).hexdigest(), text)
        return json.loads(text), code

    def leftovers(self):
        return [n for n in os.listdir(self.cdir) if n.startswith(".upms-run-")]

    def original(self):
        with open(self.config) as f:
            return f.read()

    def reconnect(self, refresh="R-reconnected-SECRET"):
        """What `rclone config reconnect` leaves: a new token in the original, valid at the provider."""
        self.write_conf(CONF.replace(R0, refresh).replace(A0, "A-reconnected-SECRET"))
        ctl = self.ctl()
        ctl["valid"].append(refresh)
        ctl["steps"] = []
        with open(os.path.join(self.bin, "control.json"), "w") as f:
            json.dump(ctl, f)


class Outcomes(P15Case):
    def test_pass_when_both_refreshes_keep_r0(self):
        res, code = self.go()
        self.assertEqual((res["outcome"], code), ("pass", 0))
        self.assertNotIn("reasons", res)
        for name in "AB":
            self.assertEqual(res["copies"][name], {"listing_ok": True, "parsed": True, "written_back": True,
                                                   "refresh_token_equals_r0": True})
        self.assertTrue(res["original_unchanged"])
        self.assertTrue(res["copies_removed"])
        self.assertEqual(self.leftovers(), [])
        self.assertEqual(self.original(), CONF)
        self.assertEqual(res["rclone"], "rclone v1.76.0")
        self.assertEqual(res["profile"], "0.58")

    def test_each_listing_uses_its_own_copy_and_a_path_only_environment(self):
        self.go()
        calls = self.ctl()["calls"]
        self.assertEqual(len(calls), 2)
        confs = [c["argv"][c["argv"].index("--config") + 1] for c in calls]
        self.assertEqual(len(set(confs)), 2)
        for c, tenant in zip(confs, p15.COPIES):
            self.assertNotEqual(c, self.config)
            self.assertTrue(os.path.basename(os.path.dirname(c)).startswith(f".upms-run-{tenant}-"))
        for c in calls:
            self.assertEqual(set(c["env"]) - {"LC_CTYPE"}, {"PATH"})
            self.assertEqual(c["argv"][2:], ["lsjson", "--max-depth", "1", "upms-gdrive:"])

    def test_fail_when_a_replaces_and_invalidates_r0(self):
        self.control(steps=["rotate"])
        res, code = self.go()
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertFalse(res["copies"]["A"]["refresh_token_equals_r0"])
        self.assertFalse(res["copies"]["B"]["listing_ok"])
        self.assertEqual(res["copies_kept"], 2)
        self.assertEqual(len(self.leftovers()), 2)
        self.assertIn("rclone config reconnect upms-gdrive:", res["recovery"])

    def test_fail_when_only_b_replaces(self):
        self.control(steps=["refresh", "rotate"])
        res, code = self.go()
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertTrue(res["copies"]["A"]["refresh_token_equals_r0"])
        self.assertFalse(res["copies"]["B"]["refresh_token_equals_r0"])
        self.assertEqual(len(self.leftovers()), 2)

    def test_fail_when_a_replaces_but_r0_stays_valid(self):
        self.control(steps=["rotate_keep"])
        res, _ = self.go()
        self.assertEqual(res["outcome"], "fail")
        self.assertTrue(res["copies"]["B"]["listing_ok"])

    def test_fail_takes_precedence_over_an_unparsable_copy(self):
        self.control(steps=["garbage", "rotate"])
        res, _ = self.go()
        self.assertEqual(res["outcome"], "fail")
        self.assertFalse(res["copies"]["A"]["parsed"])

    def test_inconclusive_when_a_listing_fails(self):
        self.control(steps=["fail"])
        res, code = self.go()
        self.assertEqual((res["outcome"], code), ("inconclusive", 2))
        self.assertIn("A_listing_ok", res["reasons"])
        self.assertIn("A_written_back", res["reasons"])
        self.assertEqual(len(self.leftovers()), 2)

    def test_inconclusive_when_nothing_is_written_back(self):
        self.control(steps=["nowrite", "nowrite"])
        res, _ = self.go()
        self.assertEqual(res["outcome"], "inconclusive")
        self.assertEqual(sorted(r for r in res["reasons"]), ["A_written_back", "B_written_back"])

    def test_inconclusive_when_the_written_expiry_is_past(self):
        self.control(steps=["pastwrite", "refresh"])
        res, _ = self.go()
        self.assertEqual((res["outcome"], res["reasons"]), ("inconclusive", ["A_written_back"]))

    def test_inconclusive_when_a_copy_becomes_unparsable(self):
        self.control(steps=["garbage"])
        res, _ = self.go()
        self.assertEqual(res["outcome"], "inconclusive")
        self.assertIn("A_parsed", res["reasons"])

    def test_inconclusive_when_the_original_changes(self):
        self.control(steps=["touch_original"])
        res, _ = self.go()
        self.assertEqual((res["outcome"], res["reasons"]), ("inconclusive", ["original_unchanged"]))
        self.assertFalse(res["original_unchanged"])

    def test_inconclusive_when_a_listing_times_out(self):
        self.control(steps=["sleep"])
        old, p15.LIST_TIMEOUT_S = p15.LIST_TIMEOUT_S, 1
        try:
            res, _ = self.go()
        finally:
            p15.LIST_TIMEOUT_S = old
        self.assertEqual(res["outcome"], "inconclusive")
        self.assertIn("A_listing_ok", res["reasons"])

    def test_no_subprocess_output_reaches_the_result(self):
        self.control(steps=["leak_refresh", "leak_refresh"])
        res, _ = self.go()                        # go() asserts no SECRET in the output
        self.assertEqual(res["outcome"], "pass")

    def test_kept_stderr_is_private_and_inside_its_copy(self):
        self.control(steps=["leak_fail"])
        self.go()
        for d in self.leftovers():
            path = os.path.join(self.cdir, d, "stderr.txt")
            self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.cdir, d)).st_mode), 0o700)

    def test_an_interrupt_is_never_a_pass(self):
        orig = p15.listing
        def boom(*a, **k):
            raise KeyboardInterrupt
        p15.listing = boom
        try:
            res, code = self.go()
        finally:
            p15.listing = orig
        self.assertEqual((res["outcome"], code), ("inconclusive", 2))
        self.assertIn("error_KeyboardInterrupt", res["reasons"])
        self.assertEqual(len(self.leftovers()), 2)


class Preconditions(P15Case):
    def test_encrypted_configuration_makes_no_copy(self):
        self.write_conf("# Encrypted rclone configuration File\n\nRCLONE_ENCRYPT_V0:\nabc\n")
        res, _ = self.go()
        self.assertEqual(res["outcome"], "inconclusive")
        self.assertIn("config_encrypted", res["reasons"])
        self.assertEqual(self.leftovers(), [])
        self.assertNotIn("recovery", res)
        self.assertEqual(self.ctl().get("calls", []), [])

    def test_a_configuration_readable_by_others_is_refused(self):
        self.write_conf(CONF, mode=0o644)
        res, _ = self.go()
        self.assertIn("copy_refused", res["reasons"])
        self.assertEqual(self.leftovers(), [])
        self.assertEqual(self.ctl().get("calls", []), [])

    def test_remote_must_be_drive(self):
        self.write_conf(CONF.replace("type = drive", "type = s3"))
        res, _ = self.go()
        self.assertIn("remote_not_drive", res["reasons"])
        self.assertEqual(self.leftovers(), [])

    def test_missing_remote(self):
        res, _ = self.go("--remote", "nothere:")
        self.assertIn("remote_not_found", res["reasons"])

    def test_default_configuration_from_rclone(self):
        res, _ = self.go(config=False)
        self.assertEqual(res["outcome"], "pass")

    def test_no_rerun_while_copies_are_kept(self):
        self.control(steps=["fail"])
        self.go()
        self.control(steps=[])
        res, code = self.go()
        self.assertEqual((res["outcome"], code), ("inconclusive", 2))
        self.assertIn("copies_of_an_earlier_run_kept_run_cleanup_first", res["reasons"])
        self.assertEqual(self.ctl().get("calls", []), [])
        self.assertEqual(len(self.leftovers()), 2)


class Expire(P15Case):
    def test_expire_changes_only_the_token_expiry(self):
        path = os.path.join(self.cdir, "copy.conf")
        shutil.copy(self.config, path)
        os.chmod(path, 0o600)
        p15.expire(path, "upms-gdrive")
        with open(path) as f:
            new = f.read().splitlines()
        old = CONF.splitlines()
        self.assertEqual(len(new), len(old))
        diff = [(a, b) for a, b in zip(old, new) if a != b]
        self.assertEqual(len(diff), 1)
        tok = json.loads(diff[0][1].split(" = ", 1)[1])
        self.assertEqual(tok["expiry"], p15.PAST)
        self.assertEqual((tok["refresh_token"], tok["access_token"]), (R0, A0))
        self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)

    def test_expiry_parsing(self):
        e = p15.expiry_of({"expiry": "2999-01-01T00:00:00.123456789+01:00"})
        self.assertEqual(e.utcoffset().total_seconds(), 3600)
        self.assertIsNone(p15.expiry_of({"expiry": "soon"}))
        self.assertIsNone(p15.expiry_of({}))


class Cleanup(P15Case):
    def test_cleanup_after_reconnect_removes_the_copies(self):
        self.control(steps=["rotate"])
        self.go()
        self.assertEqual(len(self.leftovers()), 2)
        self.reconnect()
        res, code = self.go("cleanup", "--reconnected")
        self.assertEqual((res["done"], res["copies_removed"], code), (True, 2, 0))
        self.assertEqual(self.leftovers(), [])
        call = self.ctl()["calls"][-1]["argv"]
        self.assertEqual(call[call.index("--config") + 1], self.config)

    def test_f_p15_01_a_cached_access_token_does_not_authorize_removal(self):
        # A replaced R0 and invalidated it; the original still lists on its cached access token.
        self.control(steps=["rotate"])
        self.go()
        self.assertTrue(p15.listing(self.rclone, self.config, "upms-gdrive:", None))   # the trap
        res, code = self.go("cleanup")
        self.assertEqual((res["done"], res["reason"], code), (False, "reconnect_not_confirmed", 3))
        res, _ = self.go("cleanup", "--reconnected")                 # claimed, but nothing rewritten
        self.assertEqual((res["done"], res["reason"]), (False, "config_unchanged_since_the_run"))
        self.assertEqual(len(self.leftovers()), 2)

    def test_cleanup_keeps_copies_while_the_original_does_not_list(self):
        self.control(steps=["rotate"])
        self.go()
        self.reconnect()
        self.control(steps=["fail"], valid=self.ctl()["valid"])
        res, code = self.go("cleanup", "--reconnected")
        self.assertEqual((res["done"], res["reason"], code), (False, "original_does_not_list", 3))
        self.assertEqual(len(self.leftovers()), 2)

    def test_copies_of_a_run_without_exchanges_go_without_reconnect(self):
        orig, calls = p15.expire, []
        def second_fails(path, section):
            calls.append(path)
            if len(calls) == 2:
                raise p15.Stop("token_line_not_unique")
            return orig(path, section)
        p15.expire = second_fails
        try:
            res, _ = self.go()
        finally:
            p15.expire = orig
        self.assertEqual((res["outcome"], res["copies_kept"]), ("inconclusive", 2))
        self.assertEqual(self.ctl().get("calls", []), [])
        res, code = self.go("cleanup")
        self.assertEqual((res["done"], code), (True, 0))
        self.assertEqual(self.leftovers(), [])

    def test_f_p15_03_cleanup_with_another_configuration_removes_nothing(self):
        self.control(steps=["rotate"])
        self.go()
        other = os.path.join(self.cdir, "other.conf")
        with open(other, "w") as f:
            f.write(CONF.replace(R0, "R-other-SECRET"))
        os.chmod(other, 0o600)
        res, code = self.go("cleanup", "--reconnected", config=False, extra_config=other)
        self.assertEqual((res["done"], res["copies_found"], res["copies_of_other_runs"], code), (False, 0, 2, 3))
        self.assertEqual(len(self.leftovers()), 2)

    def test_f_p15_03_cleanup_with_another_remote_removes_nothing(self):
        self.control(steps=["rotate"])
        self.go()
        self.reconnect()
        res, _ = self.go("cleanup", "--reconnected", "--remote", "other:")
        self.assertEqual((res["done"], res["copies_of_other_runs"]), (False, 2))
        self.assertEqual(len(self.leftovers()), 2)

    def test_an_unidentified_copy_directory_is_not_removed(self):
        d = os.path.join(self.cdir, ".upms-run-p15-probe-a-abcdefgh")
        os.mkdir(d, 0o700)
        res, code = self.go("cleanup")
        self.assertEqual((res["done"], res["copies_unidentified"], code), (False, 1, 3))
        self.assertTrue(os.path.isdir(d))

    def test_cleanup_with_nothing_kept(self):
        res, code = self.go("cleanup")
        self.assertEqual((res["done"], res["copies_found"], code), (True, 0, 0))
        self.assertEqual(self.ctl().get("calls", []), [])

    def test_the_run_record_is_private(self):
        self.control(steps=["fail"])
        self.go()
        for d in self.leftovers():
            path = os.path.join(self.cdir, d, p15.RUN_FILE)
            self.assertEqual(stat.S_IMODE(os.stat(path).st_mode), 0o600)
            with open(path) as f:
                ident = json.load(f)
            self.assertEqual((ident["config"], ident["remote"], ident["exchanges_started"]),
                             (os.path.realpath(self.config), "upms-gdrive:", True))


class Interrupts(P15Case):
    def patched(self, name, fn, *argv):
        orig = getattr(p15, name)
        setattr(p15, name, fn)
        try:
            return self.go(*argv)
        finally:
            setattr(p15, name, orig)

    def test_f_p15_02_an_interrupt_in_b_after_a_replaced_is_a_fail(self):
        self.control(steps=["rotate"])
        orig, n = p15.listing, []
        def b_interrupted(*a, **k):
            n.append(1)
            if len(n) == 2:
                raise KeyboardInterrupt
            return orig(*a, **k)
        res, code = self.patched("listing", b_interrupted)
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertIn("error_KeyboardInterrupt", res["reasons"])
        self.assertFalse(res["copies"]["A"]["refresh_token_equals_r0"])
        self.assertEqual(len(self.leftovers()), 2)

    def test_f_p15_r01_an_interrupt_in_b_observation_after_a_replaced_is_a_fail(self):
        self.control(steps=["rotate_keep", "refresh"])  # A replaces, R0 stays valid, B refreshes
        orig, seen = p15.expiry_of, []
        def b_observation_interrupted(tok):
            if tok.get("expiry") != p15.PAST:         # only the final observations see written-back tokens
                seen.append(1)
                if len(seen) == 2:
                    raise KeyboardInterrupt
            return orig(tok)
        res, code = self.patched("expiry_of", b_observation_interrupted)
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertIn("observation_error_KeyboardInterrupt", res["reasons"])
        self.assertEqual(len(self.leftovers()), 2)
        self.assertIn("recovery", res)

    def test_f_p15_r01_an_interrupt_in_a_own_observation_still_records_its_replacement(self):
        self.control(steps=["rotate_keep", "refresh"])
        orig, seen = p15.expiry_of, []
        def a_observation_interrupted(tok):
            if tok.get("expiry") != p15.PAST:
                seen.append(1)
                if len(seen) == 1:                    # A's own observation, after its token was read
                    raise KeyboardInterrupt
            return orig(tok)
        res, code = self.patched("expiry_of", a_observation_interrupted)
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertFalse(res["copies"]["A"]["refresh_token_equals_r0"])
        self.assertTrue(res["copies"]["B"]["refresh_token_equals_r0"])

    def test_f_p15_r01_an_interrupt_after_observation_keeps_the_fail(self):
        self.control(steps=["rotate"])
        def boom(*a, **k):
            raise KeyboardInterrupt
        res, code = self.patched("decide", boom)
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertFalse(res["copies"]["A"]["refresh_token_equals_r0"])
        self.assertIn("recovery", res)

    def test_f_p15_r02_an_interrupt_in_the_writer_import_gives_json(self):
        def boom(*a, **k):
            raise KeyboardInterrupt
        orig = p15.importlib.import_module
        p15.importlib.import_module = boom
        try:
            res, code = self.go()
        finally:
            p15.importlib.import_module = orig
        self.assertEqual((res["outcome"], code), ("inconclusive", 2))
        self.assertIn("error_KeyboardInterrupt", res["reasons"])
        self.assertEqual(self.leftovers(), [])

    def test_f_p15_r02_a_missing_writer_is_a_fixed_reason(self):
        def missing(*a, **k):
            raise ImportError("no module")
        orig = p15.importlib.import_module
        p15.importlib.import_module = missing
        try:
            res, _ = self.go()
        finally:
            p15.importlib.import_module = orig
        self.assertIn("archive_writer_unavailable", res["reasons"])

    def test_f_p15_r03_an_interrupted_rclone_is_killed_and_reaped(self):
        import signal
        self.control(steps=["sleep"])
        def interrupt(signum, frame):
            raise KeyboardInterrupt
        old = signal.signal(signal.SIGALRM, interrupt)
        signal.setitimer(signal.ITIMER_REAL, 1.5)
        try:
            res, code = self.go()
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old)
        self.assertEqual((res["outcome"], code), ("inconclusive", 2))
        self.assertNotIn("rclone_end_unconfirmed", res)
        pid = self.ctl()["calls"][0]["pid"]
        with self.assertRaises(ProcessLookupError):   # a zombie would still accept signal 0
            os.kill(pid, 0)
        self.assertEqual(len(self.ctl()["calls"]), 1)  # B never ran

    def test_f_p15_04_an_interrupt_in_version_discovery_gives_json(self):
        def boom(*a, **k):
            raise KeyboardInterrupt
        res, code = self.patched("rclone_version", boom)
        self.assertEqual((res["outcome"], code), ("inconclusive", 2))
        self.assertIn("error_KeyboardInterrupt", res["reasons"])
        self.assertEqual(self.leftovers(), [])

    def test_f_p15_04_an_interrupt_in_cleanup_gives_json(self):
        def boom(*a, **k):
            raise KeyboardInterrupt
        res, code = self.patched("kept", boom, "cleanup")
        self.assertEqual((res["done"], res["reason"], code), (False, "error_KeyboardInterrupt", 3))

    def test_an_unlistable_configuration_directory_is_unknown(self):
        res, _ = self.patched("kept", lambda c: None)
        self.assertIn("config_directory_unlistable", res["reasons"])
        res, code = self.patched("kept", lambda c: None, "cleanup")
        self.assertEqual((res["done"], res["reason"], code), (False, "config_directory_unlistable", 3))

    def test_a_failed_removal_after_a_pass_is_reported(self):
        orig = p15.shutil.rmtree
        p15.shutil.rmtree = lambda *a, **k: None
        try:
            res, code = self.go()
        finally:
            p15.shutil.rmtree = orig
        self.assertEqual((res["outcome"], res["copies_removed"], code), ("pass", False, 0))
        self.assertIn("remove it by hand", res["next"])
        self.assertEqual(len(self.leftovers()), 2)


if __name__ == "__main__":
    unittest.main()
