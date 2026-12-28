"""P58: what a save, a read and an answer look up does not grow with the store.

Each case runs the product's own call and explains the statements that it sent. Sequential scans are made
costly, so a lookup that has no index of its own still reads its table whole and fails here.

P68: the access of many coordination records is asked for together (``Together``). It keeps the engine cap,
the order of the records and the rules on removed keys (``SharedKey``, ``Limits``, ``Released``)."""
from __future__ import annotations

import json
import time
from types import SimpleNamespace
from unittest import mock

from upms import (analyzer, authz, coordination, crypto, deletion, discover, graph, overview, reads, release,
                  rendering, search)
from upms.ids import new_id

from .test_coordination import CoordinationCase
from .test_increment11a_db import word
from .test_increment11e_db import RetrievalFixture
from .test_lifecycle import LifecycleCase


class Explained:
    """A connection that also explains each statement it is given."""

    def __init__(self, conn):
        self.conn, self.plans = conn, []

    def __getattr__(self, name):
        return getattr(self.conn, name)

    def execute(self, query, params=(), **options):
        (plan,), = self.conn.execute("EXPLAIN (FORMAT JSON) " + query, params, prepare=False).fetchone()
        self.plans.append(plan["Plan"])
        return self.conn.execute(query, params, **options)


def nodes(plan):
    yield plan
    for part in plan.get("Plans", ()):
        yield from nodes(part)


def counted(conn, tenant, caller, scopes):
    """The coordination records that a count finds."""
    found, conn = [], SimpleNamespace(execute=conn.execute, batch_size=lambda: 256)
    discover._coordination(conn, tenant, caller, scopes, {}, lambda: None, narrowed={},
                           visit=lambda *record: found.append(record))
    return found


