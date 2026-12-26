# Standard Library
from datetime import date, datetime
from typing import Any, List, Optional, Tuple

# Third Party Library
from pydantic import field_validator

# First Party Library
from lib.datetime import date_to_datetime
from schema.config import VSBaseModel
from schema.optimize_config_legacy import (
    parse_candidate_constraint,
    parse_entry_cohort_constraint,
)


class OptimizeConfigByCandidate(VSBaseModel):
    """候補日ごとの最適化設定

    - candidate: 候補日
    - group: グループ名
    - tasks: タスク
        - (文字列, 人数) のリスト
    - irregular_member_count_constraint: 変則メンバー数制約
        - 人数制約: 正の整数値
    """

    candidate: date
    group: Optional[str]
    tasks: List[Tuple[str, int]]
    irregular_member_count_constraint: Optional[int]


class OptimizeConfig(VSBaseModel):
    """最適化設定

    - entry_cohort_constraint: 入会期制約
        - List[Tuple[入会期, 比較演算子, 人数]]
        - 比較演算子 (==, <=, >=) + 正の整数値
        - 例: [[[8,9], "==", 3], [[10], >=, 2]] は、8、9 期合わせて 3 人、10 期 2 人以上を表す
    - driver_level_constraint: 運転レベル制約
        - 車一台あたりのメンバーの運転レベル (0-3) の総和がこの値以上であることを表す
        - 車の台数は メンバー数 / 7 を切り上げた値で計算される
    - basic_member_count_constraint: 基本メンバー数制約
        - 正の整数値
    - gender_consideration: 性別考慮
        - 入会期のリスト
        - このリストに含まれる入会期のメンバーが他の同性メンバーが含まれることを要請する
        - 例えば、[10] のとき、10 期の女性が1人、あとは男性、のような状況が排除される
    - candidate_constraints: 候補日ごとの最適化設定
    """

    chouseisan_id: str
    entry_cohort_constraint: List[Tuple[List[int], str, int]]
    driver_level_constraint: int
    basic_member_count_constraint: int
    gender_consideration: List[int]
    candidate_constraints: List[OptimizeConfigByCandidate]

    @property
    def candidate_list(self) -> List[date]:
        return [c.candidate for c in self.candidate_constraints]

    def to_dto(self) -> "OptimizeConfigDto":
        return OptimizeConfigDto(
            candidate_constraints=[
                CandidateConstraintDto(
                    candidate=date_to_datetime(c.candidate),
                    group=c.group,
                    tasks=[TaskDto(name=name, count=count) for name, count in c.tasks],
                    irregular_member_count_constraint=c.irregular_member_count_constraint,
                )
                for c in self.candidate_constraints
            ],
            entry_cohort_constraint=[
                EntryCohortConstraintDto(
                    cohorts=cohorts, operator=operator, count=count
                )
                for cohorts, operator, count in self.entry_cohort_constraint
            ],
            **self.model_dump(
                exclude={"candidate_constraints", "entry_cohort_constraint"}
            ),
        )


class TaskDto(VSBaseModel):
    name: str
    count: int


class CandidateConstraintDto(VSBaseModel):
    candidate: datetime
    group: Optional[str]
    tasks: List[TaskDto]
    irregular_member_count_constraint: Optional[int]


class EntryCohortConstraintDto(VSBaseModel):
    cohorts: List[int]
    operator: str
    count: int


class OptimizeConfigDto(VSBaseModel):
    """Firestore に保存するための最適化設定

    - date -> datetime
    - Firestore は配列の直下に配列を保存できないため、タプルは名前付きの項目にする
    - 以前の形式 (文字列) で保存された条件も読み込める
    """

    chouseisan_id: str
    entry_cohort_constraint: List[EntryCohortConstraintDto]
    driver_level_constraint: int
    basic_member_count_constraint: int
    gender_consideration: List[int]
    candidate_constraints: List[CandidateConstraintDto]

    @field_validator("candidate_constraints", mode="before")
    @classmethod
    def _read_legacy_candidates(cls, value: List[Any]) -> List[Any]:
        return [parse_candidate_constraint(v) if isinstance(v, str) else v for v in value]

    @field_validator("entry_cohort_constraint", mode="before")
    @classmethod
    def _read_legacy_entry_cohorts(cls, value: List[Any]) -> List[Any]:
        return [
            parse_entry_cohort_constraint(v) if isinstance(v, str) else v for v in value
        ]

    def to_model(self) -> OptimizeConfig:
        return OptimizeConfig(
            candidate_constraints=[
                OptimizeConfigByCandidate(
                    candidate=c.candidate.date(),
                    group=c.group,
                    tasks=[(task.name, task.count) for task in c.tasks],
                    irregular_member_count_constraint=c.irregular_member_count_constraint,
                )
                for c in self.candidate_constraints
            ],
            entry_cohort_constraint=[
                (e.cohorts, e.operator, e.count) for e in self.entry_cohort_constraint
            ],
            **self.model_dump(
                exclude={"candidate_constraints", "entry_cohort_constraint"}
            ),
        )
