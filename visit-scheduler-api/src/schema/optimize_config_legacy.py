"""以前の保存形式 (独自の文字列) の読み込み

新しく保存するときは使わない。以前の形式の条件は、保存し直すと新しい形式になる。
"""

# Standard Library
import re
from datetime import datetime
from typing import Any, Dict, List

TASK_PATTERN = re.compile(r"(.+?):(\d+)(?:,|$)")
ENTRY_COHORT_PATTERN = re.compile(r"(\d+(?:,\d+)*)([<=>]=)(\d+)")


def parse_candidate_constraint(text: str) -> Dict[str, Any]:
    """候補日ごとの設定を読み込む

    形式: "候補日;グループ;タスク:人数,タスク:人数;変則メンバー数" (値がない場合は "null")

    入力例: "2024-09-01;A;野菜:1,米:10;5", "2024-09-01;null;;null"
    """

    try:
        candidate, rest = text.split(";", 1)
        middle, member_count = rest.rsplit(";", 1)
        group, tasks = _split_group_and_tasks(middle)
        return {
            "candidate": datetime.strptime(candidate, "%Y-%m-%d"),
            "group": None if group == "null" else group,
            "tasks": tasks,
            "irregular_member_count_constraint": (
                None if member_count == "null" else int(member_count)
            ),
        }
    except ValueError as e:
        raise ValueError(f"invalid format: {text}") from e


def _split_group_and_tasks(text: str) -> tuple[str, List[Dict[str, Any]]]:
    """グループとタスクに分ける

    区切り文字が複数ある場合、どちらの名前に含まれるかは区別できないため、
    グループ名に含まれるものとみなす
    """

    positions = [i for i, c in enumerate(text) if c == ";"]
    for i in reversed(positions):
        tasks = _parse_tasks(text[i + 1 :])
        if tasks is not None:
            return text[:i], tasks
    raise ValueError("tasks not found")


def _parse_tasks(text: str) -> List[Dict[str, Any]] | None:
    matches = list(TASK_PATTERN.finditer(text))
    if "".join(m.group(0) for m in matches) != text or text.endswith(","):
        return None
    return [{"name": m.group(1), "count": int(m.group(2))} for m in matches]


def parse_entry_cohort_constraint(text: str) -> Dict[str, Any]:
    """入会期制約を読み込む (入力例: "8,9==3", "10>=2")"""

    match = ENTRY_COHORT_PATTERN.fullmatch(text)
    if match is None:
        raise ValueError(f"invalid format: {text}")
    cohorts, operator, count = match.groups()
    return {
        "cohorts": [int(c) for c in cohorts.split(",")],
        "operator": operator,
        "count": int(count),
    }
