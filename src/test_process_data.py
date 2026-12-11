import csv, json, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class SurveyTests(unittest.TestCase):
    def test_balanced_sample(self):
        with (ROOT/'data/processed/balanced_45.csv').open() as f: rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),45)
        for group,expected in [('18-30',56),('31-50',50),('51+',44)]:
            r=[int(x['trust']) for x in rows if x['age']==group];self.assertEqual(len(r),15);self.assertEqual(sum(r),expected)
    def test_reported_inference(self):
        d=json.loads((ROOT/'results/survey_analysis.json').read_text())
        self.assertAlmostEqual(d['balanced_tests']['trust']['p'],.2666229758697147,places=7)
        self.assertAlmostEqual(d['adjusted_prior_use']['balanced']['predictors']['prior_use']['odds_ratio'],1.6839668894310837,places=4)
if __name__=='__main__': unittest.main()
