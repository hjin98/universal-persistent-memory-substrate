"""Increment 16c-8d custody, recovery and host-check cases at the real serving owners."""
from __future__ import annotations

import base64
import contextlib
import io
import json
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest import skipUnless
from unittest.mock import patch

import numpy
import psycopg
from psycopg import sql

from upms import archive, backup, crypto, embedding, keys, overview, search, similarity
from upms.ids import new_id

from . import key_cache_build, test_increment11e_db
from .base import cluster
from .test_backup import PG_BIN
from .test_increment11a_db import SearchCase, word
from .test_increment16c8d import live_copies, with_freed_memory_overwritten
from .test_session_capture import NONE


def table_values(dsn):
    """Every stored value of every table that is not PostgreSQL's own, as bytes, with its table
    name; and what PostgreSQL itself keeps of values: statistics, statements and large objects."""
    with psycopg.connect(dsn, autocommit=True) as conn:
        for name in ("pg_stats", "pg_stat_activity", "pg_largeobject"):
            for (row,) in conn.execute(sql.SQL("SELECT t::text FROM {} t").format(sql.Identifier(name))):
                yield name, row.encode()
        relations = list(conn.execute("SELECT schemaname, tablename FROM pg_tables"
                                      " WHERE schemaname NOT IN ('pg_catalog', 'information_schema')"))
        for schema, name in relations:
            cursor = conn.execute(sql.SQL("SELECT to_jsonb(t) FROM {} t").format(sql.Identifier(schema, name)))
            for (row,) in cursor:
                fields = [row]
                while fields:
                    value = fields.pop()
                    if isinstance(value, dict):
                        fields.extend(value.values())
                    elif isinstance(value, list):
                        fields.extend(value)
                    elif isinstance(value, str):
                        try:
                            raw = bytes.fromhex(value[2:]) if value.startswith("\\x") else value.encode()
                        except ValueError:
                            raw = value.encode()
                        yield f"{schema}.{name}", raw
                    elif value is not None:
                        yield f"{schema}.{name}", json.dumps(value).encode()


def file_hits(roots, markers):
    """Paths under ``roots`` (or roots that are files) whose bytes contain any of ``markers``
    (read in overlapping blocks)."""
    overlap = max(map(len, markers)) - 1
    hits, scanned = [], 0
    for root in roots:
        for path in [Path(root)] if Path(root).is_file() else Path(root).rglob("*"):
            if not path.is_file() or path.is_symlink() and path != Path(root):
                continue
            tail = b""
            try:
                with path.open("rb") as file:
                    for block in iter(lambda: file.read(1 << 20), b""):
                        data = tail + block
                        if any(marker in data for marker in markers):
                            hits.append(str(path))
                            break
                        tail = data[-overlap:]
            except (FileNotFoundError, PermissionError):
                continue
            scanned += 1
    return hits, scanned


def numpy_bytes(vector):
    return numpy.asarray(vector, dtype=numpy.float32).tobytes()


def open_files():
    """The regular files this process holds open, deleted ones included."""
    return [link for link in Path("/proc/self/fd").iterdir() if link.is_file()]


def vector_forms(raw):
    """The start of a float32 vector in the forms a column, file or log could hold it in."""
    vector = numpy.frombuffer(raw, dtype="<f4")[:12]
    forms = {vector.astype(kind).tobytes() for kind in ("<f2", "<f4", "<f8")}
    forms |= {form.hex().encode() for form in forms} | {base64.b64encode(form) for form in forms}
    pairs = [str(value) for value in vector[:2]], [repr(float(value)) for value in vector[:2]]
    return forms | {between.join(pair).encode() for pair in pairs for between in (",", ", ")}


def encodings(secret):
    return {secret, secret.hex().encode(), secret.hex().upper().encode(), base64.b64encode(secret),
            base64.urlsafe_b64encode(secret).rstrip(b"=")}


