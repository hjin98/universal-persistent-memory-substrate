SET LOCAL ROLE upms_owner;

-- A stored label either has its sealed vectors or a terminal, content-free reason
-- (F-C10B-R01): a label the model cannot take is recorded once, never retried.
ALTER TABLE serving.a_label ALTER COLUMN sealed DROP NOT NULL;
ALTER TABLE serving.a_label ADD COLUMN reason text;
ALTER TABLE serving.a_label ADD CONSTRAINT a_label_vector_or_reason
  CHECK ((sealed IS NULL) = (reason IS NOT NULL));

RESET ROLE;
