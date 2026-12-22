"""Fast checks for the published aggregates, no downloads required."""
import csv
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'reports'

def read(name):
    with (ROOT / f'{name}.csv').open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def result(number):
    return read(f'sql_results/{number:02}')

class ReportChecks(unittest.TestCase):
    def test_totals(self):
        self.assertEqual(len(list((ROOT/'sql_results').glob('*.csv'))),45)
        self.assertEqual(sum(int(x['n']) for x in result(11)),3159157)
        self.assertEqual(sum(int(x['cop']) for x in result(12)),12544849568700)
        self.assertEqual(sum(int(x['customers']) for x in read('segments')),48723)
        self.assertEqual(sum(int(x['volume']) for x in read('segments')),12544849568700)
        self.assertEqual(int(result(4)[0]['mismatches']),0)

    def test_retention(self):
        self.assertEqual(len(result(31)),11)
        for m,r in zip(result(11),result(31)):
            self.assertEqual(m['active_customers'],r['n'])
            self.assertAlmostEqual(int(r['returned'])/int(r['n']),float(r['retention']))
        self.assertEqual(int(result(32)[0]['absent_nov']),7199)

    def test_validation(self):
        runs=read('validation')
        self.assertEqual(len(runs),24)
        for i in range(0,24,3):
            flag,rest,peers=runs[i:i+3]
            self.assertLessEqual(int(flag['returned'])+int(rest['returned']),int(result(11)[3+i//3]['active_customers']))
            for row in (flag,rest,peers):
                self.assertAlmostEqual(float(row['rate']),int(row['returned'])/int(row['eligible']))
        self.assertEqual(int(runs[-3]['returned']),2705)

if __name__=='__main__':
    unittest.main()

