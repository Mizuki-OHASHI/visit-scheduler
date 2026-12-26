# Standard Library
import unittest
from datetime import date, datetime

# First Party Library
from schema.optimize_config import (
    OptimizeConfig,
    OptimizeConfigByCandidate,
    OptimizeConfigDto,
)


def candidate(group, tasks, member_count=None) -> OptimizeConfigByCandidate:
    return OptimizeConfigByCandidate(
        candidate=date(2026, 11, 7),
        group=group,
        tasks=tasks,
        irregular_member_count_constraint=member_count,
    )


def new_config(candidates, entry_cohorts=()) -> OptimizeConfig:
    return OptimizeConfig(
        chouseisan_id="0" * 32,
        entry_cohort_constraint=list(entry_cohorts),
        driver_level_constraint=3,
        basic_member_count_constraint=7,
        gender_consideration=[11],
        candidate_constraints=candidates,
    )


CASES = [
    candidate(None, []),
    candidate("A", [("野菜", 1), ("米", 2)], 5),
    candidate("A", [("野菜", 10)]),
    candidate("A", [("米:苗", 1), ("豆, 芋", 12)]),
    candidate("A;B", [("米", 1)]),
    candidate("A", [("米;苗", 3)], 0),
]


class SaveAndLoadTest(unittest.TestCase):
    def test_round_trip(self):
        config = new_config(CASES, [([8, 9], "==", 3), ([10], ">=", 12)])
        saved = config.to_dto().model_dump()
        self.assertEqual(OptimizeConfigDto.model_validate(saved).to_model(), config)

    def test_saved_data_is_accepted_by_firestore(self):
        """Firestore は、配列の直下の配列と date 型を保存できない"""

        def check(value, in_list=False):
            if isinstance(value, dict):
                for v in value.values():
                    check(v)
            elif isinstance(value, (list, tuple)):
                self.assertFalse(in_list, "nested array")
                for v in value:
                    check(v, in_list=True)
            else:
                self.assertIsInstance(
                    value, (str, int, float, bool, datetime, type(None))
                )

        check(new_config(CASES, [([8, 9], "==", 3)]).to_dto().model_dump())


class LegacyFormatTest(unittest.TestCase):
    def load(self, candidates, entry_cohorts=()):
        saved = {
            **new_config([]).to_dto().model_dump(),
            "candidate_constraints": candidates,
            "entry_cohort_constraint": list(entry_cohorts),
        }
        return OptimizeConfigDto.model_validate(saved).to_model()

    def test_readable(self):
        config = self.load(
            ["2026-11-07;null;;null", "2026-11-07;A;野菜:1,米:2;5"],
            ["8,9==3", "10>=2", "11<=10"],
        )
        self.assertEqual(config.candidate_constraints, CASES[:2])
        self.assertEqual(
            config.entry_cohort_constraint,
            [([8, 9], "==", 3), ([10], ">=", 2), ([11], "<=", 10)],
        )

    def test_previously_unreadable(self):
        """以前は読み込めなかった、10 人以上の人数や区切り文字を含む名前"""
        for text, expected in [
            ("2026-11-07;A;野菜:10;null", CASES[2]),
            ("2026-11-07;A;米:苗:1,豆, 芋:12;null", CASES[3]),
            ("2026-11-07;A;B;米:1;null", CASES[4]),
        ]:
            self.assertEqual(self.load([text]).candidate_constraints, [expected], text)

    def test_broken_text_is_rejected(self):
        for text in ["", "2026-11-07", "2026-11-07;A;野菜;null", "11/7;A;;null"]:
            with self.assertRaises(ValueError, msg=text):
                self.load([text])
        with self.assertRaises(ValueError):
            self.load([], ["8,9=3"])


if __name__ == "__main__":
    unittest.main()
