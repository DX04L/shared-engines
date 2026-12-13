import unittest
import cv2
import numpy as np
from unlabelled_style import profile, width_transfer


def page(thickness=5, scale=1):
    a = np.zeros((250*scale, 250*scale), np.uint8)
    for y in range(25, 225, 30):
        cv2.line(a, (30*scale,y*scale), (90*scale,y*scale), 1, thickness*scale)
    return a.astype(bool)


class ProfileTests(unittest.TestCase):
    def test_unknown_scale(self):
        p = profile([(page(),None)])
        self.assertIn('horizontal', p['shape'])
        self.assertFalse(p['width'])
        self.assertFalse(width_transfer(p,p)['transferable'])
    def test_duplicate_source(self):
        a = page(); p = profile([(a,160),(a.copy(),160)])
        self.assertEqual(p['sources'],1)
        self.assertEqual(p['duplicate_pages'],1)
        self.assertEqual(p['accepted'],7)
    def test_identity_and_missing_directions(self):
        p = profile([(page(),160)]); r = width_transfer(p,p)
        self.assertTrue(r['transferable'])
        self.assertEqual(r['ratios'], [[1.,1.]]*4)
        self.assertEqual(r['shared_strata']['vertical'],0)
    def test_weight_transfer(self):
        p = profile([(page(9),160)]); b = profile([(page(5),160)])
        r = width_transfer(p,b)
        self.assertGreater(r['ratios'][0][0],1.2)
        self.assertEqual(r['ratios'][1:],[[1.,1.]]*3)
    def test_scale_and_shape(self):
        a = profile([(page(),160)]); b = profile([(page(scale=2),320)])
        r = width_transfer(b,a)
        self.assertTrue(r['transferable'])
        self.assertAlmostEqual(r['ratios'][0][0],1.,delta=.25)
        v = a['shape']['horizontal']['median'][1:]
        self.assertEqual(v,v[::-1])
    def test_insufficient_support_and_bad_scale(self):
        self.assertFalse(profile([(page(),160)],minimum=8)['shape'])
        with self.assertRaises(ValueError): profile([(page(),0)])
        with self.assertRaises(ValueError): profile([(page(),160)],minimum=1)

if __name__ == '__main__': unittest.main()
