import unittest
import cv2
import numpy as np
from stroke_body import extract_bodies,body_profile,transfer

def crosses(thickness=5,scale=1):
    a=np.zeros((400*scale,400*scale),np.uint8)
    for y in (60,180,300):
        for x in (60,180,300):
            cv2.line(a,((x-35)*scale,y*scale),((x+35)*scale,y*scale),1,thickness*scale)
            cv2.line(a,(x*scale,(y-35)*scale),(x*scale,(y+35)*scale),1,thickness*scale)
    return a.astype(bool)

class BodyTests(unittest.TestCase):
    def test_connected_evidence_and_immutable(self):
        a=crosses();before=a.copy();r=extract_bodies(a)
        self.assertEqual(r['accepted'],9)
        for row in r['rows']: self.assertEqual(set(row['directions']),{'horizontal','vertical'})
        np.testing.assert_array_equal(a,before)
    def test_uncalibrated_and_dedupe(self):
        a=crosses();p=body_profile([(a,None),(a.copy(),160)])
        self.assertEqual(p['sources'],1);self.assertEqual(p['accepted'],9);self.assertEqual(p['widths'],{})
        self.assertEqual(p['counts']['horizontal'],9)
    def test_width_transfer(self):
        a=body_profile([(crosses(5),160)]);b=body_profile([(crosses(9),160)])
        r=transfer(b,a);self.assertGreater(r['ratios'][0][0],1.2);self.assertGreater(r['ratios'][2][0],1.2)
        self.assertEqual(r['ratios'][1],[1.,1.]);self.assertTrue(all(x[1]==1 for x in r['ratios']))
    def test_scale(self):
        a=body_profile([(crosses(),160)]);b=body_profile([(np.repeat(np.repeat(crosses(),2,0),2,1),320)])
        self.assertAlmostEqual(transfer(b,a)['ratios'][0][0],1.,delta=.25)
    def test_edge_and_noise(self):
        a=np.zeros((200,200),bool);a[0:190,4:7]=True;a[100,100]=True
        self.assertEqual(extract_bodies(a)['accepted'],0)
    def test_threshold(self):
        self.assertEqual(body_profile([(crosses(),160)],minimum=10)['widths'],{})
        with self.assertRaises(ValueError):body_profile([(crosses(),0)])

if __name__=='__main__':unittest.main()
