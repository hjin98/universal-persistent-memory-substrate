"""D-249 witnesses W-121 and W-126 through W-128."""
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from dataclasses import replace
import io
import json
import os
import unittest
from unittest.mock import Mock, patch

from upms import cli, delivery, mcp, overview, reads, refsize, search
from upms.ids import new_id

from . import test_overview, test_p91, test_skeleton, test_terminal
from .test_p87 import EMPTY
from .test_session_capture import NONE, fields


class Reader(test_p91.Reads):
    def mcp_reader(self):
        wire = io.BytesIO()
        server = mcp.Server(test_skeleton.FakeClient(self, self.connection("mcp")), wire, exit=self.fail)
        self.assertNotIn("instructions", test_skeleton.McpServer.rpc(self, server, wire, "initialize")["result"])

        def call(operation, **args):
            params = {"name": "upms_" + operation, "arguments": args}
            reply = test_skeleton.McpServer.rpc(self, server, wire, "tools/call", params)
            reply = reply["result"]
            self.assertFalse(reply["isError"], reply)
            envelope, data, text = [item["text"] for item in reply["content"]]
            return json.loads(data), text, json.loads(envelope), data

        return call

    def test_W121_only_readable_unserved_revisions_get_the_new_refusal(self):
        source = self.own("the source of a readable interpretation")
        rendering = self.applied_rendering(source)
        registry = self.create()["key_id"]
        for ref, kind in ((rendering, "rendering"), (registry, "key_registry_entry")):
            with self.subTest(kind=kind):
                history, text, _ = self.page(self.mcp, "get_history", logical_id=self.logical(ref), detail="full")
                row, = history["revisions"]
                self.assertEqual((row["kind"], row["body"]), (kind, "not_served_in_slice"))
                self.assertIn("attribution", row)
                self.assertNotIn("text", row)
                self.assertIn('"body":"not_served_in_slice"', text)
                denied = self.send(self.mcp, "expand", revision=ref)
                self.assertEqual(self.envelope(denied)["error"], {"error": "unsupported_in_slice"})
                self.hide(ref)
                answers = [self.send(self.mcp, "expand", revision=target) for target in (ref, new_id())]
                for answer in answers:
                    self.assertEqual(self.envelope(answer)["error"], {"error": "not_found_or_unauthorized"})
                    self.assertIsNone(answer["content"])
                    self.assertIsNone(answer["result"])

    def test_W121_history_does_not_disclose_withheld_checkpoint_references(self):
        proof = self.direct("a readable record whose citation is withheld in history")
        template = {**fields(), **EMPTY, "objective": "before correction"}
        full, diffs = [], []
        for older, newer in (([], [proof]), ([proof], []), ([], [])):
            def values(refs):
                return {**template, "decision_refs": refs, "confirmed_work": [
                    {"text": "an observation", "evidence_refs": refs}]}
            revision = self.checkpoint(values(older), declarations=NONE)["result"]["revision_id"]
            replacement = self.applied("correct", revision, replacement={**values(newer), "objective": "after correction"})
            for detail in ("full", "excerpt"):
                history, text, _ = self.page(self.owner, "get_history", logical_id=self.logical(revision), detail=detail)
                self.assertNotIn(proof, text + json.dumps(history))
                old, new = history["revisions"]
                self.assertEqual([old["revision_id"], new["revision_id"]], [revision, replacement["revision_id"]])
                if detail == "full":
                    self.assertEqual([old["refs"], new["refs"]], ["not_served_in_slice"] * 2)
                    full.append((json.loads(old["text"]), json.loads(new["text"])))
                else:
                    changed = old["controls"][0]["changes"]
                    self.assertEqual([changed["old_refs"], changed["new_refs"]], ["not_served_in_slice"] * 2)
                    diffs.append(changed)
        self.assertEqual(full, [full[0]] * len(full))
        self.assertEqual(diffs, [diffs[0]] * len(diffs))

    def test_W126_mcp_expansion_cites_unassessed_support_at_each_layer(self):
        source = self.own("A small test passage for the expansion citation.")
        record = self.create(value="A coordination record with a readable body.")
        claim, key = record["revision_id"], record["key_id"]
        checkpoint = self.checkpoint({**fields(), **EMPTY}, declarations=NONE)["result"]["revision_id"]
        call = self.mcp_reader()
        for ref in (source, claim, checkpoint):
            for detail in ("index", "excerpt", "full"):
                with self.subTest(ref=ref, detail=detail):
                    data, text, env, wire = call("expand", revision=ref, detail=detail)
                    citations = data["lines"][0]["sources"] if ref == claim else data["items"]
                    marked = {c.get("revision_id", c.get("revision_ref")): c["support"]
                              for c in citations if "support" in c}
                    expected = {} if ref == claim and detail == "index" else {ref: "unassessed"}
                    if ref == claim and detail != "index":
                        self.assertIn("labels", data["lines"][0]["key"])
                        expected[key] = "unassessed"
                    self.assertEqual(marked, expected)
                    self.assertEqual(text.count("support unassessed"), len(expected))
                    for cited in expected:
                        self.assertIn(cited, text)
                    self.assertIn(ref, text)
                    self.assertEqual(env["sizes"]["content_ref"], self.inst.sizer.count(wire) + self.inst.sizer.count(text))
        self.sql("UPDATE canonical.key_inventory SET state = 'retired'"
                 " WHERE subject_ref = %s AND key_kind = 'unit_data'", (claim,))
        data, text, _, _ = call("expand", revision=claim, detail="full")
        line, = data["lines"]
        self.assertEqual(line["availability"], "payload_unavailable")
        self.assertFalse(any("support" in citation for citation in line["sources"]))
        self.assertNotIn("support unassessed", text)

    def test_RP105_checkpoint_marks_unavailable_comparison_side(self):
        values = {**fields(), **EMPTY}
        first = self.checkpoint(values, declarations=NONE)["result"]["revision_id"]
        self.applied("correct", first, replacement={**values, "objective": "changed"})
        os.unlink(self.inst.store._committed_path(first))
        for detail in ("full", "excerpt"):
            data, _, _ = self.page(self.owner, "get_history", logical_id=self.logical(first), detail=detail)
            row = data["revisions"][0]
            self.assertEqual(row["availability"], "payload_unavailable")
            if detail == "full":
                self.assertEqual(row.get("refs"), "not_served_in_slice")
                self.assertNotIn("text", row)
            else:
                change = row["controls"][0]["changes"]
                self.assertEqual(change.get("old_refs"), "not_served_in_slice")
                self.assertIsNone(change["old"])

    def test_RP105_attribution_is_escaped_only_in_expansion_text(self):
        witness = "fixture\u061c"
        event = self.direct("An attributed event.")
        checkpoint = self.checkpoint({**fields(), **EMPTY}, conn=self.owner, declarations=NONE)["result"]["revision_id"]
        target = reads.target
        with patch.object(reads, "target", side_effect=lambda *a, **kw: replace(target(*a, **kw), witness=witness)):
            for revision in (event, checkpoint):
                body, text, _ = self.page(self.owner, "expand", revision=revision, detail="full")
                self.assertEqual(body["items"][0]["attribution"]["witness"], witness)
                self.assertIn("by fixture\\u061c", text)
                self.assertNotIn(witness, text)

    def test_W127_first_context_quotes_the_longest_whole_utf8_prefix(self):
        first = "a" * 238 + "é"
        second = "a" * 238 + "漢"
        cases = [(self.own(text), expected, cut) for text, expected, cut in (
            (first, first, None), (second, "a" * 238, True), (first + "!", first, True))]
        call = self.mcp_reader()
        found, args = {}, {"detail": "excerpt"}
        while args is not None:
            data, text, _, _ = call("get_context", **args)
            for row in data["lines"]:
                if row["title"] == "Recent event":
                    revision = row["sources"][0]["revision_id"]
                    line, = [line for line in text.splitlines() if f"[{row['handle']}]" in line]
                    found[revision] = row, line
            continuation = data["continuation_token"]
            args = {"detail": "excerpt", "continuation_token": continuation} if continuation else None
        for revision, expected, cut in cases:
            row, line = found[revision]
            self.assertEqual(row["excerpt"], expected)
            self.assertEqual(row.get("value_truncated"), cut)
            self.assertIn(f'"{expected}"', line)
            self.assertEqual('"value_truncated":true' in line, bool(cut))

    def test_W128_authored_checkpoint_fields_and_labels_are_escaped_only_in_display(self):
        controls = "\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\u2028\u2029\u007f\u0085"
        joins = "ب\u200dت ✈\ufe0f"
        value = "start" + controls + joins + "end"
        values = {**fields("task\u061c" + new_id()), **EMPTY, "objective": value, "artifact_refs": ["file\u200e" + joins]}
        saved = self.checkpoint(values, declarations=NONE)
        ref = saved["result"]["revision_id"]
        call = self.mcp_reader()
        data, text, _, wire = call("expand", revision=ref, detail="full")
        self.assertEqual(data["items"][0]["checkpoint"]["objective"], value)
        self.assertEqual(data["items"][0]["checkpoint"]["artifact_refs"], values["artifact_refs"])
        self.assertEqual(data["items"][0]["checkpoint"]["task_ref"], values["task_ref"])
        for code in controls:
            self.assertNotIn(code, text + wire)
            self.assertIn(f"\\u{ord(code):04x}", text)
        self.assertIn(joins, text)

        label = "label\u061c" + joins
        record = self.create(key=label)["revision_id"]
        data, text, _, _ = call("expand", revision=record, detail="excerpt")
        self.assertEqual(data["lines"][0]["key"]["labels"]["en"], label)
        # A targeted expansion carries the key in the data. The overview also prints its label.
        row, shown = self.rows(self.mcp, "get_overview", "Coordination", level="L1", detail="excerpt")[record]
        self.assertEqual(row["key"]["labels"]["en"], label)
        self.assertIn("label\\u061c" + joins, shown)


