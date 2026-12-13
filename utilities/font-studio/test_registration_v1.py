import unittest
import numpy as np
import stroke_registration as v1
from test_stroke_registration_v2 import mask

class LegacyRegistration(unittest.TestCase):
    def setUp(self):
        self.lines=[np.array([[50.,80.],[90.,80.]])]
        self.base=mask(((50,80),(90,80)))
    def test_empty(self):
        self.assertEqual(v1.observations(self.lines,self.base,mask()),{})
        self.assertEqual(v1.observations(self.lines,mask(),self.base),{})
    def test_fragment(self):
        self.assertEqual(v1.observations(self.lines,self.base,mask(((62,80),(78,80)))),{})
    def test_valid(self):
        r=v1.observations(self.lines,self.base,mask(((50,77),(90,83))))
        self.assertIn('0s',r)
        self.assertGreater(np.ptp(r['0s'][0][:,1]),3)

if __name__=='__main__': unittest.main()
