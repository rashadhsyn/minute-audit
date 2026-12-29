import unittest
from datetime import datetime, timezone, timedelta
from minute_audit import audit, STEP

T = datetime(2026, 1, 1, 23, 55, tzinfo=timezone.utc)
S = [T + i * STEP for i in range(61)]


class TestAudit(unittest.TestCase):
    def test_clean(self):
        for width in (5, 15, 60):
            self.assertEqual(audit(reversed(S[:60]), T, S[60], width), {})

    def test_equal_row_count_masks_gap(self):
        self.assertEqual(audit(S[1:5]+[S[1]], T, S[5]),
                         {T: dict(missing=[T], duplicate=[S[1]], partial=False)})

    def test_missing_entire_window(self):
        self.assertEqual(audit(S[:5], T, S[10])[S[5]]['missing'], S[5:10])

    def test_partial(self):
        self.assertTrue(audit(S[:6], T, S[6])[S[5]]['partial'])

    def test_offset(self):
        local = T.astimezone(timezone(timedelta(hours=4)))
        self.assertEqual(audit([local], T, S[1], 1), {})

    def test_invalid_stamp(self):
        for bad in (T.replace(tzinfo=None), T.replace(second=1), S[5], T-STEP):
            with self.assertRaises(ValueError):
                audit([bad], T, S[5])

    def test_width(self):
        for width in (True, 0, -1, 1.5):
            with self.assertRaises(ValueError):
                audit([], T, S[5], width)

    def test_empty_interval(self):
        with self.assertRaises(ValueError):
            audit([], T, T)