class KeyCustody(SearchCase):
    def workload(self):
        term = word()
        revisions = [self.put(f"{term} custody fixture {n}") for n in range(2)]
        self.build()
        self.build(tier="E2")
        self.build(tier="A")
        self.inst.projection.run()
        with patch.object(overview, "SCAN_SECONDS", 1):
            reply = self.send(self.mcp, "get_overview", level="L1", detail="excerpt")
        self.assertIsNone(self.envelope(reply)["error"])
        envelope, result, _ = self.search(query_text=term)
        self.assertIsNone(envelope["error"])
        self.assertTrue(set(revisions) <= set(result["groups"]["exact"]))
        return revisions

    def inventory(self):
        return self.sql("SELECT key_kind,key_id,key_version,subject_ref,state,wrapped_key,scope_key_ref"
                        " FROM canonical.key_inventory WHERE tenant_id=%s", (self.tenant,))

    def test_ENC_1_g_every_stored_and_cached_key_is_inventoried_and_every_entry_unwraps(self):
        revisions = self.workload()
        rows = self.inventory()
        by_subject = {(kind, subject, version): state for kind, _, version, subject, state, _, _ in rows}
        by_identity = {(key_id, version): kind for kind, key_id, version, _, _, _, _ in rows}
        # Stores to inventory: each sealed payload, published index tier, A segment and hub line.
        for revision in revisions:
            self.assertEqual(by_subject.get(("unit_data", revision, 1)), "live")
        tiers = self.sql("SELECT tier, segment_id, index_key_version, scope_id FROM canonical.segment"
                         " WHERE tenant_id=%s AND state='published'", (self.tenant,))
        self.assertEqual({tier for tier, *_ in tiers}, {"E1", "E2", "A"})
        for tier, segment, version, scope in tiers:
            with self.subTest(tier=tier, segment=segment):
                if tier == "A":
                    self.assertEqual(by_subject.get(("segment", segment, 1)), "live")
                else:
                    self.assertEqual(by_subject.get(("scope_index", scope, version)), "live")
        hub = self.sql("SELECT DISTINCT scope_id, key_version FROM serving.hub_line WHERE tenant_id=%s",
                       (self.tenant,))
        self.assertTrue(hub)
        for scope, version in hub:
            self.assertEqual(by_subject.get(("scope_hub", scope, version)), "live")
        # Caches to inventory: every key and decrypted body the daemon holds is inventoried.
        held = key_cache_build.daemon_snapshot(self.inst)
        self.assertTrue(held["keys"] and held["segments"])
        self.assertTrue(all(item["kind"] != "unknown" for item in held["keys"]), held["keys"])
        for item in held["keys"]:
            self.assertIn((item["key_id"], item["version"]), by_identity)
        for item in held["segments"]:
            self.assertEqual(by_subject.get(("segment", item["segment_id"], 1)), "live")
        # Inventory to the KMS: every entry exists and unwraps only under its own scope key.
        other = self.inst.kms.create_scope_key()
        self.addCleanup(self.inst.kms.destroy_scope_key, other)
        secrets = []
        for kind, key_id, version, subject, state, wrapped, wrapper in rows:
            if state not in ("live", "retired"):
                continue
            context = crypto.wrap_context(self.tenant, key_id, version, subject)
            secret = self.inst.kms.unwrap(wrapper, bytes(wrapped), context)
            self.assertEqual(len(secret), crypto.KEY_BYTES)
            with self.assertRaises(Exception):
                self.inst.kms.unwrap(other, bytes(wrapped), context)
            secrets.append((kind, secret))
        self.assertTrue({"unit_data", "scope_index", "segment", "scope_hub"} <= {kind for kind, _ in secrets})
        # (j): no unwrapped key of any kind, in any encoding, in any table or file.
        markers = set().union(*(encodings(secret) for _, secret in secrets))
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            conn.execute("CHECKPOINT")
        tables = {table for table, raw in table_values(self.super_dsn) if any(m in raw for m in markers)}
        self.assertEqual(tables, set())
        hits, scanned = file_hits((cluster().root, self.inst.cfg.data_dir), markers)
        self.assertGreater(scanned, 0)
        self.assertEqual(hits, [])

    def test_ENC_1_e_stalled_refresh_after_revocation_never_outlives_its_unwrap(self):
        term = word()
        revision = self.put(f"{term} stalled refresh vector")
        self.build()
        segment = self.build(tier="A")
        jobs, cache = self.jobs, self.jobs.segment_cache
        key_cache = self.inst.committer.key_cache
        now = [100.0]
        unwraps = []
        native_unwrap = self.inst.kms.unwrap
        revoked = [None]

        def unwrap(wrapper, wrapped, context):
            # The KMS revokes the segment key 1 s after the unwrap of the stalled decryption.
            if context.endswith(b"|" + segment.identity.encode()):
                if revoked[0] is not None and now[0] >= revoked[0]:
                    raise crypto.KmsUnavailable("revoked")
                unwraps.append(now[0])
            return native_unwrap(wrapper, wrapped, context)

        def search():
            env, answer, _ = self.search(query_text=term, consequence_class="explanation")
            self.assertIsNone(env["error"])
            self.assertIn(revision, answer["groups"]["exact"])
            self.assertEqual(answer["coverage"]["execution"]["similarity"]["status"], "evaluated")
            return answer

        native_vectors = similarity.vectors

        def stalled(seconds):
            def vectors(*args):
                rows = list(native_vectors(*args))
                revoked[0] = now[0] + 1      # revoked 1 s after the unwrap that authorized this copy
                now[0] += seconds            # decryption stalls before it completes
                yield from rows
            return vectors

        with patch.object(jobs, "clock", lambda: now[0]), patch.object(cache, "clock", lambda: now[0]), \
                patch.object(key_cache, "clock", lambda: now[0]), patch.object(self.inst.kms, "unwrap", unwrap):
            self.assertIn("timing", search()["plan"])
            resident, = key_cache_build.segments(cache)
            self.assertEqual((resident["segment_id"], resident["unwrapped_at"]), (segment.identity, 100.0))
            # A refresh due 4 s before the deadline unwraps anew and is then stalled 50 s with the
            # KMS revoked 1 s after that unwrap. It completes before its own deadline (156 + 60):
            # whatever it leaves resident is that unwrap's copy, never the expired one.
            now[0] = 156.0
            with patch.object(similarity, "vectors", stalled(50.0)):
                jobs.refresh_segments()
            self.assertEqual(unwraps[-1], 156.0)
            self.assertEqual(now[0], 206.0)
            self.assertTrue(all(item["unwrapped_at"] == 156.0 for item in key_cache_build.segments(cache)))
            # At the refresh's deadline no copy remains and the revoked KMS gives no new one.
            now[0] = 216.0
            env, answer, _ = self.search(query_text=term, consequence_class="explanation")
            self.assertIsNone(env["error"])
            self.assertNotEqual(answer["coverage"]["execution"]["similarity"]["status"], "evaluated")
            self.assertEqual(key_cache_build.segments(cache), [])
            # A search-path decryption stalled 50 s after its unwrap, with the KMS revoked 1 s after
            # it, is used only until that unwrap's deadline (unwrap + 60 s).
            revoked[0] = None
            now[0] = 1000.0
            with patch.object(similarity, "vectors", stalled(50.0)):
                self.assertIn("timing", search()["plan"])
            self.assertEqual(now[0], 1050.0)
            copy, = key_cache_build.segments(cache)
            self.assertEqual(copy["unwrapped_at"], 1000.0)
            now[0] = 1059.9
            self.assertNotIn("timing", search()["plan"])      # served from the copy, revoked KMS unused
            now[0] = 1060.0
            env, answer, _ = self.search(query_text=term, consequence_class="explanation")
            self.assertIsNone(env["error"])
            self.assertNotEqual(answer["coverage"]["execution"]["similarity"]["status"], "evaluated")
            self.assertEqual(key_cache_build.segments(cache), [])
            # A refresh whose stalled decryption completes after its own unwrap's deadline is discarded.
            revoked[0] = None
            now[0] = 2000.0
            self.assertIn("timing", search()["plan"])
            now[0] = 2056.0
            with patch.object(similarity, "vectors", stalled(61.0)):
                self.assertEqual(jobs.refresh_segments(), 0)
            self.assertEqual(key_cache_build.segments(cache), [])


DERIVED = ("scope_index", "segment", "scope_hub")


