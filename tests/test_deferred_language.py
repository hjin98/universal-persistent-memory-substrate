"""Source custody while deferred language detection opens and hands off text."""
from contextlib import contextmanager, nullcontext
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from upms import deferred_language as lane
from upms.errors import UpmsError


class DeferredLanguage(unittest.TestCase):
    def test_p71r_custody_covers_the_key_text_and_identifier(self):
        readers, events = set(), []
        attempt = SimpleNamespace(started=0, check=lambda: None)
        jobs = Mock(tenant="tenant")
        jobs.committer.key_cache.attempt.side_effect = lambda: nullcontext(attempt)
        job = lane.Job(("revision", "scope", None, None, "ref"), [(0, 0, 4, 0)], "manifest", None)

        @contextmanager
        def reading(scopes):
            readers.update(scopes)
            try:
                yield SimpleNamespace(attempt=attempt)
            finally:
                readers.difference_update(scopes)

        def open_payload(_sealed, _tenant, _ref, key, _clock):
            self.assertEqual(readers, {"scope"})
            key()
            events.append("opened")
            return b"text"

        def take_lease(*_):
            self.assertEqual(readers, {"scope"})
            events.append("key")

        def identify(texts, *, deadline):
            self.assertEqual(texts(), ["text"])
            self.assertEqual(readers, {"scope"})
            events.append("identifier")
            raise UpmsError("processing_deferred", reason="language_identifier_timeout")

        jobs.committer.reading.side_effect = reading
        jobs._lease.side_effect = take_lease
        with (patch.object(lane, "_sealed", return_value=b"sealed"),
              patch.object(lane.reads, "read_snapshot", return_value=Mock()),
              patch.object(lane, "_current"),
              patch.object(lane.index_jobs, "_key_row"),
              patch.object(lane.lexical, "open_payload", open_payload),
              patch.object(lane.language_worker, "call_each", identify)):
            self.assertEqual(lane._outputs(jobs, {}, job), (None, "language_identifier_timeout", True))
        self.assertEqual(events, ["key", "opened", "identifier"])
        self.assertFalse(readers)
