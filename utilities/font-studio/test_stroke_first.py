import unittest
import cv2
import numpy as np
from stroke_first import extract, describe


def fixture(offset=(0,0)):
    a=np.zeros((190,190),np.uint8); dx,dy=offset
    for p,q in [((20,20),(70,20)),((100,20),(100,70)),((20,90),(60,130)),((100,130),(140,90))]:
        cv2.line(a,(p[0]+dx,p[1]+dy),(q[0]+dx,q[1]+dy),1,5)
    return a.astype(bool)


class StrokeFirstTests(unittest.TestCase):
    def test_unlabelled_four_directions_and_immutable(self):
        a=fixture();before=a.copy();r=extract(a)
        self.assertEqual(r['accepted'],4)
        self.assertEqual(set(p['direction'] for p in r['paths']),{'horizontal','vertical','up_diagonal','down_diagonal'})
        np.testing.assert_array_equal(a,before)
    def test_translation_invariance(self):
        a,b=extract(fixture())['paths'],extract(fixture((5,7)))['paths']
        self.assertEqual(len(a),len(b))
        for p,q in zip(a,b):
            self.assertEqual(p['direction'],q['direction'])
            np.testing.assert_allclose(p['width_profile'],q['width_profile'])
    def test_crossings_rejected(self):
        a=np.zeros((100,100),np.uint8)
        cv2.line(a,(15,50),(85,50),1,5);cv2.line(a,(50,15),(50,85),1,5)
        self.assertEqual(extract(a)['accepted'],0)
    def test_closed_loop_rejected(self):
        a=np.zeros((100,100),np.uint8);cv2.circle(a,(50,50),25,1,5)
        self.assertEqual(extract(a)['accepted'],0)
    def test_noise_and_edge_rules_rejected(self):
        a=fixture();a[0:170,2:4]=True;a[160,160]=True
        r=extract(a);self.assertEqual(r['accepted'],4);self.assertGreaterEqual(sum(r['rejected'].values()),2)
    def test_blank_and_budget(self):
        self.assertEqual(extract(np.zeros((50,50),bool))['accepted'],0)
        self.assertEqual(extract(fixture(),2)['accepted'],2)
    def test_support_threshold(self):
        r=extract(fixture())['paths'];self.assertEqual(describe(r),{})
        self.assertEqual(describe(r*3)['horizontal']['support'],3)

if __name__=='__main__':unittest.main()
