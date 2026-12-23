import unittest
from datetime import timezone
from unittest.mock import MagicMock

from src.dashboard import (
    NIL_VOTE_HASH,
    ConsensusDashboard,
    accumulate_vote_power_by_hash,
)


class AccumulateVotePowerByHashTests(unittest.TestCase):
    def setUp(self):
        self.validators = [
            {"hex": "AAAAAAAAAAAA1111", "vp": 45.0},
            {"hex": "BBBBBBBBBBBB2222", "vp": 23.0},
            {"hex": "CCCCCCCCCCCC3333", "vp": 12.0},
            {"hex": "DDDDDDDDDDDD4444", "vp": 20.0},
        ]

    def test_accumulates_split_hashes(self):
        votes = {
            "AAAAAAAAAAAA": "HASHAAAAAAA1",
            "BBBBBBBBBBBB": "HASHBBBBBBB2",
            "CCCCCCCCCCCC": "HASHAAAAAAA1",
        }
        ranked, missing = accumulate_vote_power_by_hash(self.validators, votes)

        self.assertEqual(
            ranked,
            [("HASHAAAAAAA1", 57.0), ("HASHBBBBBBB2", 23.0)],
        )
        self.assertEqual(missing, 20.0)

    def test_nil_votes_are_grouped_separately(self):
        votes = {
            "AAAAAAAAAAAA": "HASHAAAAAAA1",
            "BBBBBBBBBBBB": NIL_VOTE_HASH,
            "CCCCCCCCCCCC": NIL_VOTE_HASH,
        }
        ranked, missing = accumulate_vote_power_by_hash(self.validators, votes)

        self.assertEqual(ranked[0], ("HASHAAAAAAA1", 45.0))
        self.assertEqual(ranked[1], (NIL_VOTE_HASH, 35.0))
        self.assertEqual(missing, 20.0)

    def test_empty_votes_count_as_missing(self):
        ranked, missing = accumulate_vote_power_by_hash(self.validators, {})
        self.assertEqual(ranked, [])
        self.assertEqual(missing, 100.0)


class FormatHashSplitTests(unittest.TestCase):
    def setUp(self):
        self.dashboard = ConsensusDashboard(
            rpc="http://localhost:26657",
            refresh_per_second=1,
            disable_emojis=True,
            refresh_validators=30,
            refresh_consensus_state=1,
            refresh_upgrade_plan=60,
            refresh_node=5,
            refresh_block_time=120,
            user_tz=timezone.utc,
            block_time_number=10,
            columns=3,
            hashes=True,
            session=MagicMock(),
            genesis=None,
        )
        self.dashboard.validators = [
            {"hex": "AAAAAAAAAAAA1111", "vp": 45.0, "moniker": "A"},
            {"hex": "BBBBBBBBBBBB2222", "vp": 23.0, "moniker": "B"},
            {"hex": "CCCCCCCCCCCC3333", "vp": 32.0, "moniker": "C"},
        ]
        self.dashboard.consensus_state = {"hash": "HASHAAAAAAA1FULL"}

    def test_format_shows_accumulated_split_percentages(self):
        votes = {
            "AAAAAAAAAAAA": "HASHAAAAAAA1",
            "BBBBBBBBBBBB": "HASHBBBBBBB2",
        }
        rendered = self.dashboard.format_hash_split(votes, "Prevote split")
        self.assertIn("HASHAAAAAAA1 45.0%", rendered)
        self.assertIn("HASHBBBBBBB2 23.0%", rendered)
        self.assertIn("missing 32.0%", rendered)


if __name__ == "__main__":
    unittest.main()