@skipUnless(PG_BIN, "requires PostgreSQL")
class KeyCopies(SearchCase):
    """ENC-1 (g) over two index-key and hub-key versions, a retired segment and one archive."""
    workload = KeyCustody.workload

    def derived(self):
        """The inventory's index, segment and hub rows, by (key, version)."""
        return {(row[0], row[1]): row[2:] for row in self.sql(
            "SELECT key_id,key_version,key_kind,subject_ref,state,wrapped_key,scope_key_ref"
            " FROM canonical.key_inventory WHERE tenant_id=%s AND key_kind = ANY(%s)", (self.tenant, list(DERIVED)))}

    def working_keys(self):
        """The keys that the daemon works with now, by (key, version)."""
        cache = self.inst.committer.key_cache
        with cache._lock:
            return {key: entry.key for key, (_, entry) in cache._entries.items()}

    def rotated_with_archive(self):
        """Version 1 of every derived key goes into an archive; version 2 is made after it."""
        self.workload()
        self.worked_with = self.working_keys()
        location = Path(self.root) / ("archives-" + new_id()[:6])
        location.mkdir(mode=0o700)
        offer = backup.offer_kit(self.inst.kms, self.tenant)
        offer.activate(self.inst.logged, owner=self.ids["owner"], typed_code=offer.code,
                       targets=[{"target_id": new_id(), "class": "local", "policy": "single",
                                 "locator": {"path": str(location)}}])
        copy, = self.inst.archives.run()
        self.assertEqual(copy["state"], "current")
        self.ok(self.connection("cli"), "index_key_rotate", request_id=new_id())
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        with patch.object(overview, "SCAN_SECONDS", 1):             # the new hub key is read here
            self.assertIsNone(self.envelope(self.send(self.mcp, "get_overview", level="L1", detail="excerpt"))["error"])
        self.worked_with |= self.working_keys()
        self.inst.purge._retire()
        return copy["name"], archive.validate(str(location / copy["name"]), offer.kit,
                                              str(location / "opened"), pg_bin=PG_BIN)

    def archived(self, opened):
        """The key rows that the archive's own database dump holds: (key, version) to wrapped key."""
        dump = subprocess.run([str(Path(PG_BIN) / "pg_restore"), "--data-only", "--schema=canonical",
                               "--table=key_inventory", "--file=-", opened.part("db/canonical.dump")],
                              check=True, capture_output=True, text=True).stdout.splitlines()
        start = next(i for i, line in enumerate(dump) if line.startswith("COPY canonical.key_inventory"))
        columns = dump[start].partition("(")[2].partition(")")[0].split(", ")
        rows = [dict(zip(columns, line.split("\t"))) for line in dump[start + 1:dump.index("\\.", start)]]
        return {(row["key_id"], int(row["key_version"])): bytes.fromhex(row["wrapped_key"].removeprefix("\\\\x"))
                for row in rows if row["key_kind"] in DERIVED}

    def test_ENC_1_g_every_key_version_and_lasting_copy_is_in_the_inventory_and_the_reverse(self):
        name, opened = self.rotated_with_archive()
        inventory = self.derived()
        identity = {(kind, subject, version): (key, version)
                    for (key, version), (kind, subject, *_) in inventory.items()}
        self.assertEqual(len(identity), len(inventory))
        # What the live stores use: segments, their ready markers, hub lines.
        used = {("segment", segment, 1) if tier == "A" else ("scope_index", scope, version)
                for tier, segment, scope, version in self.sql(
                    "SELECT tier,segment_id,scope_id,index_key_version FROM canonical.segment"
                    " WHERE tenant_id=%s AND state='published'", (self.tenant,))}
        for kind, table in (("scope_index", "e1_ready"), ("scope_index", "e2_ready"), ("scope_hub", "hub_line")):
            found = self.sql(f"SELECT DISTINCT scope_id,key_version FROM serving.{table} WHERE tenant_id=%s", (self.tenant,))
            self.assertTrue(found, table)
            used |= {(kind, scope, version) for scope, version in found}
        self.assertEqual({(kind, version) for kind, _, version in used},
                         {("scope_index", 2), ("scope_hub", 2), ("segment", 1)})
        # What the backup holds, read from the archive itself.
        archived = self.archived(opened)
        self.assertEqual({inventory[key][0] for key in archived if key in inventory}, set(DERIVED))
        # Every key found is in the inventory, and every inventory entry was found.
        self.assertEqual({identity.get(item, item) for item in used} | set(archived), set(inventory))
        self.assertEqual({key for key, row in inventory.items() if row[2] == "live"}, {identity[item] for item in used})
        self.assertEqual({key for key, row in inventory.items() if row[2] == "retired"}, set(archived))
        # The KMS holds the scope keys that the inventory names as wrappers, and no others.
        held = {ref for ref in json.loads(Path(self.inst.cfg.data_dir, "keys", "kms.json").read_text()) if "/" not in ref}
        self.assertEqual(held, {ref for ref, in self.sql(
            "SELECT scope_key_ref FROM canonical.scope_key_version WHERE tenant_id=%s AND state<>'destroyed'", (self.tenant,))})
        self.assertLessEqual({row[4] for row in inventory.values()}, held)
        # Copy by copy: the wrapped form where the store has one, the archive where the dump has one. This is
        # about the copies that last; a cached copy has its own test below.
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            for (key, version), (kind, subject, state, wrapped, wrapper) in inventory.items():
                with self.subTest(kind=kind, state=state):
                    copies = keys.inventory_copies(conn, self.tenant, key, version, self.inst.kms)
                    self.assertEqual({(copy["kind"], copy.get("name", copy.get("identity"))) for copy in copies
                                      if copy["kind"] != "cache" and (copy["kind"] != "wrapped" or copy["recoverable"])},
                                     ({("wrapped", wrapper)} if wrapped else set())
                                     | ({("archive", name)} if (key, version) in archived else set()))
                    # Each copy found is a real one: it unwraps to the very key that the daemon worked with.
                    context = crypto.wrap_context(self.tenant, key, version, subject)
                    for form in filter(None, (bytes(wrapped), archived.get((key, version)))):
                        self.assertTrue(self.inst.kms.unwrap(wrapper, form, context) == self.worked_with[key, version],
                                        "a stored copy holds another key")


