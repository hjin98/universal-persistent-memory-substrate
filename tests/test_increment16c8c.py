"""Increment 16c-8c without a database: W-28's protection binding in the evidence record producer
(evidence 1.79 W-28, §7; D4 §24 R-10). The emitted record on a real one-node instance is tested in
``test_increment16c8c_db.NodeLossEvidence``."""
from __future__ import annotations

import unittest

from tools.study.records import evidence

FIELDS = {"subject": "fixture", "property": "protection row", "oracle": "fixture", "result": "pass",
          "limitations": [], "build_hashes": {}, "profile_revision": "p", "configuration_revision": "c",
          "fixture_seeds": [], "mutants": {"m": "killed"}, "executed": True, "failpoint_fired": None}


def state(row, synchronized):
    return {"would_lose": {"row": row}, "replica_synchronized": synchronized}


class NodeLossClaim(unittest.TestCase):
    def test_W28_claim_follows_the_protection_state_and_refuses_an_inconsistent_one(self):
        record = evidence(**FIELDS)
        self.assertEqual((record["protection_row"], record["node_loss_durability"]), (None, "not_observed"))
        self.assertIn("not claimed", record["node_loss_statement"])
        bound = {key: value for key, value in FIELDS.items() if key not in {"subject", "property"}}
        for row in ("none", "declared_only", "verified_off_machine"):
            with self.subTest(row=row):
                record = evidence(**bound, protection=state(row, False))
                self.assertEqual((record["protection_row"], record["node_loss_durability"]), (row, "unclaimed"))
        replica = evidence(**bound, protection=state("replica", True))
        self.assertEqual((replica["protection_row"], replica["node_loss_durability"]), ("replica", "claimed"))
        for inconsistent in (state("replica", False), state("none", True), state("other", False)):
            with self.subTest(inconsistent=inconsistent):
                with self.assertRaisesRegex(ValueError, "inconsistent protection"):
                    evidence(**bound, protection=inconsistent)

    def test_W28_failed_or_gapped_case_with_a_replica_leaves_node_loss_unclaimed(self):
        bound = {key: value for key, value in FIELDS.items() if key not in {"subject", "property"}}
        for change, result in (({"result": "fail"}, "fail"), ({"mutants": {"m": "survived"}}, "gap"),
                               ({"executed": False}, "gap")):
            with self.subTest(change=change):
                record = evidence(**{**bound, **change}, protection=state("replica", True))
                self.assertEqual((record["result"], record["node_loss_durability"]), (result, "unclaimed"))
                self.assertIn(f"result is {result}", record["node_loss_statement"])

    def test_W28_free_text_naming_node_loss_is_not_refused_by_wording(self):
        # Without an observed state, the record's own text is not policed by a word list; the claim is not_observed.
        record = evidence(**{**FIELDS, "oracle": "node-failure drill",
                             "limitations": ["Node-loss durability is not claimed"]})
        self.assertEqual((record["oracle"], record["node_loss_durability"]), ("node-failure drill", "not_observed"))
        with self.assertRaisesRegex(ValueError, "names its subject and property"):
            evidence(**{key: value for key, value in FIELDS.items() if key != "property"})


if __name__ == "__main__":
    unittest.main()
