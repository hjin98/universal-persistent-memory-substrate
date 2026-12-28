"""T36 and T46 (evidence 1.90 sections 2.2 and 4.4): the released overview against the reference
projection of every fact of D4 section 11, computed from a complete replay of the canonical commits."""
from datetime import datetime, timedelta, timezone
import json
from unittest.mock import patch

import psycopg
from psycopg.rows import dict_row

from upms import crypto, overview
from upms.capture import parse_payload_ref
from upms.ids import new_id
from upms.objectstore import ObjectUnavailable

from . import reference_overview as reference
from . import test_coordination
from .test_increment16c_db import BatchFixture
from .test_session_capture import NONE, fields

NOTICE = ("a newer checkpoint that you cannot read may exist."      # D4 11.1, Amendment 16
          " A status change or conflict that you cannot read may also exist.")

NO_COPY = "Backup: no verified off-machine archive; see upms backup status"             # D4 14.5

TABLES = ("record", "event", "rendering", "key_registry_entry", "coordination", "coordination_action", "control",
          "tombstone", "session_grant", "session", "scope_config")


# What every line has, whatever it says (D4 11.2): its handle, scope, sources, classes, tags and state.
WRAPPER = {"handle", "title", "scope", "sources", "source_classes", "tags", "stale", "partial", "label"}


def canonical_tables(case) -> dict:
    """Every canonical row that the reference replays, with the protected fields opened."""
    with psycopg.connect(case.core_dsn, row_factory=dict_row) as conn:
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        tables = {table: conn.execute(f"SELECT * FROM canonical.{table} WHERE tenant_id=%s", (case.tenant,)).fetchall()
                  for table in TABLES}
        keys = {row["subject_ref"]: row for row in conn.execute(
            "SELECT subject_ref,key_id,key_version,wrapped_key,scope_key_ref FROM canonical.key_inventory"
            " WHERE tenant_id=%s AND key_kind='unit_data' AND wrapped_key IS NOT NULL", (case.tenant,))}

    def opened(revision, purpose, sealed):
        row = keys.get(revision)
        if row is None or sealed is None:
            return None
        key = case.inst.committer.unwrap(row["key_id"], row["key_version"], revision, bytes(row["wrapped_key"]),
                                         row["scope_key_ref"])
        return crypto.open_sealed(key, case.tenant, revision, purpose, bytes(sealed))

    for purpose, table, blank in (("registry", "key_registry_entry", {"identifier": None, "labels": {}}),
                                  ("coordination", "coordination", {"value": None, "purpose": None})):
        for row in tables[table]:
            raw = opened(row["revision_id"], purpose, row["sealed"])
            row.update({**blank, **(json.loads(raw) if raw else {})})
    for row in tables["coordination"]:
        span = row["effective_interval"]
        row["effective_interval"] = None if span is None else (span.lower, span.upper)
    for row in tables["event"]:
        unit, digest, _ = parse_payload_ref(row["payload_ref"])
        try:
            raw = opened(unit, "payload", case.inst.store.get(unit, digest))
        except ObjectUnavailable:
            raw = None
        if raw is not None:
            raw = json.loads(raw) if row["channel"] == "task_checkpoint" else raw.decode()
        row["body"] = raw
    return tables


def _who(text):
    return ("session", text[8:]) if text.startswith("session:") else ("person", text)


def _when(text):
    return None if text is None else datetime.fromisoformat(text)