class KeyShutdown(SearchCase):
    workload = KeyCustody.workload

    def test_ENC_1_i_repeated_use_denied_and_allowed_refresh_then_shutdown_leaves_nothing_cached(self):
        from upms import hub_storage, reads
        from upms.errors import UpmsError
        from upms.index_jobs import _key_row

        self.workload()
        jobs, cache, kms = self.jobs, self.inst.committer.key_cache, self.inst.kms
        now, denied, closing, resident = [1000.0], [False], [False], []
        unwrap = kms.unwrap
        segment, = [identity for identity, in self.sql(
            "SELECT segment_id FROM canonical.segment WHERE tenant_id=%s AND tier='A' AND state='published'", (self.tenant,))]
        rows = self.sql("SELECT key_id,key_version,key_kind FROM canonical.key_inventory WHERE tenant_id=%s", (self.tenant,))
        kinds = {(key, version): kind for key, version, kind in rows}

        def kms_unwrap(*args):
            if denied[0]:
                raise crypto.KmsUnavailable("denied")
            key = unwrap(*args)
            if closing[0]:
                # The shutdown comes while this unwrap is on its way back. Both caches hold something then.
                resident.append(({item["kind"] for item in key_cache_build.snapshot(cache, kinds)},
                                 [item["segment_id"] for item in key_cache_build.segments(jobs.segment_cache)]))
                self.d.shutdown()
                self.inst.close()
            return key

        with reads.read_snapshot(self.core_dsn) as conn, patch.object(kms, "unwrap", kms_unwrap), \
                patch.object(cache, "clock", lambda: now[0]), patch.object(jobs, "clock", lambda: now[0]), \
                patch.object(jobs.segment_cache, "clock", lambda: now[0]):
            hub_row = _key_row(conn, self.tenant, "scope_hub", self.scope)
            uses = {"scope_index": lambda: jobs.index_key(conn, self.scope, 1),
                    "segment": lambda: jobs.segment_key(conn, SimpleNamespace(identity=segment)),
                    "scope_hub": lambda: hub_storage._lease(self.inst.committer, hub_row, self.scope)}

            def ages():
                """Kind to age of every derived key that the introspection shows."""
                return {item["kind"]: now[0] - item["unwrapped_at"]
                        for item in key_cache_build.snapshot(cache, kinds) if item["kind"] in DERIVED}

            cache.drop_subject(self.scope)
            cache.drop_subject(segment)
            # Each key is used every 20 s for more than 60 s. The KMS says no at 60 s, then yes again.
            for at, age in ((0, 0), (20, 20), (40, 40), (60, None), (61, 0), (81, 20), (101, 40), (121, 0)):
                now[0], denied[0] = 1000.0 + at, age is None
                for kind, use in uses.items():
                    with self.subTest(at=at, kind=kind):
                        if age is None:
                            with self.assertRaises(UpmsError) as refused:
                                use()
                            self.assertEqual(refused.exception.code, "payload_unavailable")
                            self.assertNotIn(kind, ages())
                        else:
                            use()
                            self.assertEqual(ages()[kind], age)
            self.search(query_text="anything")          # leaves decrypted segment bodies as well
            self.assertEqual(set(ages()), set(DERIVED))
            # Shutdown, with one refresh still in the KMS.
            now[0], closing[0] = now[0] + 60, True
            with self.assertRaises(UpmsError):
                uses["scope_index"]()
            closing[0] = False
            (keys_then, bodies_then), = resident
            self.assertLessEqual({"segment", "scope_hub"}, keys_then)       # the index key is the one on its way
            self.assertEqual(bodies_then, [segment])
            self.assertEqual(key_cache_build.snapshot(cache, kinds), [])
            self.assertEqual(key_cache_build.segments(jobs.segment_cache), [])
            # A late user gets nothing, and leaves nothing behind.
            for kind, use in uses.items():
                with self.subTest(after_shutdown=kind):
                    with self.assertRaises(UpmsError):
                        use()
                    self.assertEqual(key_cache_build.snapshot(cache, kinds), [])


