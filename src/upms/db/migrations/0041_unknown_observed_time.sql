SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.event ALTER COLUMN observed_at DROP NOT NULL;

RESET ROLE;
