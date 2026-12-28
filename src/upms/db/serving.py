"""Transaction admission for every session opened with a serving process's DSN."""
import psycopg


class ServingDSN(str):
    """Carry the instance's admission context through the existing session factories."""

    def __new__(cls, value, admit):
        dsn = super().__new__(cls, value)
        dsn.admit = admit
        return dsn


def connect(dsn, **options):
    try:
        conn = _Session.connect(str(dsn), **options)
    except psycopg.OperationalError as error:
        error.outage = True
        raise
    if isinstance(dsn, ServingDSN):
        conn.admit = dsn.admit
        conn.prepare_threshold = None   # psycopg's own PREPARE would take the check of the statement after it
    return conn


def is_outage(error):
    """A primary database outage (D4 §18): the server opened no session, or this one ended without the program
    closing it. Any other failure of the database, whatever its class, is the program's own."""
    return getattr(error, "outage", False)


class _Session(psycopg.Connection):
    admit = None

    def _check_connection_ok(self):
        try:
            super()._check_connection_ok()
        except psycopg.Error as error:
            error.outage = self.broken
            raise

    def commit(self):
        if self.admit is None or self.pgconn.transaction_status != psycopg.pq.TransactionStatus.IDLE:
            super().commit()

    def rollback(self):
        if self.admit is None or self.pgconn.transaction_status != psycopg.pq.TransactionStatus.IDLE:
            super().rollback()

    def wait(self, gen, *args, **kwargs):
        # Psycopg 3.3 drives explicit BEGIN, implicit BEGIN and single-statement
        # autocommit through wait under the connection lock. The generator sends
        # before its first readiness wait. Never hold the fence over the wait,
        # or check again inside a transaction (including COMMIT and ROLLBACK).
        if self.admit is not None and self.pgconn.transaction_status == psycopg.pq.TransactionStatus.IDLE:
            gen = self._admitted(gen)
        try:
            return super().wait(gen, *args, **kwargs)
        except psycopg.Error as error:
            error.outage = self.broken
            raise

    def _admitted(self, gen):
        try:
            with self.admit():
                ready = next(gen)
            while True:
                ready = gen.send((yield ready))
        except StopIteration as done:
            return done.value