def resident_vectors(markers):
    """Objects of this process that hold one of ``markers`` (a vector's float32 bytes): arrays,
    buffers and float sequences, reached from every garbage-collected object."""
    import gc

    gc.collect()
    excluded = {id(marker) for marker in markers} | {id(markers)}
    widths = {len(marker) // 4 for marker in markers}
    found, seen = [], set()
    for holder in gc.get_objects():
        for obj in (holder, *gc.get_referents(holder)):
            if id(obj) in seen or id(obj) in excluded:
                continue
            seen.add(id(obj))
            if isinstance(obj, numpy.ndarray):
                if 0 < obj.nbytes <= 1 << 26:
                    data = obj.tobytes()
                    if obj.dtype != numpy.float32 and obj.dtype.kind == "f":
                        data = obj.astype(numpy.float32).tobytes()
                    if any(marker in data for marker in markers):
                        found.append(f"ndarray{obj.shape}")
            elif isinstance(obj, (bytes, bytearray, memoryview)):
                data = bytes(obj)
                if any(marker in data for marker in markers):
                    found.append(type(obj).__name__)
            elif isinstance(obj, (list, tuple)) and len(obj) in widths and all(
                    isinstance(value, float) for value in obj[:8]):
                if numpy.asarray(obj, dtype=numpy.float32).tobytes() in markers:
                    found.append(type(obj).__name__)
    return found


class Residue(test_increment11e_db.RetrievalFixture):
    """Request-local material: query and label vectors, their texts and the ordering keys."""

    def observed_vectors(self):
        captured = []
        compute = embedding.request_vector

        def observe(*args, **kwargs):
            vector = compute(*args, **kwargs)
            captured.append(numpy_bytes(vector))
            return vector
        return captured, patch.object(embedding, "request_vector", observe)

    def stored_hits(self, markers, logs=b""):
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            conn.execute("CHECKPOINT")
        tables = sorted({table for table, raw in table_values(self.super_dsn) if any(m in raw for m in markers)})
        files, scanned = file_hits((cluster().root, self.root, *open_files()), markers)
        self.assertGreater(scanned, 0)
        logged = any(m in logs for m in markers)
        return tables, files, logged

    def test_Q3_5_no_copy_of_the_query_vector_outlives_its_request(self):
        term = word()
        self.put(f"{term} request-local query vector fixture.")
        self.build(tier="A")
        captured, observing = self.observed_vectors()
        query = f"{term} lifetime"
        with observing:
            for _ in range(2):
                result, _ = self.visible_search(query, consequence_class="explanation")
                self.assertEqual(result["coverage"]["execution"]["similarity"]["status"], "evaluated")
        self.assertEqual(len(captured), 2)
        self.assertEqual(captured[0], captured[1])           # the same text gives the same vector
        markers = {captured[0]}
        captured.clear()            # the test keeps one copy, the marker itself, which the scan excludes
        self.assertEqual(resident_vectors(markers), [])
        self.assertEqual(self.stored_hits(markers), ([], [], False))

    def offered(self):
        """Offer a new label and leave it. Its distinctive word is returned as byte codes, so that
        the test itself holds no copy of any text."""
        w = word()
        _, offered = self.offer(key=f"abandoned {w} label")
        self.assertTrue(offered)
        return [*w.encode()]

    def searched(self, template):
        """Search a new text; its distinctive word as byte codes, and its plan."""
        w = word() + "k"            # no English suffix rule changes it, so its stem is the word itself
        result, _ = self.visible_search(template.format(w), consequence_class="explanation")
        return [*w.encode()], result["plan_ref"]

    @with_freed_memory_overwritten
    def test_Q4_6_B16_abandoned_label_and_query_text_have_no_copy_outside_their_sealed_records(self):
        """The scan of every table, file, log and cache. The search's last word is an ordinary one:
        the test below this one is about the last word."""
        vectors, compute, stderr = [], embedding.request_vector, io.StringIO()

        def observe(*args, **kwargs):
            vector = compute(*args, **kwargs)
            vectors.append([*numpy_bytes(vector)])
            return vector

        def assert_nowhere(stage, words):
            vector = vectors[-1]
            # Every cache, Python's or native: no live copy in the whole process, in either width
            # a Python string has, and no vector kept as a list of numbers.
            wide = [[code for byte in codes for code in (byte, 0)] for codes in words]
            self.assertEqual(live_copies([*words, *wide, vector[:32]]), [0] * (2 * len(words) + 1), stage)
            self.assertEqual(resident_vectors({bytes(vector)}), [], stage)
            markers = {bytes(codes) for codes in words} | vector_forms(bytes(vector))
            self.assertEqual(self.stored_hits(markers, stderr.getvalue().encode()), ([], [], False), stage)

        with patch.object(embedding, "request_vector", observe), contextlib.redirect_stderr(stderr):
            label = self.offered()
            assert_nowhere("offer", [label])
            query, plan_ref = self.searched("searched {} text")
            assert_nowhere("search", [query, label])
        self.assertEqual(len(vectors), 2)
        # The query text is in its encrypted plan.
        (fields,), = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (plan_ref,))
        self.assertNotIn(bytes(query).decode(), json.dumps(fields))
        plan = search.load_plan(*self.plan_reader(), plan_ref)
        self.assertEqual(plan.request.query_text, f"searched {bytes(query).decode()} text")

    def test_Q4_6_the_storage_scan_finds_a_copy_in_each_kind_of_place(self):
        marker, vector = word().encode(), numpy_bytes([0.1234567 * (n + 1) for n in range(384)])
        self.sql("CREATE TABLE public.residue_control (body bytea, vector real[], note text)")
        self.addCleanup(self.sql, "DROP TABLE public.residue_control")
        self.assertEqual(self.stored_hits({marker} | vector_forms(vector)), ([], [], False))
        with tempfile.TemporaryFile() as deleted, tempfile.NamedTemporaryFile(dir=self.root) as named:
            for file in (deleted, named):
                file.write(b"x" * 5 + marker)
                file.flush()
            files = self.stored_hits({marker})[1]
            self.assertIn(named.name, files)
            self.assertIn(f"/proc/self/fd/{deleted.fileno()}", files)
        self.sql("INSERT INTO public.residue_control VALUES (%s, NULL, NULL), (NULL, NULL, %s)",
                 (vector, json.dumps([float(value) for value in numpy.frombuffer(vector, "<f4")])))
        tables, files, _ = self.stored_hits(vector_forms(vector))
        self.assertEqual(tables, ["public.residue_control"])
        self.assertTrue([path for path in files if "pg_wal" in path])
        self.assertTrue(self.stored_hits({marker}, b"log line " + marker)[2])

    def plan_reader(self):
        from upms import authz, reads

        conn = reads.read_snapshot(self.core_dsn)
        self.addCleanup(conn.close)
        return conn, self.inst.committer, authz.Caller(self.ids["owner"], self.mcp.session_id)

    def test_ORD_1_no_ordering_key_is_stored_or_shown(self):
        from dataclasses import replace
        import struct

        term = word()
        self.put(f"Longer fixture {term} for a staging report #842")
        self.put(f"{term} filler {term}")
        self.put("independent issue #842")
        self.build()
        self.build(tier="E2")
        scores = []
        bm25 = search._bm25

        def observe(*args):
            value = bm25(*args)
            scores.append(value)
            return value

        args = {"alternatives": [term], "routes": {"structural": ["issue:#842"]},
                "consequence_class": "explanation"}
        with patch.object(search, "_bm25", observe), \
                patch.object(search, "_query_vector", return_value=(None, "model_unbound", 0)), \
                patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_ordering=2)):
            served, rendering = self.visible_search(term, **args)
        (plan,), = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (served["plan_ref"],))
        self.assertEqual((plan["configuration"], plan["ordering_version"]), (1, 2))
        # The keys of both orderings: version 1's lexical scores and version 2's fused keys.
        keys = {value for value in scores if value}
        fused = dict.fromkeys(served["groups"]["exact"], 0.0)
        for group in ("lexical", "structural"):
            grouped = [item["revision_ref"] for item in served["items"]
                       if group in {route["route"] for route in item["exact_facts"]["route_matches"]}]
            for rank, rev in enumerate(grouped, 1):
                fused[rev] += 1 / (60 + rank)
        keys |= set(fused.values())
        self.assertGreaterEqual(len(keys), 3)
        text_forms = {repr(value).encode() for value in keys} | {f"{value:.6f}".encode() for value in keys}
        binary = {struct.pack(form, value) for value in keys for form in ("<d", ">d")}
        shown = json.dumps(served).encode() + (rendering or "").encode()
        self.assertFalse([form for form in text_forms if form in shown])
        self.assertEqual(self.stored_hits(text_forms | binary), ([], [], False))


