import unittest
import cv2
import numpy as np
from shape_style import fit,warp

class ShapeTest(unittest.TestCase):
    def test_shear_and_identity(self):
        base=[]
        for x in (50,75,100):
            a=np.zeros((160,160),np.uint8);cv2.line(a,(x,25),(x,135),1,5);cv2.line(a,(x-22,55),(x+22,55),1,5);base.append(a>0)
        p=fit([warp(a,.16) for a in base],base)
        self.assertTrue(p['accepted']);self.assertAlmostEqual(p['shear'],.16,delta=.04)
        self.assertLess(p['fit_error'],p['baseline_error']);self.assertEqual(fit(base,base)['shear'],0.)
        self.assertEqual(fit([warp(base[0],.16)],[base[0]])['shear'],0.)
if __name__=='__main__':unittest.main()
