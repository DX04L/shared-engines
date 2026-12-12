import unittest
import numpy as np
from input_quality import group_by_count,check_ocr

class InputQualityTest(unittest.TestCase):
    def test_groups_disconnected_strokes(self):
        a=np.zeros((80,220),bool)
        for start in (12,82,152):
            a[10:70,start:start+5]=True
            a[10:70,start+12:start+17]=True
        self.assertEqual(len(group_by_count(a,3)),3)
        self.assertIsNone(group_by_count(a,4))
    def test_reject_low_ocr_confidence(self):
        with self.assertRaisesRegex(ValueError,'水木林'):
            check_ocr({'text':['水','木林'],'conf':[23,83]})
        self.assertEqual(check_ocr({'text':['永','木林'],'conf':[91,83]}),('永木林',83.))
    def test_no_guess_when_touching(self):
        a=np.ones((40,80),bool)
        self.assertIsNone(group_by_count(a,2))
if __name__=='__main__':unittest.main()
