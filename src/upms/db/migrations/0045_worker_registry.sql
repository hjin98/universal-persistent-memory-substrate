-- 0045: a worker checks the registry under its own migration guard before it serves
-- (the migration and serving contract, proposal 0.1, M3). Read access to the registry only.
GRANT USAGE ON SCHEMA upms_migration TO upms_worker;
GRANT SELECT ON upms_migration.record TO upms_worker;