class StatusSurvives(test_increment11e_db.RetrievalFixture):
    """TE-02: kind, status and interpretation state survive every rendering of an item."""

    def test_TE_02_kind_status_and_interpretation_survive_json_and_text_of_every_surface(self):
        from upms.ids import new_id

        term = word()
        commitment = self.create(kind="commitment", value=f"{term} open commitment fixture.")["revision_id"]
        source = self.own("Plain source note awaiting an interpretation.")
        out = self.send(self.mcp, "add_rendering", request_id=new_id(), of_revision=source, of_span=0,
                        edits=[{"insert_at": 0, "text": term + " ", "link_ref": source,
                                "basis": "Synthetic rendering witness."}], declarations=NONE)
        rendering = self.envelope(out)["result"]["revision_id"]
        self.build()
        self.build(tier="E2")
        self.inst.projection.run()
        server, wire, _ = self.mcp_server()
        # Search: JSON items and the text rendering.
        env, body, text = self.tool(server, wire, "search", query_text=term)
        self.assertIsNone(env["error"])
        items = {item["revision_ref"]: item for item in body["items"]}
        self.assertEqual((items[commitment]["modality"], items[commitment]["act_state"]), ("commitment", "open"))
        self.assertEqual((items[rendering]["modality"], items[rendering]["interpretation"]),
                         ("interpretation", "interpretation, unconfirmed"))
        header, = [row for row in text.splitlines() if row.startswith(f"[record {commitment} ")]
        self.assertIn(f"[record {commitment} commitment open;", header)
        # The rendering's text block cites its original and labels the interpretation's state.
        header, = [row for row in text.splitlines() if "via rendering_insertion" in row]
        self.assertTrue(header.startswith(f"[record {source} span 0;"), header)
        self.assertTrue(header.endswith("; interpretation unconfirmed]"), header)
        # Expand and the overview: each line's JSON and its text both carry kind and status.
        for operation, args in (("expand", {"revision": commitment, "detail": "excerpt"}),
                                ("get_overview", {"level": "L0", "detail": "excerpt"})):
            with self.subTest(operation=operation):
                env, body, text = self.tool(server, wire, operation, **args)
                self.assertIsNone(env["error"])
                line, = [line for line in body["lines"] if line.get("revision_id") == commitment
                         or any(s["revision_id"] == commitment for s in line.get("sources", []))]
                self.assertEqual((line["kind"], line["status"]), ("commitment", "open"))
                rendered, = [row for row in text.splitlines() if f"[{line['handle']}]" in row]
                self.assertIn('"kind":"commitment"', rendered)
                self.assertIn('"status":"open"', rendered)
        # The status change is carried the same way on every surface.
        self.assertIsNone(self.close_record(commitment, to_status="fulfilled")["error"])
        self.inst.projection.run()
        env, body, text = self.tool(server, wire, "expand", revision=commitment, detail="excerpt")
        line, = body["lines"]
        self.assertEqual(line["status"], "fulfilled")
        self.assertIn('"status":"fulfilled"', text)
        env, body, text = self.tool(server, wire, "search", query_text=term)
        item, = [item for item in body["items"] if item["revision_ref"] == commitment]
        self.assertEqual(item["act_state"], "fulfilled")
        self.assertIn(f"[record {commitment} commitment fulfilled", text)

    def retried_offer(self):
        """A key offer over six records, one of which is hidden before the exact retry."""
        label = word("ledger")
        server, wire, conn = self.mcp_server()
        owned = {self.create(author, key=f"{label} {n}")["revision_id"]: who for n, (author, who) in enumerate(
            ((conn, conn.session_id), (self.owner, self.ids["owner"])) * 2 + ((conn, conn.session_id),))}
        hidden = self.create(conn, key=f"{label} 5")["revision_id"]
        request = {"request_id": new_id(), "kind": "commitment", "key": label, "value": "Synthetic second record.",
                   "declarations": NONE}
        first = self.tool(server, wire, "record_coordination", **request)[1]["key_offer"]
        self.assertEqual({row["revision_id"] for row in first["similar_open_records"]}, {*owned, hidden})
        self.embargo(hidden)

        def retry(bound=None):
            answer = self.tool(server, wire, "record_coordination", max_content=bound, **request)
            self.assertIsNone(answer[0]["error"])
            self.assertEqual(answer[1]["key_offer"]["offer_id"], first["offer_id"])
            return answer

        return server, wire, owned, retry()[0]["sizes"]["content_ref"], retry

    def test_TE_02_a_retried_key_offer_keeps_its_marks_at_a_bound_that_fits_and_one_token_below(self):
        server, wire, owned, size, retry = self.retried_offer()
        for bound in (size, size - 1):
            with self.subTest(bound="fits" if bound == size else "one token too small"):
                pages = [retry(bound)]
                while pages[-1][0]["status"] == "cut":
                    self.assertLess(len(pages), 8, "the offer does not end")
                    pages.append(self.tool(server, wire, "record_coordination", max_content=bound,
                                           continuation_token=pages[-1][1]["key_offer"]["continuation_token"]))
                self.assertEqual(len(pages) == 1, bound == size)
                self.assertTrue(all(0 < env["sizes"]["content_ref"] <= bound for env, _, _ in pages))
                offers, rows = [body["key_offer"] for _, body, _ in pages], []
                for offer in offers:
                    rows += offer["similar_open_records"]
                    # The hidden record is neither shown nor counted.
                    self.assertEqual((offer["total"], offer["remaining"]), (len(owned), len(owned) - len(rows)))
                self.assertEqual(len(rows), len(owned))
                self.assertEqual({row["revision_id"]: (row["kind"], row["status"]) for row in rows},
                                 dict.fromkeys(owned, ("commitment", "open")))
                for row in rows:
                    self.assertIn(owned[row["revision_id"]], row["author"])

    def test_TE_02_a_retried_fresh_preview_keeps_each_kind_at_a_bound_that_fits_and_one_token_below(self):
        server, wire, conn = self.mcp_server()
        source = self.own("Synthetic source of an interpretation.", conn)
        commitment = self.create(conn)["revision_id"]
        token, _, _ = self.preview([source, commitment], conn)
        rendering = self.applied_rendering(source, conn)                         # the confirmation is now void
        request = {"request_id": new_id(), "confirmation_token": token}
        env, fresh, _ = self.tool(server, wire, "delete_confirm", **request)
        self.assertEqual((env["error"], fresh["status"]), ({"error": "preview_changed"}, "preview_changed"))
        size = env["sizes"]["content_ref"]
        for bound in (size, size - 1):
            with self.subTest(bound="fits" if bound == size else "one token too small"):
                pages, args = [], {}
                while not pages or "confirmation_token" not in pages[-1]:
                    self.assertLess(len(pages), 8, "the preview does not end")
                    env, body, _ = self.tool(server, wire, "delete_confirm", max_content=bound, **request, **args)
                    self.assertLessEqual(env["sizes"]["content_ref"], bound)
                    pages.append(body)
                    args = {"continuation_token": body.get("continuation_token")}
                self.assertEqual(len(pages) == 1, bound == size)
                self.assertEqual({(body["result_id"], body["status"], body["total"]) for body in pages},
                                 {(fresh["result_id"], "preview_changed", 3)})
                self.assertEqual({item["revision_id"]: (item["effect"], item["kind_or_label"])
                                  for body in pages for item in body["items"]},
                                 {source: ("target", "event"), commitment: ("target", "coordination"),
                                  rendering: ("derived", "rendering")})