class Lookups(CoordinationCase):
    def explained(self, act):
        """The nodes of the plans of what ``act`` sends."""
        with reads.read_snapshot(self.core_dsn) as conn:
            conn.execute("SET LOCAL enable_seqscan = off")
            watched = Explained(conn)
            act(watched)
        return [node for plan in watched.plans for node in nodes(plan)]

    def looks_up(self, found, index, column):
        """One node uses ``index`` to find the asked values of ``column``."""
        self.assertTrue(any(node.get("Index Name") == index and column in node.get("Index Cond", "")
                            for node in found), (index, [(n["Node Type"], n.get("Index Name")) for n in found]))

    def caller(self, **options):
        return authz.Caller(self.ids["owner"], self.mcp.session_id, **options)

    def store_of(self, size, like, kind):
        """``size`` more records in the store, without a text."""
        self.sql("INSERT INTO canonical.record (revision_id, tenant_id, commit_position, committed_at, logical_id,"
                 " kind, home_scope, owner, schema_version, source_classes)"
                 " SELECT 'store-' || g, tenant_id, commit_position, committed_at, 'store-' || g, %s, home_scope,"
                 " owner, schema_version, source_classes FROM canonical.record, generate_series(1, %s) g"
                 " WHERE revision_id = %s", (kind, size, like))
        self.addCleanup(self.sql, "DELETE FROM canonical.record WHERE revision_id LIKE 'store-%%'")
        self.addCleanup(self.sql, "DELETE FROM canonical.rendering WHERE revision_id LIKE 'store-%%'")

    def test_the_processing_of_a_revision_is_looked_up(self):
        note = self.note(text="one note")["result"]["revision_id"]
        targets = []
        found = self.explained(lambda conn: targets.append(reads.target(conn, self.caller(), self.tenant, note)))
        self.assertEqual([(kind, outcome) for kind, _, outcome in targets[0].processing],
                         [("language_tags", "uncertain"), ("language_tags", "completed")])
        self.looks_up(found, "input_manifest_revisions", "input_revisions")
        self.looks_up(found, "processing_manifest", "input_manifest_ref")

    def test_work_recorded_in_one_commit_keeps_its_order(self):
        """The answer lists the work in the order in which it was written, which the lookup must not change."""
        note = self.note(text="one note worked on")["result"]["revision_id"]
        (attempt, manifest), *_ = self.sql(
            "SELECT p.revision_id, m.manifest_id FROM canonical.processing p JOIN canonical.input_manifest m"
            " ON m.manifest_id = p.input_manifest_ref WHERE m.input_revisions->0->>'revision_id' = %s", (note,))
        self.store_of(12, attempt, "processing")
        # The manifests were written the other way round.
        for table, order in (("input_manifest", "DESC"), ("processing", "ASC")):
            self.sql(f"INSERT INTO canonical.{table} SELECT (jsonb_populate_record(t, jsonb_build_object("
                     "'manifest_id', 'store-' || g, 'revision_id', 'store-' || g, 'input_manifest_ref', 'store-' || g,"
                     f" 'program_version', 'program ' || g))).* FROM canonical.{table} t, generate_series(1, 12) g"
                     f" WHERE t.{'manifest_id' if table == 'input_manifest' else 'revision_id'} = %s ORDER BY g {order}",
                     (manifest if table == "input_manifest" else attempt,))
        self.addCleanup(self.sql, "DELETE FROM canonical.input_manifest WHERE manifest_id LIKE 'store-%%'")
        self.addCleanup(self.sql, "DELETE FROM canonical.processing WHERE revision_id LIKE 'store-%%'")
        with reads.read_snapshot(self.core_dsn) as conn:
            for scans in ("on", "off"):
                conn.execute(f"SET LOCAL enable_seqscan = {scans}")
                work = [version for _, version, _ in reads.target(conn, self.caller(), self.tenant, note).processing]
                self.assertEqual([version for version in work if version.startswith("program ")],
                                 [f"program {number}" for number in range(1, 13)])

    def test_the_releases_of_a_session_are_looked_up(self):
        note = self.note(text="one note to read")["result"]["revision_id"]
        self.expand(revision=note, task_ref="task")
        caller = self.caller()
        allowance = self.inst.delivery.allowance(caller, "task")
        spent, = self.sql("SELECT sum(coalesce(c_ref, 0) + g_ref) FROM canonical.release WHERE session_id = %s"
                          " AND task_key = %s", (caller.session_id, allowance.task_key))[0]
        self.assertGreater(spent, 0)
        left = []
        found = self.explained(lambda conn: left.append(
            release.allowance_remaining(conn, self.tenant, caller.session_id, allowance)))
        self.assertEqual(left, [allowance.initial - spent])
        self.looks_up(found, "release_session", "session_id")

    def test_the_renderings_that_link_to_a_corrected_record_are_looked_up(self):
        note = self.note(text="one linked note")["result"]["revision_id"]
        self.store_of(3000, note, "rendering")
        self.sql("INSERT INTO canonical.rendering (revision_id, tenant_id, commit_position, committed_at, of_revision,"
                 " of_span, edit_link_refs, sealed) SELECT revision_id, tenant_id, commit_position, committed_at, %s, 0,"
                 " jsonb_build_array(revision_id), '' FROM canonical.record WHERE revision_id LIKE 'store-%%'",
                 (self.note(text="their source")["result"]["revision_id"],))
        self.sql("ANALYZE canonical.rendering")
        found = self.explained(lambda conn: deletion._affected(conn, self.tenant, [note], tier="A"))
        self.looks_up(found, "rendering_links", "edit_link_refs")

    def test_p80_each_of_many_dependent_renderings_is_looked_up(self):
        """F-RP79-03: a restriction tag walks back from a text under the commit lock. Rendering n is one of, or links to,
        record n // 30, so the second step asks for 30 references and the third for 900."""
        size = 3000
        self.store_of(size, self.note(text="one rendered note")["result"]["revision_id"], "rendering")
        self.sql("INSERT INTO canonical.rendering (revision_id, tenant_id, commit_position, committed_at, of_revision,"
                 " of_span, edit_link_refs, sealed) SELECT 'store-' || g, %s, 1, now(),"
                 " CASE g %% 2 WHEN 0 THEN 'store-' || g / 30 ELSE 'other-' || g END, 0,"
                 " CASE g %% 2 WHEN 0 THEN '[]' ELSE jsonb_build_array('store-' || g / 30) END, ''"
                 " FROM generate_series(1, %s) g", (self.tenant, size),
                 self.super_dsn + " options='-c session_replication_role=replica'")     # without the texts
        self.sql("ANALYZE canonical.rendering")
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertEqual(rendering.dependents(conn, self.tenant, "store-1"),
                             {f"store-{n}" for n in (1, *range(30, 60), *range(900, 1800))})
            scanned, = conn.execute("SELECT seq_tup_read FROM pg_stat_xact_user_tables WHERE schemaname = 'canonical'"
                                    " AND relname = 'rendering'").fetchone()
        self.assertEqual(scanned, 0)

    def test_the_progress_of_the_projection_is_looked_up(self):
        self.note(text="one projected note")
        self.inst.projection.run()
        ends = self.sql("SELECT max(outbox_position), max(commit_position) FROM serving.hub_change")[0]
        asked = []
        view = SimpleNamespace(tenant=self.tenant, changes=lambda snapshot, projected: asked.append(projected) or (0, 0))

        def cut(conn):
            view.conn = conn
            with mock.patch.object(overview, "SCAN_COMMITS", 1):            # so that the answer is the last commit
                asked.append(overview.Projection.cut(view, None))

        found = self.explained(cut)
        self.assertEqual(asked, [ends[0], (ends[1], True)])
        self.looks_up(found, "hub_change_pkey", "outbox_position")
        self.looks_up(found, "hub_change_by_commit", "commit_position")

    def test_a_coordination_record_is_looked_up_beside_many_others(self):
        """The rows of ``record`` that an offer, a search and a count read do not grow with the store.

        With a thousand coordination records the planner reads a joined table whole. Loops made costly
        have the same effect on the one record here."""
        revision, size = self.create(key="counted " + new_id())["revision_id"], 3000
        self.store_of(size, revision, "event")
        self.sql("ANALYZE canonical.record, canonical.coordination, canonical.coordination_action")
        caller, scopes = self.caller(route="proactive"), [self.ids["scope"]]
        committer = self.inst.committer
        asked = {
            "offer": lambda conn: [row[0] for row in coordination._open_rows(conn, committer, caller, "commitment")],
            "search": lambda conn: [record.revision for record in search._coordination_population(
                conn, committer, caller, scopes, {}, None, mock.Mock(skipped=[]), lambda: None,
                search.accounting_clock() + 60)],
            "discover": lambda conn: [revision for _ in counted(conn, self.tenant, caller, scopes)]}
        for name, ask in asked.items():
            with self.subTest(name), reads.read_snapshot(self.core_dsn) as conn:
                conn.execute("SET LOCAL enable_nestloop = off")
                self.assertEqual(ask(conn), [revision])
                read, = conn.execute("SELECT coalesce(seq_tup_read, 0) + coalesce(idx_tup_fetch, 0)"
                                     " FROM pg_stat_xact_user_tables WHERE schemaname = 'canonical'"
                                     " AND relname = 'record'").fetchone()
                self.assertLess(read, size / 4)


