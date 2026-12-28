SET LOCAL ROLE upms_owner;
CREATE SEQUENCE upms_meta.archive_look_order;
CREATE TABLE upms_meta.archive_look (
    tenant text NOT NULL,
    subject text NOT NULL,
    data jsonb NOT NULL,
    PRIMARY KEY (tenant, subject)
);
GRANT SELECT, INSERT, UPDATE, DELETE ON upms_meta.archive_look TO upms_core;
GRANT USAGE ON SEQUENCE upms_meta.archive_look_order TO upms_core;
RESET ROLE;
