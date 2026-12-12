import unittest
import cv2
import numpy as np
from topology_guard import signature,guarded_apply

class TopologyTest(unittest.TestCase):
    def test_hole_and_component_detection(self):
        a=np.zeros((160,160),np.uint8)
        cv2.rectangle(a,(30,30),(100,100),1,5)
        cv2.circle(a,(130,130),5,1,-1)
        self.assertEqual(signature(a),(2,1))
        cv2.rectangle(a,(30,30),(100,100),1,-1)
        self.assertEqual(signature(a),(2,0))
    def test_conservative_transfer(self):
        a=np.zeros((160,160),np.uint8)
        cv2.rectangle(a,(45,45),(72,72),1,9)
        cv2.line(a,(88,45),(88,72),1,9)
        p={'global_ratio':2.4,'ratios':[[2.4,2.4]]*4}
        out,s=guarded_apply(a>0,{'shear':0.},p)
        self.assertEqual(signature(out),signature(a))
        self.assertLess(s,1.)
        self.assertTrue(out.any())
    def test_neutral_profile(self):
        a=np.zeros((160,160),np.uint8);cv2.line(a,(20,80),(140,80),1,7)
        p={'global_ratio':1.,'ratios':[[1.,1.]]*4}
        out,s=guarded_apply(a>0,{'shear':0.},p)
        self.assertEqual(s,1.); self.assertEqual(signature(out),signature(a))
if __name__=='__main__':unittest.main()
