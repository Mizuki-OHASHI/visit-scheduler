# Standard Library
import unittest
from datetime import date

# First Party Library
from lib.optimize_config import reconcile_candidates
from schema.optimize_config import OptimizeConfig, OptimizeConfigByCandidate


def new_config(settings) -> OptimizeConfig:
    return OptimizeConfig(
        chouseisan_id="0" * 32,
        entry_cohort_constraint=[],
        driver_level_constraint=3,
        basic_member_count_constraint=7,
        gender_consideration=[],
        candidate_constraints=[
            OptimizeConfigByCandidate(
                candidate=candidate,
                group=group,
                tasks=[("野菜", 1)],
                irregular_member_count_constraint=None,
            )
            for candidate, group in settings
        ],
    )


class ReconcileCandidatesTest(unittest.TestCase):
    def groups(self, config):
        return [(c.candidate, c.group) for c in config.candidate_constraints]

    def test_unchanged(self):
        config = new_config([(date(2026, 11, 7), "A")])
        self.assertIs(reconcile_candidates(config, [date(2026, 11, 7)]), config)

    def test_added_and_removed(self):
        config = new_config([(date(2026, 11, 7), "A"), (date(2026, 11, 8), "A")])
        result = reconcile_candidates(config, [date(2026, 11, 8), date(2026, 11, 14)])
        self.assertEqual(
            self.groups(result), [(date(2026, 11, 8), "A"), (date(2026, 11, 14), None)]
        )
        self.assertEqual(result.candidate_constraints[1].tasks, [])
        # 元の設定 (キャッシュ) は変わらない
        self.assertEqual(
            self.groups(config), [(date(2026, 11, 7), "A"), (date(2026, 11, 8), "A")]
        )

    def test_corrected_year_keeps_settings(self):
        config = new_config([(date(2026, 1, 10), "B")])
        result = reconcile_candidates(config, [date(2027, 1, 10)])
        self.assertEqual(self.groups(result), [(date(2027, 1, 10), "B")])


if __name__ == "__main__":
    unittest.main()