class Sent:
    """A connection that counts the statements it is given."""

    def __init__(self, conn):
        self.conn, self.count = conn, 0

    def __getattr__(self, name):
        return getattr(self.conn, name)

    def execute(self, *args, **options):
        self.count += 1
        return self.conn.execute(*args, **options)


class Together(LifecycleCase):
    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")

    def readers(self, caller, kind, conn):
        """What a search, a count, an offer and the conflicts of a record send and find for ``caller``."""
        committer, scopes = self.inst.committer, [self.ids["scope"]]

        def found():
            out = SimpleNamespace(skipped=[], complete=True, records_complete=True, unavailable_records=0)
            rows = search._coordination_population(conn, committer, caller, scopes, {}, None, out, lambda: None,
                                                   search.accounting_clock() + 60)
            return [(row.revision, row.status) for row in rows], [(p["reason"], p.get("records")) for p in out.skipped]

        return {"search": found,
                "count": lambda: len(counted(conn, self.tenant, caller, scopes)),
                "offer": lambda: [row[0] for row in coordination._open_rows(conn, committer, caller, kind)],
                "conflicts": lambda: {ref: [peer["revision_id"] for peer in fields.get("conflicts", ())]
                                      for ref, (fields, _) in coordination.same_key_relations(
                                          conn, committer, caller, self.first, scopes, 1 << 60).items()}}

    def test_the_statements_for_each_coordination_record_only_open_its_text(self):
        """Nine more records may cost the lookup of the data key of each text that is opened, and nothing else."""
        kind, label = "ownership_claim", "shared " + new_id()
        caller, rounds = authz.Caller(self.ids["owner"], self.mcp.session_id, "proactive"), []
        made = self.create(self.owner, kind=kind, key=label)
        self.first = made["revision_id"]
        for _ in range(2):
            for _ in range(9):
                self.create(self.owner, kind=kind, key=label, choice={"reuse": made["key_id"]})
            # At one moment, so the statement limit is set once.
            with reads.read_snapshot(self.core_dsn) as conn, mock.patch.object(search, "accounting_clock", return_value=0.0):
                seen, watched = {}, Sent(conn)
                for name, ask in self.readers(caller, kind, watched).items():
                    before, answer = watched.count, ask()
                    size = answer if name == "count" else len(answer[0] if name == "search" else answer)
                    seen[name] = size, watched.count - before
                rounds.append(seen)
        first, second = rounds
        self.assertEqual({name: (second[name][0] - first[name][0], second[name][1] - first[name][1]) for name in first},
                         {"search": (9, 9), "count": (9, 0), "offer": (9, 0), "conflicts": (9, 9)})

    def test_records_judged_together_keep_what_each_reader_may_see(self):
        """D4 7.1 and 12.1 (Amendment 16, the status for a reader), however many records are judged at once."""
        kind, label = "ownership_claim", "mixed " + new_id()
        names = ("open", "closed", "closed by a hidden act", "closed by a deleted act", "closed by a suppressed act",
                 "hidden", "suppressed", "archived", "deleted", "open too", "last")
        made = {"open": self.create(self.owner, kind=kind, key=label)}
        self.first, shared = made["open"]["revision_id"], made["open"]["key_id"]
        for name in names[1:]:
            made[name] = self.create(self.owner, kind=kind, key=label, choice={"reuse": shared})
        ref = {name: row["revision_id"] for name, row in made.items()}
        hidden_key = self.create(self.owner, kind=kind, key="another " + new_id())
        act = {name: self.close_record(ref[name], conn=self.owner)["result"]["revision_id"]
               for name in names if name.startswith("closed")}

        def tag(revision):
            self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=revision, tag="embargo")

        def delete(revision):
            self.sql("INSERT INTO canonical.tombstone (tenant_id, logical_or_revision_id, commit_position, committed_at,"
                     " unit_kind, deleted_at, request_id) SELECT tenant_id, revision_id, commit_position, committed_at,"
                     " 'event', committed_at, %s FROM canonical.record WHERE revision_id = %s", (new_id(), revision))

        for revision in (act["closed by a hidden act"], ref["hidden"], hidden_key["key_id"]):
            tag(revision)
        for revision in (act["closed by a deleted act"], ref["deleted"]):
            delete(revision)
        for revision in (act["closed by a suppressed act"], ref["suppressed"]):
            self.applied("suppress", revision, conn=self.owner)
        self.sql("UPDATE canonical.record SET archive_state = 'archived' WHERE revision_id = %s", (ref["archived"],))
        opened = {ref[name] for name in ("open", "closed by a hidden act", "open too", "last")}
        proactive = {**dict.fromkeys(opened, "open"), ref["closed"]: "fulfilled"}
        # A suppression holds on the proactive route only: there it also withholds the record that its act closed.
        explicit = {**proactive, ref["suppressed"]: "open", ref["closed by a suppressed act"]: "fulfilled"}
        blind = self.session()
        self.assertEqual(self.ok(self.owner, "set_session_grant", session_id=blind.session_id, request_id=new_id(),
                                 expected_revision=0, grant={"read": False, "write_own": True, "write_others": False,
                                                             "curate": False, "manage": False})["outcome"], "committed")
        owner, away = self.ids["owner"], ({}, [])
        made_in_order = list(ref.values())
        keyless = [("key_unavailable", 1)]
        cases = ((authz.Caller(owner), (explicit, keyless)), (authz.Caller(owner, None, "proactive"), (proactive, keyless)),
                 (authz.Caller(owner, self.mcp.session_id), (explicit, keyless)),
                 (authz.Caller(owner, self.mcp.session_id, "proactive"), (proactive, keyless)),
                 (authz.Caller(owner, blind.session_id), away), (authz.Caller(new_id()), away),
                 (authz.Caller(self.ids["services"]["recovery"]), away))
        with reads.read_snapshot(self.core_dsn) as conn:
            for caller, expected in cases:
                shown = {revision for revision, status in expected[0].items() if status == "open"}
                if shown and caller.route == "explicit":        # 7.1 item 3: the archive hides on the proactive route
                    shown.add(ref["archived"])
                for together in (1, 3, 256):
                    with (self.subTest(caller=caller, together=together),
                          mock.patch.object(coordination, "CHECKED_ROWS", together)):
                        ask = self.readers(caller, kind, conn)
                        statuses, parts = expected              # in commit order, across the batches too
                        self.assertEqual(ask["search"](), ([(r, statuses[r]) for r in made_in_order if r in statuses], parts))
                        # A count opens nothing and names no status: it also has the record with the hidden key
                        # and those whose line their closing act withholds.
                        self.assertEqual(ask["count"](), 0 if expected == away else 9 if caller.route == "explicit" else 8)
                        self.assertEqual(ask["offer"](), [r for r in made_in_order if r in opened and expected != away])
                        self.assertEqual(ask["conflicts"](), {one: [r for r in reversed(made_in_order) if r in shown - {one}]
                                                              for one in shown})


