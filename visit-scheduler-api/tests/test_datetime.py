# Standard Library
import unittest
from datetime import date

# First Party Library
from lib.datetime import parse_date
from lib.visit_user import align_to_candidates
from schema.user import VisitUserSchedule


class ParseDateTest(unittest.TestCase):
    def test_formats(self):
        ref = date(2026, 3, 1)
        for text in ["3/5", "3/5(木)", "3/5（木）", "3／5", "2026/3/5", "3/5(木) "]:
            self.assertEqual(parse_date(text, ref), date(2026, 3, 5), text)

    def test_year_rollover(self):
        self.assertEqual(parse_date("1/10(日)", date(2026, 12, 26)), date(2027, 1, 10))
        self.assertEqual(parse_date("12/27", date(2026, 12, 26)), date(2026, 12, 27))
        self.assertEqual(parse_date("12/27", date(2027, 1, 4)), date(2026, 12, 27))

    def test_past_only(self):
        ref = date(2026, 12, 26)
        self.assertEqual(parse_date("3/5", ref, past_only=True), date(2026, 3, 5))
        self.assertEqual(parse_date("12/26", ref, past_only=True), ref)
        self.assertEqual(parse_date("12/27", ref, past_only=True), date(2025, 12, 27))

    def test_leap_day(self):
        self.assertEqual(parse_date("2/29", date(2027, 1, 10)), date(2028, 2, 29))

    def test_invalid(self):
        for text in ["", "13/1", "2/30", "5", "2026/2/29", "未定"]:
            with self.assertRaises(ValueError, msg=text):
                parse_date(text, date(2026, 1, 1))


class AlignToCandidatesTest(unittest.TestCase):
    def dates(self, candidates, parsed):
        schedule = {
            "青木": [VisitUserSchedule(candidate=d, status="preferred") for d in parsed]
        }
        aligned = align_to_candidates(candidates, schedule)
        return [s.candidate for s in aligned["青木"]]

    def test_old_schedule_keeps_its_year(self):
        saved = [date(2026, 11, 7), date(2027, 1, 9)]
        self.assertEqual(
            self.dates(saved, [date(2027, 11, 7), date(2028, 1, 9)]), saved
        )

    def test_schedule_saved_with_wrong_year(self):
        """修正前に登録され、1 月だけ誤った年で保存されている日程でも回答と対応が付く"""
        saved = [date(2026, 12, 27), date(2026, 1, 10)]
        self.assertEqual(
            self.dates(saved, [date(2026, 12, 27), date(2027, 1, 10)]), saved
        )

    def test_date_not_in_candidates_is_kept(self):
        self.assertEqual(
            self.dates([date(2026, 11, 7)], [date(2026, 11, 8)]), [date(2026, 11, 8)]
        )


if __name__ == "__main__":
    unittest.main()