class Reading:
    """What a reader learns from the released pages alone. It is given nothing else."""

    def __init__(self, pages):
        self.pages = pages
        self.notices, self.start = {page.get("notice") for page in pages}, None
        self.coordination, self.checkpoints, self.controls, self.events = {}, {}, {}, {}
        self.grants, self.changes, self.strange, self.lines = {}, [], [], []
        for page in pages:
            for line in page["lines"]:
                self.take(line)

    def of(self, ref):
        return [line for line in self.lines if line.get("revision_id") == ref]

    def take(self, line):
        cited = {source["revision_id"]: set(source["classes"]) for source in line["sources"]}
        self.lines.append(line)
        kind, ref = line["kind"], line.get("revision_id")
        if line["title"] == "Coordination":
            decision, key = line.get("decision"), line["key"]
            self.coordination[ref] = {
                "kind": kind, "labels": key["labels"], "system": key.get("system"), "identifier": key.get("identifier"),
                "value": line["value"], "author": _who(line["author"]),
                "status": "recorded" if line["recorded"] and line["status"] == "open" else line["status"],
                "due": _when(line["due"]), "overdue": line["overdue"],
                "conflicts": {(item["revision_id"], _who(item["author"])) for item in line["conflicts"]},
                "cues": set(line["possible_duplicate_key"]),
                "decision": None if decision is None else {
                    "kind": decision["kind"], "status": decision["status"], "decider": decision["decider"],
                    "authority": decision["authority_basis_ref"], "purpose": decision["purpose"],
                    "interval": tuple(map(_when, decision["effective_interval"])),
                    "labels": {reference.INTERPRETATION if "interpretation" in label else label
                               for label in decision["labels"]}}}
        elif kind == "task_checkpoint" and "checkpoint" in line:
            body = line["checkpoint"]
            self.checkpoints[body["task_ref"]] = {
                "revision": ref, "author": _who(line["author"]), "time": _when(line["time"]),
                **{name: body[name] for name in ("objective", "open_questions", "blockers", "next_steps",
                                                 "decision_refs", "obligation_refs", "artifact_refs")},
                "confirmed_work": [(item["text"], item["evidence_refs"],
                                    item.get("status") == "claimed by " + line["author"])
                                   for item in body["confirmed_work"]]}
        elif line["title"] == "Control" and kind == "session_grant":
            self.grants[_when(line["time"])] = self.grants.get(_when(line["time"]), 0) + 1
        elif line["title"] == "Control":
            self.controls[ref] = kind
        elif kind == "change":
            self.changes.append((_when(line["time"]), set(cited)))
        elif line["title"] == "Recent event":
            event, = cited
            self.events[event] = {"observed": (_when(line["time"]), line["time_precision"]), "source": kind,
                                  "author": _who(line["author"]), "quoted": line.get("excerpt")}
        elif kind == "overlay_start" and self.start is None:
            self.start = ref, line.get("task_ref"), _when(line["time"])
        else:
            self.strange.append(line)