class SharedKey(LifecycleCase):
    readers = Together.readers

    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")

    def test_p68r_a_shared_key_is_checked_before_each_use(self):
        """D4 15, Amendment 21: a removal between two records of one key stops its next use, and so does the end of
        its 60 s. The records themselves stay as they were."""
        kind, label = "ownership_claim", "removed " + new_id()
        made = self.create(self.owner, kind=kind, key=label)
        self.first, key = made["revision_id"], made["key_id"]
        for _ in range(2):
            self.create(self.owner, kind=kind, key=label, choice={"reuse": key})
        revision, = self.sql("SELECT revision_id FROM canonical.key_registry_entry WHERE key_id = %s", (key,))[0]
        caller, cache = authz.Caller(self.ids["owner"], None, "proactive"), self.inst.committer.key_cache
        native, clock = coordination._open, cache.clock

        for end, refusal in (("removal", crypto.KeyWithdrawn), ("time", crypto.LeaseEnded)):
            for name in ("search", "offer", "conflicts", "offered rows"):
                late, opened = [0.0], []

                def pass_the_end():
                    if end == "removal":
                        cache.drop_subject(revision)
                    else:
                        late[0] = crypto.KEY_CACHE_SECONDS

                def opening(conn, committer, ref, purpose, sealed):
                    value = native(conn, committer, ref, purpose, sealed)
                    opened.append(purpose)
                    # After the first text beside the key, before the key serves the next record.
                    if opened.count("coordination") == 1 and purpose == "coordination" and name == "search":
                        pass_the_end()
                    if purpose == "registry" and name == "conflicts":
                        pass_the_end()
                    return value

                with (self.subTest(end=end, name=name), mock.patch.object(coordination, "_open", opening),
                      mock.patch.object(cache, "clock", lambda: clock() + late[0]),
                      reads.read_snapshot(self.core_dsn) as conn, cache.attempt(), cache.reading()):
                    if name == "offered rows":
                        relations = coordination.same_key_relations

                        def crossing(*args, **options):
                            found = relations(*args, **options)
                            pass_the_end()
                            return found

                        with mock.patch.object(coordination, "same_key_relations", crossing), self.assertRaises(refusal):
                            list(coordination.offer_items(conn, self.inst.committer, caller, kind, {self.first}))
                        continue
                    if name == "offer":
                        rows = coordination._open_rows(conn, self.inst.committer, caller, kind)
                        next(rows)
                        pass_the_end()
                        with self.assertRaises(refusal):
                            next(rows)
                        continue
                    ask = self.readers(caller, kind, conn)[name]
                    if name == "search" and end == "time":
                        # An ended time makes the rest unavailable here. The answer's last check refuses it whole.
                        rows, parts = ask()
                        self.assertEqual([row[0] for row in rows], [self.first])        # opened before the end
                        self.assertEqual({reason for reason, _ in parts}, {"payload_unavailable"})
                    else:
                        with self.assertRaises(refusal):
                            ask()
                    self.assertEqual(opened.count("registry"), 1)

    def test_p68r_the_checks_of_a_few_records_read_only_their_suppressions(self):
        """Thousands of suppressions of other records cost a check nothing."""
        revision, other = (self.create(self.owner, key="checked " + new_id())["revision_id"] for _ in range(2))
        self.applied("suppress", revision, conn=self.owner)
        control, = self.sql("SELECT revision_id FROM canonical.control WHERE control_kind = 'suppression'"
                            " AND target_refs @> jsonb_build_array(%s::text)", (revision,))[0]
        for table, fields in (("record", "'logical_id', 'store-' || g"),
                              ("control", "'target_refs', jsonb_build_array('other-' || g)")):
            self.sql(f"INSERT INTO canonical.{table} SELECT (jsonb_populate_record(t, jsonb_build_object('revision_id',"
                     f" 'store-' || g, {fields}))).* FROM canonical.{table} t, generate_series(1, 20000) g"
                     " WHERE revision_id = %s", (control,))
            self.addCleanup(self.sql, f"DELETE FROM canonical.{table} WHERE revision_id LIKE 'store-%%'")
        self.sql("ANALYZE canonical.control")
        read = {}
        for route, readable in (("explicit", {revision, other}), ("proactive", {other})):
            with reads.read_snapshot(self.core_dsn) as conn:
                self.assertEqual(authz.readable_revisions(conn, authz.Caller(self.ids["owner"], None, route),
                                                          [revision, other]), readable)
                read[route], = conn.execute(
                    "SELECT coalesce(seq_tup_read, 0) + coalesce(idx_tup_fetch, 0) FROM pg_stat_xact_user_tables"
                    " WHERE schemaname = 'canonical' AND relname = 'control'").fetchone()
        # Only the proactive route asks for suppressions (6.7). The search for link parents reads the table on both.
        self.assertLess(read["proactive"] - read["explicit"], 100)

    def test_p81_a_check_of_many_records_does_not_pair_each_with_every_suppression(self):
        """F-CC-02: 100 of 2,000 records are put away by an act on the revision before, 200,000 pairs."""
        like = self.create(self.owner, key="checked " + new_id())["revision_id"]
        self.applied("suppress", like, conn=self.owner)
        control, = self.sql("SELECT revision_id FROM canonical.control WHERE control_kind = 'suppression'"
                            " AND target_refs @> jsonb_build_array(%s::text)", (like,))[0]
        for table, source, row, count in (
                ("record", like, "'revision_id', 'old-' || g, 'logical_id', 'item-' || g", 2000),
                ("record", like, "'revision_id', 'new-' || g, 'logical_id', 'item-' || g, 'prior_revision', 'old-' || g", 2000),
                ("record", control, "'revision_id', 'act-' || g, 'logical_id', 'act-' || g", 100),
                ("control", control, "'revision_id', 'act-' || g, 'target_refs', jsonb_build_array('old-' || g)", 100)):
            self.sql(f"INSERT INTO canonical.{table} SELECT (jsonb_populate_record(t, jsonb_build_object({row}))).*"
                     f" FROM canonical.{table} t, generate_series(1, %s) g WHERE revision_id = %s", (count, source))
        for table in ("record", "control"):
            for name in ("old", "new", "act"):
                self.addCleanup(self.sql, f"DELETE FROM canonical.{table} WHERE revision_id LIKE '{name}-%%'")
        asked, caller = [f"new-{g}" for g in range(1, 2001)], authz.Caller(self.ids["owner"], None, "proactive")
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertEqual(authz.readable_revisions(conn, caller, asked), set(asked[100:]))
            (plan,), = conn.execute("EXPLAIN (ANALYZE, FORMAT JSON) " + authz._BATCH_INPUTS, {
                "refs": asked, "hops": graph.HOPS, "principal": caller.principal, "session": None,
                "proactive": True, "inspection": False, "historical": False}).fetchone()
        rows = max((node["Actual Rows"] + node.get("Rows Removed by Join Filter", 0)) * node["Actual Loops"]
                   for node in nodes(plan["Plan"]))
        self.assertLess(rows, 20_000)


