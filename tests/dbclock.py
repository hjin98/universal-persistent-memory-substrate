"""The controllable database clock (evidence 1.90 §1 principle 2, F-A16C8-03).

Every SQL time function a UPMS session calls without a schema (now, clock_timestamp,
statement_timestamp, transaction_timestamp) resolves through the database's search_path to these,
which add the test's shift to the server's own clock, or give the time at which the test holds it.
The owners then read the simulated time as they run; no stored time is rewritten. Functions
that pin search_path to pg_catalog keep the real clock (none of them reads the time)."""
from __future__ import annotations

import time
from unittest.mock import patch

import psycopg

CLOCK_SQL = """
CREATE SCHEMA upms_testclock;
CREATE TABLE upms_testclock.shift (one boolean PRIMARY KEY DEFAULT true CHECK (one), by interval NOT NULL,
  held timestamptz);
INSERT INTO upms_testclock.shift (by) VALUES (interval '0');
GRANT USAGE ON SCHEMA upms_testclock TO PUBLIC;
GRANT SELECT ON upms_testclock.shift TO PUBLIC;
CREATE FUNCTION upms_testclock.clock_timestamp() RETURNS timestamptz LANGUAGE sql VOLATILE
  AS $$ SELECT coalesce(held, pg_catalog.clock_timestamp() + by) FROM upms_testclock.shift $$;
CREATE FUNCTION upms_testclock.statement_timestamp() RETURNS timestamptz LANGUAGE sql STABLE
  AS $$ SELECT coalesce(held, pg_catalog.statement_timestamp() + by) FROM upms_testclock.shift $$;
CREATE FUNCTION upms_testclock.transaction_timestamp() RETURNS timestamptz LANGUAGE sql STABLE
  AS $$ SELECT coalesce(held, pg_catalog.transaction_timestamp() + by) FROM upms_testclock.shift $$;
CREATE FUNCTION upms_testclock.now() RETURNS timestamptz LANGUAGE sql STABLE
  AS $$ SELECT coalesce(held, pg_catalog.now() + by) FROM upms_testclock.shift $$;
"""


# To a given time; the clock then runs at the real rate.
# Seconds only: an interval with days would follow the session's daylight-saving shifts.
MOVE_SQL = ("UPDATE upms_testclock.shift SET held = NULL, by = make_interval(secs => extract(epoch FROM"
            " %s::timestamptz - pg_catalog.clock_timestamp()))")


def install(superuser_dsn, when=None):
    """Every session that connects to this database from now on reads the injected clock, moved to ``when``."""
    with psycopg.connect(superuser_dsn, autocommit=True) as conn:
        conn.execute(CLOCK_SQL)
        if when is not None:
            conn.execute(MOVE_SQL, (when,))
        name, = conn.execute("SELECT current_database()").fetchone()
        conn.execute(f'ALTER DATABASE "{name}" SET search_path = upms_testclock, pg_catalog, "$user", public')


class InjectedClock:
    """Mix in before a ``DbCase``: its database reads the injected clock."""

    @classmethod
    def setUpClass(cls):
        from upms.db import migrate as migrations

        real = migrations.migrate

        def migrate_then_clock(dsn, *args, **kwargs):
            report = real(dsn, *args, **kwargs)
            install(dsn)
            return report

        # Before the instance opens its first connection, so every session reads the injected clock.
        with patch.object(migrations, "migrate", migrate_then_clock):
            super().setUpClass()

    def at(self, when):
        """Move the injected clocks to ``when``; from there they run at the real rate."""
        self.sql(MOVE_SQL, (when,))
        self.origin = (when.timestamp(), time.time())
        now, = self.sql("SELECT clock_timestamp()")[0]
        self.assertLess(abs(now.timestamp() - when.timestamp()), 60)     # the shadowing is in force

    def hold(self, when):
        """Set the database clock to ``when`` and stop it there."""
        self.sql("UPDATE upms_testclock.shift SET held = %s", (when,))
        self.assertEqual(self.sql("SELECT clock_timestamp()"), [(when,)])

    def wall(self):
        base, real = self.origin
        return base + time.time() - real
