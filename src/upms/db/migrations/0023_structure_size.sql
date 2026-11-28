-- Schema version 23: the structure part's size (owner decision D-186; reading I-213).
--
-- A search answer's content parts hold memory text and the structure around it (identities,
-- counts, coverage, continuations). `c_ref` counts the memory text only (D2 §2's `C_ref`);
-- `g_ref` counts the rest, under its own per-class bound. Every other operation still counts
-- its whole content parts as `c_ref`, with `g_ref = 0`, as do releases committed before this
-- version. A task's allowance is drawn by `c_ref + g_ref`. A size-only entry has neither.

SET LOCAL ROLE upms_owner;

ALTER TABLE canonical.release
  ADD COLUMN g_ref integer NOT NULL DEFAULT 0 CHECK (g_ref >= 0),
  ADD CONSTRAINT release_size_only_has_no_structure CHECK (entry_kind = 'content' OR g_ref = 0);

RESET ROLE;
