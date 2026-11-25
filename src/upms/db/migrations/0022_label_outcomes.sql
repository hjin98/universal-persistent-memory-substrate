SET LOCAL ROLE upms_owner;

-- A stored label either has its sealed vectors or a content-free reason
-- (F-C10B-R01). A permanent input refusal has no retry time and is never selected
-- again; a transient runtime failure carries the time after which it may be retried,
-- with bounded backoff (F-I10B3-A02).
ALTER TABLE serving.a_label ALTER COLUMN sealed DROP NOT NULL;
ALTER TABLE serving.a_label ADD COLUMN reason text;
ALTER TABLE serving.a_label ADD COLUMN retry_after timestamptz;
ALTER TABLE serving.a_label ADD COLUMN attempts integer NOT NULL DEFAULT 0;
ALTER TABLE serving.a_label ADD CONSTRAINT a_label_vector_or_reason
  CHECK ((sealed IS NULL) = (reason IS NOT NULL));
ALTER TABLE serving.a_label ADD CONSTRAINT a_label_retry_only_for_reasons
  CHECK (retry_after IS NULL OR reason IS NOT NULL);

RESET ROLE;
