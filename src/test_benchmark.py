import unittest
from src.benchmark import METHODS, check_correctness
class AggregationTests(unittest.TestCase):
    def test_valid_and_invalid_records(self):
        check_correctness()
    def test_expected(self):
        for method in METHODS.values():
            self.assertEqual(method([('18-30',1),('18-30',5),('51+',2)]),{'18-30':(2,3.0),'31-50':(0,None),'51+':(1,2.0)})
    def test_empty(self):
        for method in METHODS.values():
            self.assertEqual(method([]),{g:(0,None) for g in ('18-30','31-50','51+')})
if __name__=='__main__': unittest.main()
