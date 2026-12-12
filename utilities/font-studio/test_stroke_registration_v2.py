import unittest
import numpy as np
import cv2
from stroke_registration_v2 import observations, summarize, local_field

def mask(*segments):
    a=np.zeros((160,160),np.uint8)
    for start,end in segments:
        cv2.line(a,start,end,1,1)
    return a.astype(bool)

class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.lines=[np.array([[50.,80.],[90.,80.]])]
        self.base=mask(((50,80),(90,80)))
    def test_empty_skeleton(self):
        self.assertEqual(observations(self.lines,self.base,mask()),{})
        self.assertEqual(observations(self.lines,mask(),self.base),{})
    def test_collapsed_fragment(self):
        self.assertEqual(observations(self.lines,self.base,mask(((62,80),(78,80)))),{})
    def test_shift(self):
        result=observations(self.lines,self.base,mask(((50,83),(90,83))))
        self.assertIn('horizontal',result)
        self.assertTrue(np.allclose(result['horizontal'][0],0))
    def test_slant(self):
        result=observations(self.lines,self.base,mask(((50,77),(90,83))))
        self.assertIn('horizontal',result)
        self.assertGreater(np.ptp(result['horizontal'][0][:,1]),3)
        profile=summarize([result]*3)
        field=local_field(self.lines,profile)
        self.assertEqual(field.shape,(160,160,2))
        self.assertTrue(np.isfinite(field).all())
    def test_reversed_diagonal(self):
        lines=[np.array([[50.,50.],[90.,90.]])]
        b=mask(((50,50),(90,90)))
        self.assertIn('right-fall',observations(lines,b,b))
    def test_corner(self):
        lines=[np.array([[40.,40.],[80.,40.],[80.,80.]])]
        b=mask(((40,40),(80,40)),((80,40),(80,80)))
        self.assertIn('turn',observations(lines,b,b))
    def test_short_dot(self):
        lines=[np.array([[50.,50.],[59.,59.]])]
        b=mask(((50,50),(59,59)))
        self.assertIn('dot',observations(lines,b,b))

if __name__=='__main__': unittest.main()
