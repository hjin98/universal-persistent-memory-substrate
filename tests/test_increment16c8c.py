"""Increment 16c-8c without a database: W-28's protection record and the general record it is told apart from
(evidence 1.79 W-28, §7; D4 §24 R-10). The emitted protection record on a real one-node instance is tested in
``test_increment16c8c_db.NodeLossEvidence``."""
from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.study import __main__ as study
from tools.study.records import evidence, protection_claim, protection_evidence

SHARED = {"result": "pass", "build_hashes": {}, "profile_revision": "p", "configuration_revision": "c",
          "fixture_seeds": [], "mutants": {"m": "killed"}, "executed": True, "failpoint_fired": None}
FIELDS = {"subject": "fixture", "property": "protection row", "oracle": "fixture", "limitations": [], **SHARED}
PROTECTION_FIELDS = {"protection_observed", "protection_row", "node_loss_durability", "node_loss_statement",
                     "caller_input"}


def state(row, synchronized):
    return {"would_lose": {"row": row}, "replica_synchronized": synchronized}


def emit(root, operation, name, packet):
    """Run a record producer as its command line does; (exit code, emitted record or failure)."""
    source, run = Path(root) / f"{name}.json", Path(root) / name
    source.write_text(json.dumps(packet))
    with patch("sys.stderr", io.StringIO()):
        code = study.main([operation, str(source), str(run)])
    return code, json.loads((run / ("result.json" if code == 0 else "failure.json")).read_text())


class NodeLossClaim(unittest.TestCase):
    def test_W28_claim_follows_the_protection_state_and_refuses_an_inconsistent_one(self):
        for row in ("none", "declared_only", "verified_off_machine"):
            with self.subTest(row=row):
                record = protection_evidence(**SHARED, protection=state(row, False))
                self.assertEqual((record["protection_row"], record["node_loss_durability"]), (row, "unclaimed"))
                self.assertEqual(protection_claim(record), ("unclaimed", row))
        replica = protection_evidence(**SHARED, protection=state("replica", True))
        self.assertEqual((replica["protection_row"], replica["node_loss_durability"]), ("replica", "claimed"))
        self.assertEqual(protection_claim(replica), ("claimed", "replica"))
        for inconsistent in (state("replica", False), state("none", True), state("other", False)):
            with self.subTest(inconsistent=inconsistent):
                with self.assertRaisesRegex(ValueError, "inconsistent protection"):
                    protection_evidence(**SHARED, protection=inconsistent)

    def test_W28_failed_or_gapped_case_with_a_replica_leaves_node_loss_unclaimed(self):
        for change, result in (({"result": "fail"}, "fail"), ({"mutants": {"m": "survived"}}, "gap"),
                               ({"executed": False}, "gap")):
            with self.subTest(change=change):
                record = protection_evidence(**{**SHARED, **change}, protection=state("replica", True))
                self.assertEqual((record["result"], record["node_loss_durability"]), (result, "unclaimed"))
                self.assertIn(f"result is {result}", record["node_loss_statement"])

    def test_W28_omitted_observation_is_an_unobserved_gap_protection_record(self):
        """F-A16C8Q-01's omitted observation, through the command line: a passing caller result without the
        observed protection object is an explicit unobserved gap protection record, never a general record."""
        with tempfile.TemporaryDirectory() as root:
            code, record = emit(root, "protection-evidence", "unobserved",
                                {**SHARED, "oracle": "The drill confirmed node-loss durability"})
            self.assertEqual((code, record["kind"], record["result"], record["node_loss_durability"],
                              record["protection_observed"], record["observed_result"]),
                             (0, "protection", "gap", "not_observed", None, "pass"))
            self.assertEqual(protection_claim(record), ("not_observed", None))
            self.assertEqual((record["oracle"], record["caller_input"]["oracle"]),
                             ("None: no `upms status` protection object was observed, so the case is a gap",
                              "The drill confirmed node-loss durability"))

    def test_W28_general_record_is_never_protection_evidence(self):
        """F-A16C8Q-01's second manifestation, through the command line: a general record whose own subject and
        property assert deployment protection, with a passing result, carries no protection field and does not
        qualify as W-28 evidence. The general producer takes no protection object."""
        packet = {**FIELDS, "subject": "deployment protection",
                  "property": "Acknowledged commits survive destruction of the primary machine"}
        with tempfile.TemporaryDirectory() as root:
            code, record = emit(root, "evidence", "general", packet)
            self.assertEqual((code, record["kind"], record["result"]), (0, "general", "pass"))
            self.assertFalse(PROTECTION_FIELDS & record.keys(), sorted(PROTECTION_FIELDS & record.keys()))
            with self.assertRaisesRegex(ValueError, "not protection evidence"):
                protection_claim(record)
            code, failure = emit(root, "evidence", "general-observed", {**packet, "protection": state("none", False)})
            self.assertEqual((code, failure["error_type"]), (1, "TypeError"))

    def test_W28_edited_protection_record_is_refused(self):
        """A record whose claim tuple was edited after its producer generated it does not qualify."""
        record = json.loads(json.dumps(protection_evidence(**SHARED, protection=state("none", False),
                                                           oracle="caller prose")))
        self.assertEqual(protection_claim(record), ("unclaimed", "none"))
        for edit in ({"node_loss_durability": "claimed"}, {"oracle": "caller prose"},
                     {"limitations": ["Every acknowledged commit survives node loss"]},
                     {"property": "No acknowledged commit is lost when the primary node is lost (D4 §24 R-10)"}):
            with self.subTest(edit=sorted(edit)):
                with self.assertRaisesRegex(ValueError, "does not match its observed inputs"):
                    protection_claim({**record, **edit})


if __name__ == "__main__":
    unittest.main()