class ContextStatus(test_increment11e_db.RetrievalFixture):
    """TE-02 (F-A16C8-02): get_context's retrieval text keeps a commitment's kind and status at
    both layers and on every page, and follows a status change."""

    def test_TE_02_get_context_retrieval_text_keeps_kind_and_status_at_both_layers_across_pages(self):
        from collections import Counter

        from .test_increment11e_repair2_db import ProjectionMatrix
        from .test_overview import SCAN_CLOCK
        from .test_session_capture import fields

        needle = word("subject")
        filler = " ".join("weekly import checks need a reviewer before the migration window closes".split() * 3)
        states = {}
        for number in range(12):
            ref = self.create(kind="commitment", key=word("key"), value=f"{needle} item {number} {filler}")["revision_id"]
            if number % 2:
                self.assertIsNone(self.close_record(ref, "fulfilled")["error"])
            states[ref] = "fulfilled" if number % 2 else "open"
        self.build()
        server, out, conn = self.mcp_server()
        task = word("task")
        checkpoint = {**fields(task), "objective": needle, "confirmed_work": [], "decision_refs": [],
                      "artifact_refs": [], "obligation_refs": [], "blockers": [], "open_questions": [], "next_steps": []}
        self.assertIsNone(self.checkpoint(checkpoint, conn, declarations=NONE)["error"])

        def walk(detail):
            seen, later, rows = Counter(), set(), {}
            for page, (env, body, text) in enumerate(ProjectionMatrix.pages(
                    self, server, out, "get_context", {"task_ref": task, "detail": detail}), 1):
                self.assertEqual(env["detail"], detail)
                for item in body["retrieval"]["items"]:
                    ref = item["revision_ref"]
                    if ref not in states:
                        continue
                    seen[ref] += 1
                    later.update([ref] if page > 1 else [])
                    self.assertEqual((item["modality"], item["act_state"]), ("commitment", states[ref]))
                    row, = [row for row in text.splitlines() if row.startswith(f"[record {ref};")]
                    rows[ref] = row
                    # The message names the missing qualification, not the row's text or identifiers.
                    self.assertTrue(f"; commitment {states[ref]}; " in row, f"retrieval row lacks 'commitment {states[ref]}'")
            self.assertEqual(seen, Counter(dict.fromkeys(states, 1)))
            self.assertTrue(later, "no commitment hit reached a later page")
            return rows

        with patch.object(overview, "time", SCAN_CLOCK), patch.object(
                search, "_query_vector", return_value=(None, "embedding_model", 0)), patch.object(
                self.inst.delivery, "initial_allowance", 200_000):
            for detail in ("index", "excerpt"):
                with self.subTest(detail=detail):
                    walk(detail)
            # Closing an open commitment changes its retrieval text at both layers.
            closed = next(ref for ref, state in states.items() if state == "open")
            self.assertIsNone(self.close_record(closed, "fulfilled")["error"])
            self.inst.projection.run()
            states[closed] = "fulfilled"
            for detail in ("index", "excerpt"):
                with self.subTest(detail=detail, after="close"):
                    self.assertNotIn("commitment open", walk(detail)[closed])


class ContinuationBinding(test_increment11e_db.RetrievalFixture):
    def test_X7_every_byte_of_a_continuation_is_authenticated_and_bound_to_its_session(self):
        import base64

        needle = word()
        for n in range(3):
            self.put(f"{needle} paged continuation fixture {n}")
        self.build()
        first, _ = self.visible_search(needle, page_size=1)
        token = first["continuation_token"]
        prefix, body = token.split(".", 1)
        raw = base64.urlsafe_b64decode(body + "=" * (-len(body) % 4))
        refused = {"error": "position_unsatisfied", "reason": "token"}
        # An altered page position, plan or snapshot inside the token is any changed byte of it:
        # each one alone is refused, and the refusal says nothing of the token's content.
        for at in range(len(raw)):
            changed = bytearray(raw)
            changed[at] ^= 1
            forged = prefix + "." + base64.urlsafe_b64encode(bytes(changed)).decode().rstrip("=")
            envelope, result, text = self.search(continuation_token=forged)
            self.assertEqual((envelope["error"], result, text), (refused, None, None), at)
        for forged in (token[:-4], token + "AAAA", "v2." + body):
            envelope, result, _ = self.search(continuation_token=forged)
            self.assertEqual((envelope["error"], result), (refused, None))
        # Session B of the same principal is refused; A's own continuation then serves the next page.
        envelope, result, _ = self.search(self.session(), continuation_token=token)
        self.assertEqual((envelope["error"], result), (refused, None))
        envelope, second, _ = self.search(continuation_token=token)
        self.assertIsNone(envelope["error"])
        self.assertEqual(len(second["groups"]["exact"]), 1)
        self.assertTrue(set(second["groups"]["exact"]).isdisjoint(first["groups"]["exact"]))



class HostFindingsStayOwnerOnly(test_increment11e_db.RetrievalFixture):
    def greeting(self, transmitter):
        import io
        import os

        from upms import daemon, protocol

        wire = io.BytesIO()
        protocol.write_frame(wire, {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                                    "transmitter_credential": self.secret[transmitter].hex()})
        wire.seek(0)
        response = io.BytesIO()
        self.d.serve(daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid())), wire, response)
        return response.getvalue()

    def test_HC_1_f_no_agent_facing_tool_result_carries_a_host_finding(self):
        from upms import hostcheck
        from .test_session_capture import fields

        marks = ("hcfixturewarnsummary", "hcfixturewarnaction", "hcfixtureunknownsummary", "hcfixtureunknownaction",
                 "hcfixturedetail")
        report = {"run": {"checker_sha256": "fixture", "python": "3.12", "time": "2040-01-01T00:00:00+00:00"},
                  "findings": [hostcheck.checker.finding("swap", "WARN", marks[0], marks[4], marks[1]),
                               hostcheck.checker.finding("coredump", "UNKNOWN", marks[2], marks[4], marks[3])]}
        self.d.host_checks._publish(report)
        self.assertEqual(self.ok(self.connection("cli"), "status")["hostcheck"]["warnings"], 1)
        server, wire, _ = self.mcp_server()
        replies = []

        called = set()

        def rpc(method, params):
            if method == "tools/call":
                called.add(params["name"])
            reply = self.rpc(server, wire, method, params)
            replies.append(json.dumps(reply))
            return reply

        def call(tool, **args):
            reply = rpc("tools/call", {"name": "upms_" + tool, "arguments": args})
            parts = [part["text"] for part in reply["result"]["content"]]
            envelope = json.loads(parts[0])
            self.assertIsNone(envelope["error"], (tool, envelope["error"]))
            return json.loads(parts[1]) if len(parts) > 1 else envelope.get("result")

        listed = rpc("tools/list", {})["result"]["tools"]
        rpc("prompts/list", {})
        term = word()
        note = call("save_note", text=f"{term} host finding fixture note.", declarations=NONE)["revision_id"]
        other = call("save_note", text=f"{term} second fixture note for lifecycle.", declarations=NONE)["revision_id"]
        third = call("save_note", text=f"{term} third fixture note to delete.", declarations=NONE)["revision_id"]
        call("save_checkpoint", **fields(), declarations=NONE)
        call("add_rendering", of_revision=note, of_span=0, declarations=NONE,
             edits=[{"insert_at": 0, "text": "Topic ", "link_ref": note, "basis": "fixture"}])
        self.build()
        self.build(tier="E2")
        self.inst.projection.run()
        call("expand", revision=note, detail="full")
        call("explain_access", target=note)
        offer = call("record_coordination", kind="commitment", key="hc fixture " + term, value="due soon",
                     declarations=NONE)["key_offer"]
        record = call("record_coordination", kind="commitment", key="hc fixture " + term, value="due soon",
                      declarations=NONE, key_offer_ref=offer["offer_id"],
                      key_choice={"new": {"label": "hc fixture " + term, "language": "en"}})["revision_id"]
        call("close_coordination", revision=record, to_status="fulfilled", declarations=NONE)
        for level in ("L0", "L1"):
            call("get_overview", level=level)
        call("get_context")
        found = call("search", query_text=term)
        self.assertTrue(found["groups"]["exact"])
        call("discover")
        corrected = call("correct", target_revision=other, replacement=f"{term} corrected fixture note.")["revision_id"]
        call("suppress", target_revision=corrected)
        call("lift_suppression", target_revision=corrected)
        call("redact", event_revision=note, remove_spans=[{"byte_start": 0, "byte_end": len(term) + 1}])
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id=%s", (third,))[0]
        call("get_history", logical_id=logical)
        call("get_evidence", item=third)
        preview = call("delete_preview", targets=[third])
        token = preview.get("confirmation_token") or preview["preview"]["confirmation_token"]
        deletion = call("delete_confirm", confirmation_token=token)["deletion_id"]
        call("deletion_status", deletion_id=deletion)
        rpc("tools/call", {"name": "upms_cancel_deletion", "arguments": {"deletion_id": deletion}})
        self.assertEqual(called, {tool["name"] for tool in listed})     # every agent-facing tool
        replies.append(self.greeting("mcp").decode())
        everything = "\n".join(replies)
        self.assertEqual([mark for mark in marks if mark in everything], [])
        self.assertNotIn("hostcheck", everything)
        # The owner's own direct-entry status still carries them (positive control).
        status = json.dumps(self.ok(self.connection("cli"), "status"))
        self.assertTrue(all(mark in status for mark in (marks[0], marks[1], marks[2], marks[3])))