class Terminal(unittest.TestCase):
    def test_RP105_an_inherited_terminal_needs_no_named_reopen(self):
        code = """import json, os
from upms import terminal
original, device = os.open, os.ttyname(0)
def opened(path, *args, **kwargs):
    if path == device:
        raise PermissionError("fixture denied named reopen")
    return original(path, *args, **kwargs)
os.open = opened
try:
    value = terminal.answer("Answer: ")
except OSError:
    print("Answer: ", end="")
    value = "failed to read"
print("saved", json.dumps(value))
"""
        screen = test_terminal.Screen(self, "-c", code)
        screen.wait(b"Answer: ")
        if b"saved " not in screen.shown:
            screen.enter("a\u061cb\r")
        screen.wait(b"saved ")
        screen.end()
        echo, saved = bytes(screen.shown).decode().split("saved ", 1)
        self.assertEqual(json.JSONDecoder().raw_decode(saved)[0], "a\u061cb")
        self.assertIn("a\\u061cb", echo)
        self.assertNotIn("\u061c", echo)

    def test_RP105_ctrl_d_abandons_deletion(self):
        code = """import json
from upms import cli
from upms.ids import new_id
from unittest.mock import Mock
client = Mock()
client.call.return_value = {"result": '{"confirmation_token":"fixture"}',
                            "envelope": '{"error":null}', "right_id": None}
status = cli._delete(client, [new_id()])
print("saved", json.dumps([status, [call.args[0] for call in client.call.call_args_list]]))
"""
        for typed in ("", "yes"):
            with self.subTest(typed=typed):
                screen = test_terminal.Screen(self, "-c", code)
                screen.wait(b"typing yes: ")
                screen.enter(typed + "\x04")
                screen.wait(b"saved ")
                screen.end()
                saved = bytes(screen.shown).split(b"saved ", 1)[1]
                self.assertEqual(json.loads(saved), [1, ["delete_preview"]])

    def test_RP105_invalid_answer_reports_plain_text_in_both_readers(self):
        for call, prompt, expected in (("terminal.answer('Answer: ')", b"Answer: ", ""),
                                       ("restore._question({})", b"Type yes, no or unknown: ", "undecodable")):
            for encoding, data in (("latin-1", b"\xc3\xa9"), ("utf-8", b"\x9b")):
                with self.subTest(call=call, encoding=encoding):
                    code = ("import json\nfrom upms import restore, terminal\ntry:\n"
                            f"    answer = {call}\nexcept UnicodeError:\n    answer = 'raised'\n"
                            "print('saved', json.dumps(answer))")
                    screen = test_terminal.Screen(self, "-c", code, environment={"PYTHONIOENCODING": encoding})
                    screen.wait(prompt)
                    screen.enter(data + b"\r")
                    screen.wait(b"saved ")
                    screen.end()
                    shown, saved = bytes(screen.shown).split(b"saved ", 1)
                    self.assertEqual(json.loads(saved), expected)
                    self.assertIn(b"Use a UTF-8 locale.", shown)
                    if encoding == "utf-8":
                        self.assertNotIn(data, shown)

    def test_W128_terminal_echo_keeps_joins_and_shows_controls(self):
        controls = "\x01\x85\x7f\u061c\u200e\u200f\u2028\u2029\u202e\u2067"
        joins = "ب\u200dت ✈\ufe0f"
        original = "start" + controls + joins + "end"
        screen = test_terminal.Screen(self, "-c", "from upms import terminal; "
                                      "import json; print('saved', json.dumps(terminal.answer('Answer: ')))")
        screen.wait(b"Answer: ")
        screen.paste(original)
        screen.enter("\r")
        screen.wait(b"saved ")
        screen.end()
        echo, saved = bytes(screen.shown).decode().split("saved ", 1)
        self.assertEqual(json.JSONDecoder().raw_decode(saved)[0], original)
        for code in controls:
            self.assertNotIn(code, echo)
            self.assertIn(f"\\u{ord(code):04x}", echo)
        self.assertIn(joins, echo)

    def test_W128_cli_diagnostic_escapes_an_authored_filename(self):
        path = "file\u061c\u200e\u200d.toml"
        stderr = io.StringIO()
        with patch.object(cli.config, "load", side_effect=OSError(path)), redirect_stderr(stderr):
            self.assertEqual(cli.main(["--config", path, "ping"]), 2)
        self.assertIn("file\\u061c\\u200e\u200d.toml", stderr.getvalue())


