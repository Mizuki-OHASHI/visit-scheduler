# Standard Library
from datetime import date
from typing import List

# First Party Library
from schema.optimize_config import OptimizeConfig, OptimizeConfigByCandidate


def reconcile_candidates(
    config: OptimizeConfig, candidates: List[date]
) -> OptimizeConfig:
    """最適化設定の候補日を、調整さんと同期した最新の候補日に揃える

    設定の保存後に調整さんの候補日が変わった場合に対応する

    - 残っている候補日: 設定を引き継ぐ (年だけが訂正された場合も月日で引き継ぐ)
    - 増えた候補日: 未設定 (グループなし = 最適化の対象外) として追加する
    - なくなった候補日: 設定から除く
    """

    if config.candidate_list == candidates:
        return config

    by_month_day = {
        (c.candidate.month, c.candidate.day): c for c in config.candidate_constraints
    }

    constraints = []
    for candidate in candidates:
        current = by_month_day.get((candidate.month, candidate.day))
        if current is None:
            current = OptimizeConfigByCandidate(
                candidate=candidate,
                group=None,
                tasks=[],
                irregular_member_count_constraint=None,
            )
        constraints.append(current.model_copy(update={"candidate": candidate}))

    # キャッシュされている元の設定は変更しない
    return config.model_copy(update={"candidate_constraints": constraints})
