SET LOCAL ROLE upms_owner;

-- A snapshot of the bound targets, ordered by the canonical binding epoch.
CREATE TABLE canonical.secondary_binding (
    tenant_id text NOT NULL REFERENCES upms_meta.tenant,
    epoch bigint NOT NULL CHECK (epoch > 0),
    commit_position bigint NOT NULL,
    committed_at timestamptz NOT NULL,
    cut bigint NOT NULL CHECK (cut >= 0),
    history text,
    targets jsonb NOT NULL CHECK (jsonb_typeof(targets) = 'object'),
    PRIMARY KEY (tenant_id, epoch)
);
GRANT SELECT, INSERT ON canonical.secondary_binding TO upms_core;

ALTER TABLE canonical.backup_inventory ADD COLUMN secondary_target text;

RESET ROLE;
