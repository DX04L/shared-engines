import unittest
import numpy as np
from stroke_geometry import describe_path, extract_geometry


def curved():
    x=np.linspace(0,40,81);y=8*np.sin(np.pi*x/40)
    return np.c_[x,y], np.linspace(2,5,len(x))


class StrokeGeometryTests(unittest.TestCase):
    def test_reversal_preserves_canonical_asymmetry(self):
        p,r=curved();a=describe_path(p,r);b=describe_path(p[::-1],r[::-1])
        for k in ('bend','turn','relative_width'):np.testing.assert_allclose(a[k],b[k],atol=1e-12)
        self.assertLess(a['relative_width'][0],a['relative_width'][-1])

    def test_translation_and_uniform_scale(self):
        p,r=curved();a=describe_path(p,r);b=describe_path(3*p+100,3*r)
        for k in ('bend','turn','relative_width'):np.testing.assert_allclose(a[k],b[k],atol=1e-12)
        self.assertFalse(a['absolute_width_transferable'])

    def test_bend_sign_and_turn(self):
        p,r=curved();a=describe_path(p,r);p[:,1]*=-1;b=describe_path(p,r)
        np.testing.assert_allclose(a['bend'],-np.array(b['bend']),atol=1e-12)
        np.testing.assert_allclose(a['turn'],-np.array(b['turn']),atol=1e-12)
        self.assertGreater(max(a['bend']),.1)

    def test_straight_vs_bent(self):
        p,r=curved();p[:,1]=0;a=describe_path(p,r)
        np.testing.assert_allclose(a['bend'],0,atol=1e-12)
        np.testing.assert_allclose(a['turn'],0,atol=1e-12)
        self.assertEqual(a['straightness'],1.)

    def test_unresolved_and_short_rejected(self):
        p,r=curved();self.assertIsNone(describe_path(p,np.ones(len(p))))
        self.assertIsNone(describe_path(p/10,r))

    def test_invalid_and_duplicate_points(self):
        p,r=curved();p[3]=p[2];self.assertIsNone(describe_path(p,r))
        with self.assertRaises(ValueError):describe_path(p,np.full(len(p),np.nan))

    def test_native_raster_path_and_crossing(self):
        import cv2
        a=np.zeros((120,120),np.uint8)
        cv2.line(a,(12,20),(60,20),1,5)
        cv2.line(a,(20,60),(65,60),1,5)
        cv2.line(a,(40,45),(40,75),1,5)
        before=a.copy();r=extract_geometry(a)
        self.assertEqual(r['accepted'],1)
        self.assertEqual(r['paths'][0]['direction'],'horizontal')
        self.assertIsNone(r['scale_px_per_em'])
        np.testing.assert_array_equal(a,before)

if __name__=='__main__':unittest.main()