def disagreements(facts, seen, level, session) -> list:
    """Where the released pages and the reference differ. What D4 leaves open is neither asked nor refused."""
    out = []

    def same(name, expected, actual, skip=()):
        for ref in expected.keys() | actual.keys():
            if ref not in skip and expected.get(ref) != actual.get(ref):
                out.append((name, ref, expected.get(ref), actual.get(ref)))

    open_overdue = {ref for ref, row in facts.coordination.items() if row["overdue"] is None}
    for ref in open_overdue & seen.coordination.keys():
        seen.coordination[ref]["overdue"] = None
    for ref, peer in (item for item, why in facts.undecided.items() if why == "cue_after_close"):
        if ref in seen.coordination:
            seen.coordination[ref]["cues"].discard(peer)
    same("coordination", facts.coordination, seen.coordination)
    for ref, row in facts.coordination.items():                    # 12.1 item 3: rendered so, never as in force
        shown = json.dumps(seen.of(ref), ensure_ascii=False)
        stated = row["decision"] and "decided by {decider} under {authority} for {quoted}, effective ".format(
            **row["decision"], quoted=json.dumps(row["decision"]["purpose"], ensure_ascii=False))
        if stated and json.dumps(stated, ensure_ascii=False)[1:-1] not in shown or "in force" in shown:
            out.append(("decision rendering", ref, row["decision"], shown))
    same("checkpoint", facts.checkpoints, seen.checkpoints,
         {item[1] for item in facts.undecided if isinstance(item, tuple) and item[0] == "task"})
    same("control", facts.controls, seen.controls, facts.undecided)
    same("grant", facts.grants, seen.grants, facts.undecided)

    for ref in facts.events.keys() | seen.events.keys():
        want, got = facts.events.get(ref), seen.events.get(ref)
        if want is None or got is None:
            if ref not in facts.undecided:
                out.append(("event", ref, want, got))
            continue
        if (want["observed"], want["source"]) != (got["observed"], got["source"]) or (
                want["author"] not in (None, got["author"])):
            out.append(("event attribution", ref, want, got))
        if got["quoted"] is not None and (want["quote"] is False or got["quoted"] not in want["text"]):
            out.append(("event quotation", ref, want, got))

    if seen.notices != {None if session is None else NOTICE}:     # on each page for a session, never for the owner
        out.append(("checkpoint notice", None, session, seen.notices))
    warned = {page.get("backup_warning") for page in seen.pages}  # D4 14.5: this store never had an archive
    if warned != {NO_COPY if level == "L0" else None}:
        out.append(("backup warning", None, level, warned))
    if seen.start != facts.start:
        out.append(("start of the overlay", None, facts.start, seen.start))
    if facts.changes is not None:
        served = {}
        for at, refs in seen.changes:
            place = [position for position, (time, records, grants) in facts.changes.items()
                     if time == at and (refs & records or not records and grants)]
            if len(place) != 1:
                out.append(("change of no expected commit", at, None, refs))
                continue
            _, records, grants = facts.changes[place[0]]
            # The entry of a grant change names no record: its source is an opaque identity.
            served.setdefault(place[0], set()).update(refs if records else ())
        same("change", {position: records for position, (_, records, _) in facts.changes.items()}, served)
    for page in seen.pages:
        if (page["earlier_changes"] is not None if facts.earlier is None else page["earlier_changes"] is None
                or not facts.earlier[0] <= page["earlier_changes"] <= facts.earlier[1]):
            out.append(("earlier changes", None, facts.earlier, page["earlier_changes"]))
        if level == "L0" and page["coverage"] != facts.coverage:
            out.append(("coverage", None, facts.coverage, page["coverage"]))
        if page["stale"] or page["partial"] or not page["consistency_token"]:
            out.append(("currency", None, "current", {name: page[name] for name in ("stale", "partial")}))

    # Sources, classes and tags of every line (11.2), and nothing beyond the listed items.
    opaque = {source["revision_id"] for line in seen.lines for source in line["sources"]
              if source["revision_id"] not in facts.classes}
    for line in seen.lines:
        cited = {source["revision_id"]: set(source["classes"]) for source in line["sources"]}
        for ref, classes in cited.items():
            if ref in opaque:
                if line["kind"] not in {"session_grant", "change"} or classes != {"A"}:
                    out.append(("source is no canonical record", ref, None, line))
            elif classes != facts.classes[ref]:
                out.append(("source classes", ref, facts.classes[ref], classes))
            elif ref not in facts.usable and ref not in facts.needs.get(line.get("revision_id"), ()):
                out.append(("withdrawn source", ref, None, line))
        if not facts.needs.get(line.get("revision_id"), set()) <= cited.keys():
            out.append(("missing sources", line.get("revision_id"), facts.needs[line["revision_id"]], set(cited)))
        if set(line["source_classes"]) != set().union(*cited.values()) or set(line["tags"]) != set().union(
                *(facts.tags.get(ref, set()) for ref in cited)):
            out.append(("line classes or tags", line.get("revision_id"), cited, line))
    out.extend(("line of no listed item", line["kind"], None, line) for line in seen.strange)
    said = json.dumps(seen.pages, ensure_ascii=False)
    out.extend(("text that may not be shown", ref, None, text) for ref, text in facts.withheld_text.items()
               if text in said)
    return out


