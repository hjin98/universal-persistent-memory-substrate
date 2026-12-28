"""Write the schema that a new instance has to ``src/upms/db/recorded_schema.json`` (D4 §5.4 point 4).

Run after adding a migration, from the repository: ``PYTHONPATH=src:. python tools/record_schema.py``
with ``UPMS_PG_BIN`` set. It uses a throwaway PostgreSQL cluster of its own.
"""
from pathlib import Path

import psycopg

from tests.pgcluster import Cluster
from upms.db import migrate, schema_record


def main():
    cluster = Cluster().start()
    try:
        dsn = cluster.conninfo(cluster.create_database("record"))
        migrate.migrate(dsn)
        with psycopg.connect(dsn, autocommit=True) as conn:
            text = schema_record.record(conn)
    finally:
        cluster.stop()
    (Path(schema_record.__file__).parent / schema_record.FILE).write_text(text, "utf-8")


if __name__ == "__main__":
    main()