class Records(RetrievalFixture):
    """A tenant with coordination records that a session finds."""

    def setUp(self):
        super().setUp()
        self.sql("UPDATE canonical.record SET archive_state = 'archived' WHERE kind = 'coordination'")
        self.term = word()

    def records(self, *names, key=None, hidden=()):
        made = {}
        for name in names:
            label = key or f"{name} {self.term}"
            row = self.create(self.owner, kind="ownership_claim", key=label, value=f"{self.term} {name}",
                              choice={"reuse": self.shared} if key and made else None)
            made[name], self.shared = row["revision_id"], row["key_id"]
            if name in hidden:
                self.embargo(row["revision_id"])
        return made


class Limits(Records):
    """D4 10.3 item 7, 10.6 and 16: one engine cap holds for all of this work, also inside one statement."""

    def slept(self, conn, seconds=20):
        started = time.monotonic()
        try:
            conn.execute("SELECT pg_sleep(%s)", (seconds,))
        finally:
            self.waits.append(time.monotonic() - started)

    def test_p68r_a_statement_that_hangs_ends_with_the_cap(self):
        made = self.records("first", "second", key="hanging " + self.term)
        self.build(), self.build(tier="A")
        _, whole, _ = self.search(query_text=self.term, task_ref=new_id())
        self.assertEqual(whole["coverage"]["execution"]["evaluated"]["status"], "exact")
        self.waits = []
        native, relations, pages = authz.readable_revisions, coordination.same_key_relations, coordination.pages

        def access(conn, caller, revisions, *rest):
            if made["first"] in revisions:
                self.slept(conn)
            return native(conn, caller, revisions, *rest)

        def compared(conn, *args, **options):
            self.slept(conn)
            return relations(conn, *args, **options)

        def paged(conn, *args, **options):
            self.slept(conn)
            return pages(conn, *args, **options)

        with mock.patch.object(search, "WORK_BUDGET", 2.0):
            for name, patched in (("access", mock.patch.object(authz, "readable_revisions", access)),
                                  ("rows", mock.patch.object(coordination, "pages", paged))):
                with self.subTest("search", waits=name), patched:
                    _, result, _ = self.search(query_text=self.term, task_ref=new_id())
                    execution = result["coverage"]["execution"]
                    self.assertEqual(execution["coordination_records"], {"value": 0, "unit": "record", "status": "lower_bound"})
                    self.assertIn(("coordination", "work_budget"), {(p["route"], p["reason"]) for p in execution["skipped"]})
            with self.subTest("discover"), mock.patch.object(authz, "readable_revisions", access):
                out = self.ok(self.mcp, "discover", filters={"kinds": ["coordination"]}, task_ref=new_id())
                self.assertIn('"work_budget"', out["result"])
                self.assertNotIn('"kind":"coordination"', out["result"].replace(" ", ""))
            with self.subTest("conflicts"), mock.patch.object(coordination, "same_key_relations", compared):
                envelope, result, text = self.search(query_text=self.term, task_ref=new_id())
                self.unknown_conflicts(envelope, result, text, made, 2, whole)
            with self.subTest("context"), mock.patch.object(coordination, "same_key_relations",
                                                            side_effect=search.MetadataBudget):
                out = self.ok(self.mcp, "get_context", task_ref=f"the {self.term} work", detail="index")
                retrieval = json.loads(out["result"])["retrieval"]
                self.assertEqual(retrieval["coverage"]["status"], "partial", retrieval)
                self.assertIn({"route": "conflicts", "part": "coordination records", "records": 2,
                               "reason": "work_budget"}, retrieval["coverage"]["skipped"])
                self.assertRegex(out["content"], r"Retrieval: partial \([^)]*work_budget")
        self.assertTrue(self.waits)
        self.assertLess(max(self.waits), 10)        # 2 s are given; a loaded machine may take longer to cancel

    def unknown_conflicts(self, envelope, result, text, made, count, whole):
        """The hits stay, their conflicts are unknown and not none, and the search's own numbers do not change."""
        execution = result["coverage"]["execution"]
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertEqual(set(result["groups"]["exact"]), set(made.values()))
        self.assertEqual([item["conflicts"] for item in result["items"] if item["revision_ref"] in made.values()],
                         [None] * count)
        self.assertEqual(execution["total"], {"value": count, "unit": "item", "status": "exact"})
        self.assertEqual(execution["evaluated"], whole["coverage"]["execution"]["evaluated"])
        part, = [p for p in execution["skipped"] if p["route"] == "conflicts"]
        self.assertEqual(part, {"route": "conflicts", "scope": None, "part": "coordination records", "spans": None,
                                "parts": None, "records": count, "chunks": None, "candidates": None,
                                "reason": "work_budget"})
        self.assertIn("conflicts coordination records: work_budget", text)

    def test_p68r_what_a_late_batch_finds_is_not_counted(self):
        """The batches before the deadline stay. The one that is judged as it passes adds nothing."""
        made = list(self.records("a", "b", "c", "d", "e").values())
        native, scopes = authz.readable_revisions, [self.ids["scope"]]
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        with mock.patch.object(coordination, "CHECKED_ROWS", 2), reads.read_snapshot(self.core_dsn) as conn:
            for last in made:
                late, batches = [], []

                def access(conn, caller, revisions, *rest):
                    found = native(conn, caller, revisions, *rest)
                    batches.append([ref for ref in made if ref in revisions])
                    if last in revisions:
                        late.append("work_budget")
                    return found

                def stop(_refs=()):
                    return late[0] if late else None

                with self.subTest(last=made.index(last)), mock.patch.object(authz, "readable_revisions", access):
                    out = SimpleNamespace(skipped=[], complete=True, records_complete=True, unavailable_records=0)
                    rows = search._coordination_population(conn, self.inst.committer, caller, scopes, {}, None, out, stop,
                                                           search.accounting_clock() + 60)
                    self.assertIn(last, batches[-1])
                    self.assertEqual([row.revision for row in rows], sum(batches[:-1], []))
                    self.assertEqual([(p["scope"], p["records"], p["reason"]) for p in out.skipped], [(None, None, "work_budget")])
                    late.clear(), batches.clear()
                    with mock.patch.object(discover._CountConnection, "batch_size", return_value=2):
                        *_, cells, _, skipped = discover.count(conn, self.inst.committer, caller, {"kinds": ["coordination"]},
                                                               stop=stop, until=search.accounting_clock() + 60)
                    before = sum(batches[:-1], [])
                    self.assertEqual(before, made[:made.index(last) // 2 * 2])
                    scope_sizes = [row for row in cells if row["month"] is None]
                    month_cells = [row for row in cells if row["month"] is not None]
                    self.assertEqual(sum(row["count"]["value"] for row in month_cells), len(before))
                    self.assertEqual({row["count"]["status"] for row in month_cells},
                                     {"lower_bound"} if before else set())
                    # §10.7 retains the active scope's lower bound, even when no month cell was reached.
                    self.assertEqual(scope_sizes, [{"scope": scopes[0], "month": None, "kind": None,
                                                   "count": {"value": len(before), "unit": "record",
                                                             "status": "lower_bound"}}])
                    self.assertEqual([(p["scope"], p["part"]) for p in skipped], [(None, "coordination records")])

    def test_p68r_a_count_that_ends_late_names_the_same_part_beside_hidden_records(self):
        """F-I11AR2-01, F-46 item 2: the deadline passes after the readable records were judged. What is named then
        does not show that a hidden record follows."""
        self.records("seen")
        self.term = word()
        month, answers = discover._month, []
        for _ in range(2):
            late = []

            def counted(at):
                late.append("work_budget")
                return month(at)

            with (mock.patch.object(discover, "_month", counted), reads.read_snapshot(self.core_dsn) as conn,
                  mock.patch.object(discover._CountConnection, "batch_size", return_value=1)):
                *_, cells, _, skipped = discover.count(
                    conn, self.inst.committer, authz.Caller(self.ids["owner"], self.mcp.session_id),
                    {"kinds": ["coordination"]}, stop=lambda _refs=(): late[0] if late else None,
                    until=search.accounting_clock() + 60)
            answers.append((cells, skipped))
            if len(answers) == 1:
                self.records("unseen", hidden=("unseen",))
        self.assertEqual(*answers)
        self.assertEqual([p["part"] for p in answers[0][1]], ["coordination records"])

    def test_p68r_the_conflicts_get_a_share_of_the_cap(self):
        """12.1 item 4 beside 16: a search that uses all its time still names the conflicts of what it found."""
        made = self.records("first", "second", "third", key="spent " + self.term)
        native = search._coordination_match

        def slow(record, plan):
            found = native(record, plan)
            if record.revision == made["second"]:
                time.sleep(1.85)                 # past the search's part of 2 s, before the end of the cap
            return found

        blocks = mock.patch.object(search, "_blocks", lambda items, first=None: iter([[item] for item in items]))
        with mock.patch.object(search, "WORK_BUDGET", 2.0), mock.patch.object(search, "_coordination_match", slow), blocks:
            envelope, result, _ = self.search(query_text=self.term, task_ref=new_id())
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertNotIn(made["third"], result["groups"]["exact"])
        self.assertIn(made["first"], result["groups"]["exact"])
        for item in result["items"]:
            self.assertEqual({peer["revision_id"] for peer in item["conflicts"]}, set(made.values()) - {item["revision_ref"]})

    def test_p68r_windows_and_pages_give_each_record_once_in_commit_order(self):
        """10.3 item 9: a window takes the next candidates in commit order, across the batches; inside it the newest
        comes first (10.3 item 6). Hidden and closed records stand between them."""
        names = [f"n{number}" for number in range(9)]
        made = self.records(*names, hidden=("n1", "n4", "n5"))
        self.close_record(made["n3"], conn=self.owner)
        seen = [name for name in names if name not in ("n1", "n4", "n5")]
        place = {revision: name for name, revision in made.items()}
        for together in (1, 2, 256):
            with (self.subTest(together=together), mock.patch.object(coordination, "CHECKED_ROWS", together),
                  mock.patch.object(search, "CANDIDATE_CAP", 2), mock.patch.object(search, "FIRST_BLOCK_ITEMS", 1),
                  mock.patch.object(search, "BLOCK_ITEMS", 1)):
                pages, args = [], {"query_text": self.term, "page_size": 1, "task_ref": new_id()}
                while args:
                    _, result, _ = self.search(**args)
                    pages += [place[revision] for revision in result["groups"]["exact"]]
                    self.assertLess(len(pages), 20)
                    self.assertEqual(result["coverage"]["execution"]["coordination_records"],
                                     {"value": len(seen), "unit": "record", "status": "exact"})
                    token = result["continuation_token"]
                    args = {"query_text": "ignored", "continuation_token": token} if token else None
                # n3 is closed, so the open record of its window goes first.
                self.assertEqual(pages, ["n2", "n0", "n6", "n3", "n8", "n7"])


class Released(Records):
    def test_p68r_a_change_after_the_build_is_in_the_answer(self):
        """13.1, 13.2: a peer's end, its correction, a removal and a change of rights between the build and the release are in what is
        sent. Nothing that was assembled before them goes out."""
        assembled = "release.after_assemble_before_commit"

        def closed(ref):
            self.assertIsNone(self.close_record(ref, conn=self.owner)["error"])

        def superseded(ref):
            args, offer = self.offer(self.owner, kind="ownership_claim", key="cut " + self.term, value="corrected")
            answer = self.write(args, offer, {"supersede": ref}, self.owner)
            self.assertIsNone(answer["error"])
            replacements.append(answer["result"]["revision_id"])

        def removed(ref):
            self.ok(self.owner, "suppress", target_revision=ref, request_id=new_id())

        def blinded(ref):
            self.ok(self.owner, "set_session_grant", session_id=self.mcp.session_id, request_id=new_id(),
                    expected_revision=0, grant={"read": False, "write_own": True, "write_others": False,
                                                "curate": False, "manage": False})

        for change in (closed, superseded, self.embargo, removed, blinded):
            with self.subTest(change=change.__name__):
                self.term = word()
                made = self.records("kept", "changed", key="cut " + self.term)
                done, replacements = [], []

                def cross(point):
                    if point == assembled and not done:
                        done.append(point)
                        change(made["changed"])

                with mock.patch.object(self.inst.delivery.failpoints, "hit", side_effect=cross):
                    envelope, result, text = self.search(query_text=self.term, intent="current_state", task_ref=new_id())
                self.assertEqual(done, [assembled])
                if change is blinded:
                    self.assertFalse(result and (result["items"] or self.term in (text or "")), envelope)
                    continue
                shown = {item["revision_ref"]: item for item in result["items"]}
                self.assertEqual([peer["revision_id"] for peer in shown[made["kept"]]["conflicts"]], replacements)
                if change in (closed, superseded):
                    self.assertEqual(shown[made["changed"]]["act_state"], "fulfilled" if change is closed else "superseded")
                else:
                    self.assertNotIn(made["changed"], str(result) + text)


class OneNormalization(Records):
    def test_p68r_a_text_is_normalized_once_for_all_rules(self):
        """D4 9.1: the three analyses are the ones that each rule gives by itself."""
        texts = ("Running reports \uff21\uff22 e\u0301t\u00e9, no. #42", "\u5317\u4eac\u5927\u5b66 running 3.5", "\ud55c\uad6d\uc5b4 \uff76\uff9e Stra\u00dfe", "\u0149 x", "")
        expected = [tuple(analyzer.analyze(text, tag) for tag in ("en", "zh-Hans", "und")) for text in texts]
        native = analyzer.normalize
        for text, analyses in zip(texts, expected, strict=True):
            with self.subTest(text=text), mock.patch.object(analyzer, "normalize", side_effect=native) as counted:
                self.assertEqual(analyzer.query_analyses(text, "und"), analyses)
                self.assertEqual(counted.call_count, 1)
