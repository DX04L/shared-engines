import unittest
import cv2
import numpy as np
from stroke_style import fit,apply,features

class StrokeStyleTest(unittest.TestCase):
    def test_four_directions_and_endpoints(self):
        def sample(h,v):
            b=np.zeros((160,160),np.uint8)
            cv2.line(b,(20,35),(140,35),1,h);cv2.line(b,(40,65),(40,140),1,v)
            return b.astype(bool)
        base=sample(7,7); target=sample(13,3)
        p=fit([target],[base]); self.assertGreater(p['ratios'][0][0],p['ratios'][2][0]); self.assertGreater(p['support_pixels'][0][1],0)
        out=apply(base,p); self.assertGreater(out[:,80].sum(),base[:,80].sum());self.assertLess(out[100,:].sum(),base[100,:].sum())
    def test_sparse_profile(self):
        b=np.zeros((80,80),np.uint8);cv2.line(b,(10,10),(70,70),1,7);b=b.astype(bool)
        p=fit([b],[b]);self.assertTrue(np.isfinite(p['ratios']).all());self.assertTrue(apply(b,p).any());self.assertEqual(len(p['ratios']),4)
    def test_bad_inputs(self):
        with self.assertRaises(ValueError):fit([],[])
if __name__=='__main__':unittest.main()