class Presentation(unittest.TestCase):
    def test_RP105_expansion_source_walk_carries_spans_without_a_text_mark(self):
        sources = tuple(overview.Source(ref, ("A",), (), spans=(0,)) for ref in ("target", "key", "basis"))
        line = overview.Line("handle", "Coordination", "scope",
                             {"value": "decision text", "key": {"key_id": "key", "labels": {"en": "name"}}}, sources)
        result = test_overview._pack([line], None, None, 4, False, 0, None, "full", "L0", "expand",
                                     "selection", lambda kind, *_: kind, "release", 4000, refsize.StandInTokens(),
                                     source_offset=2)
        self.assertEqual(json.loads(result.result)["sources"],
                         [{"revision_id": "basis", "classes": ["A"], "spans": [0]}])
        self.assertNotIn("support unassessed", result.text)

    def test_RP105_hostcheck_escapes_human_output_and_preserves_json(self):
        finding = {"level": "WARN", "check": "data-directory", "summary": "mount\u202e", "detail": "detail\u061c",
                   "action": "action\u200f"}
        report = {"findings": [finding], "run": {}}
        client = Mock(hello={}, **{"call.return_value": report})
        for options in ([], ["--json"]):
            with self.subTest(options=options), patch.object(cli.config, "load"), \
                    patch.object(cli, "_client", return_value=nullcontext(client)), redirect_stdout(io.StringIO()) as out:
                self.assertEqual(cli.main(["hostcheck", *options]), 0)
                if options:
                    self.assertEqual(json.loads(out.getvalue()), report)
                else:
                    for shown in ("mount\\u202e", "detail\\u061c", "action\\u200f"):
                        self.assertIn(shown, out.getvalue())
                    self.assertNotIn("\u202e", out.getvalue())

    def test_RP105_context_shortens_within_the_escaped_range(self):
        sizer = refsize.StandInTokens()
        text = ("abc \u061c" * 35).strip()
        longer = ("abc \u061c" * 20).strip()
        hit = {"revision_ref": "source", "source_classes": ["A"],
               "attribution": {"channel": "direct_entry", "witness": "owner"}}
        bound = 430

        def page(excerpt):
            return test_overview._pack([], None, None, 4, False, 0, None, "excerpt", "L0", "get_context",
                                       "selection", lambda kind, *_: kind, "release", bound, sizer,
                                       retrieval=([({**hit, "excerpt": "abc"}, {**hit, "excerpt": excerpt}, [], ([], []))],
                                                  {"status": "complete"}, None))

        def quote(result):
            return json.loads(result.result)["retrieval"]["items"][0]["excerpt"]

        self.assertEqual(quote(page(longer)), longer)   # This much fits with the real page overhead.
        result = page(text)
        self.assertGreaterEqual(len(quote(result)), len(longer))
        self.assertLessEqual(sizer.count(result.result) + sizer.count(result.text), bound)

    def test_RP105_search_excerpt_and_task_limits_count_escaped_text(self):
        sizer = refsize.StandInTokens()
        text = ("abc \u061c" * 35).strip()
        quote = search._cut(text, sizer, search.EXCERPT_TOKENS)
        self.assertTrue(quote and text.startswith(quote))
        self.assertLessEqual(sizer.count(delivery.render(quote)), search.EXCERPT_TOKENS)
        self.assertFalse(delivery.task_ref_fits(sizer, "\u061c" * 24))

    def test_RP105_parser_init_and_tag_diagnostics_escape_authored_text(self):
        path = "name\u061c"
        with redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as exit_:
            cli.main(["ping", "--" + path])
        self.assertEqual(exit_.exception.code, 2)
        self.assertIn("--name\\u061c", err.getvalue())

        with patch.object(cli, "init", return_value=path), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(cli.main(["init"]), 0)
        self.assertEqual(out.getvalue().count("name\\u061c"), 2)
        self.assertNotIn(path, out.getvalue())

        client = Mock(hello={}, **{"call.return_value": {"target": new_id(), "tag": path, "warning": "Fixture."}})
        with patch.object(cli.config, "load"), patch.object(cli, "_client", return_value=nullcontext(client)), \
                patch.object(cli.terminal, "read", return_value=("{}", None)), redirect_stderr(io.StringIO()) as err:
            self.assertEqual(cli.main(["add-restriction-tag"]), 1)
        self.assertIn("name\\u061c", err.getvalue())
        self.assertNotIn(path, err.getvalue())

    def test_RP105_mcp_wire_escapes_controls_without_changing_the_id(self):
        wire = io.BytesIO()
        server = mcp.Server(None, wire, exit=self.fail)
        request_id = "fixture\u061c"
        server.handle({"jsonrpc": "2.0", "method": "ping", "id": request_id})
        self.assertEqual(json.loads(wire.getvalue())["id"], request_id)
        self.assertIn(b"fixture\\u061c", wire.getvalue())
        self.assertNotIn(request_id.encode(), wire.getvalue())