class FStructStorage(test_increment11e_db.RetrievalFixture):
    """CH-2 over every F-STRUCT fixture, in three parts reported separately: the storage format
    (chunk records of both versions hold numbers and identifiers only, no heading text), stored
    version-1 vectors and stored version-2 vectors, each recomputed by an independent model run
    from the stored window's own bytes (and, under version 2, an independently built header)."""

    def test_CH_2_every_fixture_stores_independent_v1_and_v2_vectors_and_records_without_heading_text(self):
        from pathlib import Path

        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        from upms import embedding
        from upms.ids import is_id
        from .fstruct import FIXTURES

        fixtures = [fixture for fixture in FIXTURES if fixture.text]
        revisions = {}
        for fixture in fixtures:
            raw = fixture.text.encode()
            revisions[self.put(fixture.text, [(raw[lo:hi].decode(), "en", "Latn") for lo, hi in fixture.spans])] = fixture
        model_dir = Path(self.jobs.model_directory)
        tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
        options = ort.SessionOptions()
        options.intra_op_num_threads = options.inter_op_num_threads = 1
        model = ort.InferenceSession(str(model_dir / "model.onnx"), options, providers=["CPUExecutionProvider"])

        def independent(text):
            ids = np.array([tokenizer.encode(text).ids], dtype=np.int64)
            self.assertLessEqual(ids.shape[1], 512)
            hidden = model.run(None, {"input_ids": ids, "attention_mask": np.ones_like(ids),
                                      "token_type_ids": np.zeros_like(ids)})[0][0]
            pooled = hidden.astype(np.float64).mean(axis=0)
            return (pooled / np.linalg.norm(pooled)).astype(np.float32)

        def header(path):
            # D4 §9.7 item 4: the channel and the heading path, at most 48 tokens, the path
            # shortened from its root. Built here from F-STRUCT's own heading paths.
            parts = list(path)
            while parts:
                built = "direct_entry | " + " > ".join(parts)
                if len(tokenizer.encode(built, add_special_tokens=False).ids) <= 48:
                    return built
                self.assertGreater(len(parts), 1, "a single over-long heading: outside this fixture set")
                parts.pop(0)
            return "direct_entry"

        headings = {h for fixture in fixtures for chunk in fixture.v2 for h in chunk.heading_path if len(h) >= 4}
        short = {h for fixture in fixtures for chunk in fixture.v2 for h in chunk.heading_path if len(h) < 4}
        self.assertGreaterEqual(len(headings), 8)
        checked, shapes = {1: 0, 2: 0}, set()
        expected = {1: {r: f.v1 for r, f in revisions.items()},
                    2: {r: f.v2 for r, f in revisions.items()}}
        for version in (1, 2):
            with self.subTest(version=version):
                self.build(tier="A", embedding_version=version)
                rows = [(loc, vec) for loc, vec in self.rows(embedding.VERSIONS[version], physical=True)
                        if loc.revision in revisions]
                self.assertCountEqual(
                    [(loc.revision, loc.chunk) for loc, _ in rows],
                    [(r, number) for r, windows in expected[version].items()
                     for number in range(len(windows))])
                for loc, vector in rows:
                    # Storage format: no heading text, then only identifiers, numbers and the representation.
                    dumped = json.dumps(loc.data(), ensure_ascii=False)
                    self.assertEqual([h for h in headings if h in dumped], [])
                    leaves = list(loc.data())
                    while leaves:
                        value = leaves.pop()
                        if isinstance(value, (list, tuple)):
                            leaves.extend(value)
                            continue
                        self.assertTrue(value is None or type(value) is int or value in ("original", "rendering")
                                        or (isinstance(value, str) and is_id(value)),
                                        f"record leaf of {type(value).__name__}, {len(str(value))} characters,"
                                        f" heading text: {value in headings or value in short}")
                    fixture = revisions[loc.revision]
                    text = fixture.text.encode()[loc.start:loc.end].decode()
                    chunk = expected[version][loc.revision][loc.chunk]
                    self.assertEqual((loc.start, loc.end), (chunk.byte_start, chunk.byte_end), fixture.name)
                    self.assertEqual(tuple(number for number, _, _ in loc.spans), chunk.spans, fixture.name)
                    if version == 1:
                        model_input = "query: " + text
                    else:
                        self.assertEqual(loc.region, chunk.region, fixture.name)
                        path = chunk.heading_path
                        shapes.add((len(path), loc.region > 0, len(loc.spans) > 1))
                        model_input = "passage: " + header(path) + "\n" + text.strip()
                    self.assertTrue(np.array_equal(vector, independent(model_input)), (fixture.name, version, loc.chunk))
                    checked[version] += 1
        self.assertGreaterEqual(len(shapes), 4, shapes)
        print(f"CH-2 vectors checked against F-STRUCT: v1 {checked[1]}, v2 {checked[2]};"
              f" v2 shapes (path depth, region>0, spans>1) {sorted(shapes)}", flush=True)