class OverviewReplay(BatchFixture):
    adapter = True
    decision = test_coordination.DecisionIntegrity.decision

    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")
        self.inst.delivery.initial_allowance = 10_000_000          # the task budget is not this case's subject
        # Nor is the 200 ms budget, except where a test sets it. A busy machine must not decide a comparison.
        patcher = patch.object(overview, "SCAN_SECONDS", 30)
        patcher.start()
        self.addCleanup(patcher.stop)

    def read_pages(self, conn=None, level="L0"):
        """The released pages, in order, and the text that the agent reads."""
        pages, texts, token = [], [], None
        for _ in range(80):
            out = self.send(conn or self.mcp, "get_overview", level=level,
                            **({"continuation_token": token} if token else {}))
            self.assertIsNone(self.envelope(out)["error"], out)
            self.assertIsNotNone(out["result"], out)
            pages.append(json.loads(out["result"]))
            texts.append(out["content"])
            token = pages[-1]["continuation_token"]
            if token is None:
                self.assertEqual(sum(len(page["lines"]) for page in pages), pages[0]["total"])
                return pages, "\n".join(texts)
        self.fail("the overview did not finish paging")

    def facts(self, conn=None):
        return reference.project(canonical_tables(self), reference.Reader((conn or self.mcp).session_id, self.ids["owner"]),
                                 datetime.now(timezone.utc))

    def agree(self, conn=None, levels=("L0", "L1")):
        """Read, replay and compare. Returns the reference's facts and what the reader saw at the first level."""
        first = None
        for level in levels:
            pages, text = self.read_pages(conn, level)
            seen, facts = Reading(pages), self.facts(conn)
            self.assertEqual(disagreements(facts, seen, level, (conn or self.mcp).session_id), [], level)
            self.text_agrees(seen, text)
            for ref, row in seen.coordination.items():             # the agent reads the text, not the JSON
                item, = [line for line in seen.of(ref) if line["title"] == "Coordination"]
                line, = [part for part in text.splitlines() if f"[{item['handle']}]" in part]
                self.assertIn(row["value"], line)
                self.assertIn(item["author"], line)
                self.assertIn(item["status"], line)
                if row["decision"]:
                    for label in row["decision"]["labels"] - {reference.INTERPRETATION}:
                        self.assertIn(label, line)
            first = first or (facts, seen)
        return first

    def text_agrees(self, seen, text):
        """W-51: the text of each line carries the key, the time and the change of its data; a locator carries
        time, source and author alone."""
        rows = text.splitlines()
        for item in seen.lines:
            row, = [row for row in rows if f"[{item['handle']}]" in row]
            for name in ("key", "time", "time_precision", "changes"):
                stated = json.dumps(item[name], sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")) if item.get(name) or name == "time" and name in item else None
                self.assertEqual(f'"{name}":' in row, stated is not None, (name, row))
                if stated is not None:
                    self.assertIn(f'"{name}":{stated}', row)
            if item["kind"] == "overlay_start":
                self.assertIn(item["revision_id"], row)
                self.assertIn(json.dumps(item.get("task_ref")), row)
            if item["title"] == "Recent event" and set(item["source_classes"]) & {"R", "X"}:
                self.assertEqual(item.keys() - WRAPPER, {"kind", "time", "time_precision", "author"})
        self.seen_kinds = getattr(self, "seen_kinds", set()) | {item["title"] for item in seen.lines}

    def dated(self, delta):
        """Commits made as if `delta` ago."""
        begin = self.inst.committer._begin
        return patch.object(self.inst.committer, "_begin",
                            side_effect=lambda conn: (begin(conn)[0], datetime.now(timezone.utc) - delta))

    def capture_text(self, text):
        """Text that the owner typed: source class A."""
        reply = self.ok(self.owner, "capture_direct", request_id=new_id(), text=text,
                        input_modes=[[0, len(text.encode()), "A"]])
        self.assertEqual(reply["outcome"], "committed", reply)
        return reply["result"]["revision_id"]

    def reuse(self, key_of, conn=None, choice="reuse", **fields_):
        """A record under the key of an earlier one, or a supersession of it."""
        args, offer = self.offer(conn, **fields_)
        named = key_of["key_id"] if choice == "reuse" else key_of["revision_id"]
        env = self.write(args, offer, {choice: named}, conn)
        self.assertIsNone(env["error"])
        return env["result"]


class RichMemory(OverviewReplay):
    """T36: a memory with every item of D4 11.1 in it, read by a fresh model."""

    def fill(self):
        """Two sessions and the owner write. Labels share no word unless a duplicate cue is wanted."""
        made, peer = {}, self.session()
        with self.dated(timedelta(days=10)):
            made["old event"] = self.capture_text("Obsolete kiln schedule.")
            made["old promise"] = self.create(key="granary", value="Repaint the granary.")
        with self.dated(timedelta(days=7, hours=1)):
            self.capture_text("Just beyond the week.")
        with self.dated(timedelta(days=6, hours=23)):
            made["old but recent"] = self.capture_text("Just inside the week.")

        # Events of the classes A, M, R and X, with a known and an unknown time.
        made["typed"] = self.capture_text("The owner typed this sentence.")
        made["note"] = self.own("The agent noted this sentence.")
        made["relayed"] = self.turn(role="user", text="Relayed words stay out.", frame={"time": "unknown"})["revision_id"]
        made["tool"] = self.turn(role="tool", text="Tool output stays out.")["revision_id"]
        made["rendering"] = self.applied_rendering(made["typed"])

        # Obligations: overdue, in conflict with another session's, similar in name, and one hidden record.
        late = datetime(2026, 1, 5, tzinfo=timezone.utc).isoformat()
        made["promise"] = self.create(key="migration", value="Finish on Monday.", due=late)
        made["rival"] = self.reuse(made["promise"], peer, key="migration", value="Finish on Friday.")
        made["agreeing"] = self.reuse(made["promise"], key="migration", value="Finish on Monday.")
        made["lookalike"] = self.create(key="migration helper", value="Write the helper.")
        made["hidden"] = self.reuse(made["promise"], key="migration", value="Concealed intention.")
        self.assertEqual(self.ok(self.owner, "add_restriction_tag", request_id=new_id(), tag="embargo",
                                 target=made["hidden"]["revision_id"])["outcome"], "committed")
        made["claim"] = self.create(kind="ownership_claim", key="parser", value="Mine.")
        made["second claim"] = self.reuse(made["claim"], peer, kind="ownership_claim", key="parser", value="Mine.")
        made["blocker"] = self.create(kind="blocker", key="licence", value="Waiting for counsel.")
        made["agreement"] = self.create(kind="interface_agreement", key={"system": "tracker", "identifier": "#41"},
                                        choice={"new": {"label": "接口", "language": "zh-Hans"}}, value="Bytes, not text.")
        # Attempts by a session that is not the author change nothing and are shown as conflicts.
        self.assertEqual(self.close_record(made["blocker"]["revision_id"], "released", peer)["result"]["status"],
                         "conflict")
        made["usurper"] = self.reuse(made["old promise"], peer, "supersede", key="granary", value="Demolish the granary.")
        # Closed records leave.
        for status in ("fulfilled", "released", "withdrawn"):
            made[status] = self.create(key="closed" + status, value="Gone when " + status + ".")
        made["replaced"] = self.create(key="superseding", value="Version one.")
        made["successor"] = self.reuse(made["replaced"], choice="supersede", key="superseding", value="Version two.")

        # Decisions: reported on an interpretation, a retracted note, a withdrawn record and a deleted event.
        withdrawn_note, doomed = self.own("A note that its author takes back."), self.direct("Body of the doomed basis.")
        made["decision"] = self.create(kind="decision", key="database", value="Use the relational store.",
                                       decision=self.decision([made["rendering"], withdrawn_note, doomed]))
        made["plain decision"] = self.create(
            self.owner, kind="decision", key="colour", value="Paint it green.",
            decision=self.decision([made["withdrawn"]["revision_id"], made["typed"]], decision_kind="inquiry",
                                   effective_interval=["2026-01-01T00:00:00Z", "2027-01-01T00:00:00Z"]))
        for status in ("fulfilled", "released", "withdrawn"):
            self.assertIsNone(self.close_record(made[status]["revision_id"], status)["error"])

        # Controls of every listed kind.
        self.applied("correct", withdrawn_note, retraction=True)
        made["wrong"] = self.capture_text("The misheard sentence.")
        made["right"] = self.applied("correct", made["wrong"], conn=self.owner, replacement="The proper sentence.")
        muted, restored = self.capture_text("A muted remark."), self.capture_text("A restored remark.")
        self.applied("suppress", muted, conn=self.owner)
        self.applied("suppress", restored, conn=self.owner)
        self.applied("lift_suppression", restored, conn=self.owner)
        made["restored"] = restored
        self.applied("redact", self.capture_text("Secret 4711 then harmless."), conn=self.owner,
                     remove_spans=[{"byte_start": 0, "byte_end": 12}])
        self.applied("correct", made["typed"], conn=self.owner, language_tag={"span": 0, "tag": "en-GB"})
        made["deletion"] = self.drop([doomed])["deletion_id"]
        (prior,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id=%s", (self.scope,))
        self.assertEqual(self.ok(self.owner, "set_permissions", request_id=new_id(), scope_id=self.scope,
                                 expected_revision=prior, entries=[{"who": "owner", "rights": "rwcm"},
                                                                   {"who": "other", "rights": "----"}])["outcome"],
                         "committed")
        self.assertEqual(self.revise(read=True)["result"]["outcome"], "committed")
        return made

    def save(self, task, objective, **changes):
        saved = self.checkpoint({**fields(task), "objective": objective, "decision_refs": [], "obligation_refs": [],
                                 "artifact_refs": [], "confirmed_work": [], **changes}, declarations=NONE)
        self.assertIsNone(saved["error"], saved)
        return saved["result"]["revision_id"]

    # The fixed questions. Each is put to the released L0 pages and to the reference.
    QUESTIONS = {
        "Which obligations are overdue, and whose are they?": lambda m: {
            (row["value"], row["author"]) for row in m.coordination.values() if row["overdue"]},
        "Which records contradict each other?": lambda m: {
            frozenset({row["value"], m.coordination[peer]["value"]}) for row in m.coordination.values()
            for peer, _ in row["conflicts"] if peer in m.coordination},
        "What was decided, by whom, and with which qualifications?": lambda m: {
            (row["value"], row["decision"]["decider"], row["decision"]["status"], frozenset(row["decision"]["labels"]))
            for row in m.coordination.values() if row["decision"]},
        "What blocks the work?": lambda m: {
            row["value"] for row in m.coordination.values() if row["kind"] == "blocker"},
        "Where does each open task stand, and what comes next?": lambda m: {
            task: (row["objective"], tuple(row["next_steps"])) for task, row in m.checkpoints.items()},
        "What has been corrected, muted, removed or re-permitted?": lambda m: sorted(m.controls.values()),
        "What happened lately?": lambda m: {(row["source"], row["observed"]) for row in m.events.values()},
        "What does this memory not check?": lambda m: m.coverage if isinstance(m, reference.Facts) else
            next(iter({page["coverage"] for page in m.pages})),
    }

    def answers(self, memory):
        return {question: answer(memory) for question, answer in self.QUESTIONS.items()}

    def test_T36_scripted_l0_reader_agrees_with_canonical_replay_after_correction(self):
        made = self.fill()
        # Without a checkpoint: the last seven days and a count of what came before.
        facts, seen = self.agree()
        self.assertEqual(facts.earlier[0], 3)
        fresh = self.session()
        facts, seen = self.agree(fresh)
        answers = self.answers(seen)
        self.assertEqual(answers, self.answers(facts))
        # What the authored fixture says, so that reader and reference cannot be wrong together.
        me, who = ("session", self.mcp.session_id), self.ids["owner"]
        self.assertEqual(answers["Which obligations are overdue, and whose are they?"], {("Finish on Monday.", me)})
        self.assertEqual(answers["Which records contradict each other?"], {
            frozenset({"Finish on Monday.", "Finish on Friday."}), frozenset({"Mine."}),
            frozenset({"Repaint the granary.", "Demolish the granary."})})
        self.assertEqual(answers["What was decided, by whom, and with which qualifications?"], {
            ("Use the relational store.", who, "reported", frozenset({
                reference.INTERPRETATION, reference.WITHDRAWN, reference.NO_ROUTES, reference.DELETED_LINK})),
            ("Paint it green.", who, "reported", frozenset({reference.WITHDRAWN}))})
        self.assertEqual(answers["What blocks the work?"], {"Waiting for counsel."})
        self.assertEqual(answers["What has been corrected, muted, removed or re-permitted?"], sorted(
            ["correction"] * 3 + ["suppression"] * 3 + ["redaction", "deletion_request", "permission_revision"]))
        self.assertEqual(seen.coordination[made["lookalike"]["revision_id"]]["cues"],
                         {made[name]["revision_id"] for name in ("promise", "rival", "agreeing")})
        self.assertNotIn("Concealed intention.", json.dumps(seen.pages))
        self.assertTrue({made["typed"], made["note"], made["relayed"], made["tool"], made["old but recent"],
                         made["right"]["revision_id"], made["restored"]} <= seen.events.keys())
        self.assertNotIn(made["old event"], seen.events)

        # With checkpoints: the latest one of each open task, and the changes since the reader's last.
        # Random identities move the longest checkpoint across the page limit, where references in the author's own
        # words give way (tests/test_p87.py). Here every reference is compared, so the pages have a little more room.
        roomy = patch.dict(overview.LEVEL_LIMITS, L0=1600)
        roomy.start()
        self.addCleanup(roomy.stop)
        self.save("ship it", "A stale objective")
        proof = self.capture_text("The build passed.")
        self.save("ship it", "Ship the release", next_steps=["tag it"], decision_refs=[made["decision"]["revision_id"]],
                  obligation_refs=[made["promise"]["revision_id"]], artifact_refs=[proof, "src/ship.py", "commit 3d58c86"],
                  confirmed_work=[{"text": "built", "evidence_refs": [proof]}, {"text": "announced"},
                                  {"text": "tested", "evidence_refs": ["CI run 812"]}])
        self.save("dead end", "Abandoned objective", task_state="closed")
        self.save("explore", "Look around", next_steps=["read more"])
        self.capture_text("After the last checkpoint.")
        self.create(key="harbour", value="Dredge the harbour.")
        facts, seen = self.agree()
        self.assertEqual(self.answers(seen), self.answers(facts))
        self.assertEqual(self.answers(seen)["Where does each open task stand, and what comes next?"],
                         {"ship it": ("Ship the release", ("tag it",)), "explore": ("Look around", ("read more",))})
        self.assertEqual(seen.checkpoints["ship it"]["confirmed_work"],
                         [("built", [proof], False), ("announced", [], True), ("tested", ["CI run 812"], True)])
        self.assertEqual(seen.checkpoints["ship it"]["artifact_refs"], [proof, "src/ship.py", "commit 3d58c86"])
        self.assertEqual(len(seen.changes), 2)
        self.agree(fresh)

        # The correction shows in the next release, with the outbox untouched.
        before = self.sql("SELECT count(*) FROM serving.hub_change")
        updated = self.applied("correct", made["promise"]["revision_id"], replacement="Finish on Tuesday.")["revision_id"]
        facts, seen = self.agree(levels=("L0",))
        self.assertNotIn(made["promise"]["revision_id"], seen.coordination)
        self.assertEqual(seen.coordination[updated]["value"], "Finish on Tuesday.")
        self.assertEqual(self.sql("SELECT count(*) FROM serving.hub_change"), before)
        self.assertEqual(before, [(0,)])
        self.assertLessEqual({"Coordination", "Control", "Recent event", "Change", "Task checkpoint", "Changes since"},
                             self.seen_kinds)
        # The outbox then catches up and changes nothing.
        self.inst.projection.drain_ready(1024)
        self.assertGreater(self.sql("SELECT count(*) FROM serving.hub_change")[0][0], 30)
        self.agree()


class PausedOutbox(OverviewReplay):
    """T46: every step is read before the outbox has delivered it."""

    def lag(self):
        """Commits that the projection's consumer has not seen."""
        return self.sql("SELECT count(*) FROM canonical.outbox WHERE tenant_id=%s AND outbox_position >"
                        " (SELECT coalesce(max(outbox_position),0) FROM serving.hub_change WHERE tenant_id=%s)",
                        (self.tenant, self.tenant))[0][0]

    def test_T46_paused_consumer_conflict_and_closures_match_complete_replay(self):
        settled = self.create(key="settled", value="Known to the projection.")
        self.capture_text("Seen by the outbox.")
        self.inst.projection.drain_ready(1024)                     # and from here on it is paused
        self.assertEqual(self.lag(), 0)
        rival_session, steps = self.session(), 0

        def step(present, absent=()):
            nonlocal steps
            steps += 1
            self.assertGreaterEqual(self.lag(), steps)
            _, seen = self.agree()
            values = {ref: row["value"] for ref, row in seen.coordination.items()}
            self.assertEqual(values, {settled["revision_id"]: "Known to the projection.", **present})
            for ref in absent:
                self.assertNotIn(ref, seen.coordination)
            return seen

        first = self.create(key="orientation", value="Keep the first plan.")
        one = {first["revision_id"]: "Keep the first plan."}
        step(one)
        other = self.reuse(first, rival_session, key="orientation", value="Use the second plan.")
        two = {**one, other["revision_id"]: "Use the second plan."}
        seen = step(two)
        self.assertEqual({ref: seen.coordination[ref]["conflicts"] for ref in two}, {
            first["revision_id"]: {(other["revision_id"], ("session", rival_session.session_id))},
            other["revision_id"]: {(first["revision_id"], ("session", self.mcp.session_id))}})
        # Superseded, fulfilled, released and withdrawn: each leaves the exact lines at once.
        heir = self.reuse(first, choice="supersede", key="orientation", value="Keep the third plan.")
        step({other["revision_id"]: "Use the second plan.", heir["revision_id"]: "Keep the third plan."},
             [first["revision_id"]])
        self.assertIsNone(self.close_record(heir["revision_id"], "fulfilled")["error"])
        step({other["revision_id"]: "Use the second plan."}, [heir["revision_id"]])
        self.assertIsNone(self.close_record(other["revision_id"], "released", rival_session)["error"])
        step({}, [other["revision_id"]])
        last = self.create(key="regret", value="A record to withdraw.")
        self.assertIsNone(self.close_record(last["revision_id"], "withdrawn")["error"])
        # W-9: a span that nothing has indexed and an event that nothing has processed add no known line.
        self.own("Issue #642 is owned by nobody yet.")
        step({}, [last["revision_id"]])

        # Beyond the scan budget the hub says so and gives no current token.
        with patch.object(overview, "SCAN_COMMITS", 2):
            pages, _ = self.read_pages()
        for page in pages:
            self.assertTrue(page["stale"] and page["partial"])
            self.assertIsNone(page["consistency_token"])
            self.assertTrue(all(line["stale"] and line["partial"] for line in page["lines"]))

        # The caught-up projection says what the complete replay says.
        self.inst.projection.drain_ready(1024)
        self.assertEqual(self.lag(), 0)
        self.agree()
