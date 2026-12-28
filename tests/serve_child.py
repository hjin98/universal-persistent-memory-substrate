"""``upmsd`` or ``upms-worker`` as a child process of a test: ``python -m tests.serve_child daemon --config PATH``.

With ``UPMS_PG_TCP=1``, for a sandbox without Unix sockets, the instance's cluster is already running on
127.0.0.1 at the port in ``SERVE_TCP``, and only the way to it differs. ``upmsd`` cannot serve there, since its
own socket is a Unix socket; a start that is refused does not reach it."""
import os
import sys

from psycopg.conninfo import make_conninfo

from upms import config, daemon, worker


def main():
    program, *arguments = sys.argv[1:]
    if port := os.environ.get("SERVE_TCP"):
        config.Config._conninfo = lambda self, user, database=None: make_conninfo(
            host="127.0.0.1", port=port, dbname=database or self.database, user=user)
        daemon._service_cluster_running = lambda cfg: True
    return {"daemon": daemon, "worker": worker}[program].main(arguments)


if __name__ == "__main__":
    raise SystemExit(main())
