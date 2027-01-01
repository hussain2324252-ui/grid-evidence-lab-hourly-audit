"""Regression tests. Run python3 -B test_daily.py in this folder."""
import io
import unittest
from daily import COLUMNS, SAMPLE, SAMPLE_URL, evaluate, report

def synthetic(peak=3):
    return [(h, '130' if h == 23 else '100', '120' if h == peak else '95') for h in range(24)]

class DailyTests(unittest.TestCase):
    def test_example(self):
        with SAMPLE.open(encoding='utf-8-sig',newline='') as f:
            s = report(f, SAMPLE_URL)
        self.assertIn('| AECI | 2026-12-30 | 15 | 3,470 | -30 | +59 | +59 | Caught in ±1 |',s)
        self.assertIn('| CISO | 2026-12-31 | 02 | 28,997 | -194 | -194 | +553 | Outside ±1 |',s)
        self.assertIn('| AECI | 2026-12-31 | 15 | 3,182 | -56 | 0 | 0 | No strict reversal |',s)
        self.assertEqual(s.count('Hold'),1)
        self.assertIn('| DUK | 2026-12-30 | — | — | — | — | — | Hold · 23/24 hours |',s)
        self.assertIn(SAMPLE_URL,s)
    def test_order_and_edges(self):
        self.assertEqual(evaluate(synthetic(0)[::-1]),(0,120,-20,-20,10,'Outside ±1'))
        self.assertEqual(evaluate(synthetic(22)),(22,120,-20,10,10,'Caught in ±1'))
        self.assertEqual(evaluate(synthetic(23)),(23,120,10,10,10,'No strict reversal'))
    def test_bad_rows(self):
        for row in [(1,'0','95'),(1,'-30','95'),(1,'NaN','95'),(1,'100',''),(1,'100','|bad|')]:
            data = synthetic()
            data[1] = row
            self.assertEqual(evaluate(data),'Hold · invalid MW')
        for row in [(1,'130','95'),(1,'100','120')]:
            data = synthetic()
            data[1] = row
            self.assertEqual(evaluate(data),'Hold · tied peak')
        self.assertEqual(evaluate(synthetic()[:-1]),'Hold · 23/24 hours')
        self.assertEqual(evaluate(synthetic()[:-1]+[synthetic()[0]]),'Hold · duplicate hour')
    def test_limits(self):
        csv = ','.join(COLUMNS)+'\n'
        s = report(io.StringIO(csv+'|bad|,2026-12-31T23,90,90\n'+''.join(
            f'PJM,2026-12-{day}T00,90,80\n' for day in [26,27,28,29])))
        self.assertEqual(s.count('Hold'),12)
        self.assertNotIn('|bad|',s)
        self.assertNotIn('2026-12-27',s)
        self.assertIn('2026-12-28',s)
        with self.assertRaises(ValueError):
            report(io.StringIO(csv),SAMPLE_URL+'\nmalformed')
        with self.assertRaises(ValueError):
            report(io.StringIO(csv+'PJM,2026-12-30T24,100,100\n'))

if __name__ == '__main__':
    unittest.main()
