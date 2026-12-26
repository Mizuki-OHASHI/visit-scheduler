# Standard Library
from datetime import date, datetime, timedelta, timezone
from typing import Optional

JST = timezone(timedelta(hours=9))


def today_jst() -> date:
    """日本時間の今日 (サーバーのタイムゾーンに依存しない)"""
    return datetime.now(JST).date()


def parse_date(
    date_str: str, reference: Optional[date] = None, past_only: bool = False
) -> date:
    """文字列から日付をパースする

    入力例: "2024/5/6", "3/5", "3/5(金)", "3/5（金）", "3／5", ...

    年が書かれていない場合は `reference` (既定は今日) に最も近い年を補う。
    例えば 12 月に見た "1/10" は翌年、1 月に見た "12/27" は前年とみなす。

    params:
        `past_only`: 直近の訪問日のように未来になり得ない日付の場合に指定する。
            `reference` 以前で最も近い年を補う
    """

    normalized = date_str.replace("（", "(").replace("）", ")").replace("／", "/")
    normalized = normalized.split("(")[0]

    try:
        parts = [int(v) for v in normalized.split("/")]
        if len(parts) == 3:
            return date(*parts)
        if len(parts) != 2:
            raise ValueError("expected M/D or Y/M/D")
        month, day = parts
        return _complete_year(month, day, reference or today_jst(), past_only)
    except ValueError as e:
        raise ValueError(f"invalid date format: {date_str}") from e


def _complete_year(month: int, day: int, reference: date, past_only: bool) -> date:
    candidates = []
    # うるう日 (2/29) は 4 年 (世紀の境目では 8 年) 離れることがある
    for year in range(reference.year - 8, reference.year + 9):
        try:
            candidate = date(year, month, day)
        except ValueError:
            continue
        if not past_only or candidate <= reference:
            candidates.append(candidate)

    if len(candidates) == 0:
        raise ValueError(f"no such date: {month}/{day}")
    return min(candidates, key=lambda c: abs((c - reference).days))


def date_to_datetime(date: date) -> datetime:
    return datetime(date.year, date.month, date.day)
