"""Shared fixtures: one PostgreSQL cluster per test run, one database per test class."""
from __future__ import annotations

import atexit
import contextlib
import os
import shutil
import tempfile
import unittest

import psycopg

from upms import bootstrap, credentials, crypto
from upms.committer import Committer
from upms.db import migrate
from upms.ids import new_id

from .pgcluster import Cluster

_cluster: Cluster | None = None


def cluster() -> Cluster:
    global _cluster
    if _cluster is None:
        _cluster = Cluster().start()
    return _cluster


def stop_cluster() -> None:
    global _cluster
    if _cluster is not None:
        _cluster.stop()
        _cluster = None


atexit.register(stop_cluster)


def database_outage(message="private diagnostic"):
    """What a session raises that its server has ended (``db.serving``)."""
    error = psycopg.OperationalError(message)
    error.outage = True
    return error


class DbCase(unittest.TestCase):
    """A fresh, migrated database per test class."""

    migrate_on_setup = True

    @classmethod
    def setUpClass(cls) -> None:
        c = cluster()
        cls.dbname = "t_" + new_id()[:12]
        c.create_database(cls.dbname)
        cls.super_dsn = c.conninfo(cls.dbname)
        cls.core_dsn = c.conninfo(cls.dbname, "upms_core")
        cls.worker_dsn = c.conninfo(cls.dbname, "upms_worker")
        cls.prepare_schema()

    @classmethod
    def prepare_schema(cls) -> None:
        """Bring the new database to the schema the class serves on; an upgrade test starts it
        from an older registry instead."""
        if cls.migrate_on_setup:
            migrate.migrate(cls.super_dsn)

    def sql(self, query: str, params=(), dsn: str | None = None):
        with psycopg.connect(dsn or self.super_dsn, autocommit=True) as c:
            cur = c.execute(query, params)
            return cur.fetchall() if cur.description else None


class ReplicaDbCase(DbCase):
    """An isolated primary and physical standby, discarded even after fixture failure."""

    archive_wal = False

    @classmethod
    def setUpClass(cls):
        primary = Cluster(primary_for_replica=True, archive_wal=cls.archive_wal)
        cls.addClassCleanup(primary.stop)
        cls.primary = primary.start()
        cls.dbname = primary.create_database("t_" + new_id()[:12])
        cls.super_dsn = primary.conninfo(cls.dbname)
        cls.core_dsn = primary.conninfo(cls.dbname, "upms_core")
        cls.worker_dsn = primary.conninfo(cls.dbname, "upms_worker")
        migrate.migrate(cls.super_dsn)
        secondary = Cluster()
        cls.addClassCleanup(secondary.stop)
        cls.secondary = secondary.start(upstream=primary)
        cls.secondary_dsn = secondary.conninfo(cls.dbname, "upms_core")


class TenantCase(DbCase):
    """A migrated database with a bootstrapped tenant and a live committer."""

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls.keydir = tempfile.mkdtemp(prefix="upmskeys")
        cls.kms = crypto.LocalKeyStore(os.path.join(cls.keydir, "scope_keys.json"))
        cls.tenant = "tenant-" + new_id()[:8]
        # A class may fix the request key; a restored instance derives it from the log key (I-13).
        cls.request_key = getattr(cls, "fixed_request_key", None) or os.urandom(32)
        cls.committer = Committer(cls.core_dsn, cls.tenant, cls.kms, cls.request_key)
        cls.committer.acquire()
        # ``upms init``: the server key in the KMS, every secret in its own file (§4.2).
        cls.credential_places = credentials.CredentialPlaces(os.path.join(cls.keydir, "owner"),
                                                             os.path.join(cls.keydir, "services"))
        cls.ids = credentials.provision(cls.committer, cls.kms, cls.credential_places, quota_bytes=64 << 30)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.committer.close()
        shutil.rmtree(cls.keydir, ignore_errors=True)       # the class's key file and credentials


@contextlib.contextmanager
def offline_for_upgrade(inst, *committers):
    """The operator stops the instance for an upgrade (contract proposal 0.2, M8): its committer
    sessions, the given fixture committers' and its serving session close; afterwards they reopen in
    ``Instance.start``'s order. In-process fixtures stand in for stopping the processes; the upgrade's
    isolated server is tested with processes (``test_migration_contract``)."""
    held = []
    for c in (inst.committer, *committers):
        if c is not None and all(c is not h for h in held):
            held.append(c)
    for c in held:
        c.close()
    inst.release_serving()
    try:
        yield
    finally:
        inst.hold_serving()
        for c in held:
            c.acquire()


def second_tenant(core_dsn: str) -> dict:
    """Bootstrap another tenant in the same database, for tenant-binding tests."""
    tenant = "other-" + new_id()[:6]
    keydir = tempfile.mkdtemp(prefix="upmskeys")
    atexit.register(shutil.rmtree, keydir, ignore_errors=True)      # F-11B-R4-04: nothing else removes it
    kms = crypto.LocalKeyStore(os.path.join(keydir, "k.json"))
    c = Committer(core_dsn, tenant, kms, os.urandom(32))
    c.acquire()
    ids = bootstrap.init_tenant(c, server_key=os.urandom(32), owner_credential=os.urandom(32),
                                service_credentials={s: os.urandom(32) for s in bootstrap.SERVICES},
                                quota_bytes=1 << 20)
    ids.update(tenant=tenant, committer=c)
    return ids
