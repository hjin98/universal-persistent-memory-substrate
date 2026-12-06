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
        self.assertEqual(evidence(**FIELDS)["node_loss_durability"], "not_observed")
        for row in ("none", "declared_only", "verified_off_machine"):
            with self.subTest(row=row):
                record = evidence(**FIELDS, protection=state(row, False))
                self.assertEqual((record["protection_row"], record["node_loss_durability"]), (row, "unclaimed"))
        replica = evidence(**{**FIELDS, "property": "no acknowledged commit lost on node loss"},
                           protection=state("replica", True))
        self.assertEqual((replica["protection_row"], replica["node_loss_durability"]), ("replica", "claimed"))
        for inconsistent in (state("replica", False), state("none", True), state("other", False)):
            with self.subTest(inconsistent=inconsistent):
                with self.assertRaisesRegex(ValueError, "inconsistent protection"):
                    evidence(**FIELDS, protection=inconsistent)
        with self.assertRaisesRegex(ValueError, "node-loss durability"):
            evidence(**{**FIELDS, "oracle": "node-failure drill"})


if __name__ == "__main__":
    unittest.main()
