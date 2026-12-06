SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.event ADD CONSTRAINT event_observed_time_precision
    CHECK ((observed_at IS NULL) = (observed_precision = 'unknown'));

RESET ROLE;
