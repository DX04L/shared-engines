import unittest
import numpy as np
import cv2
from stroke_family_v2 import stroke_family, short_terminal_knot
from stroke_registration_v2 import paths, observations, summarize, local_field

def mask(p):
    a=np.zeros((160,160),np.uint8)
    cv2.polylines(a,[np.asarray(p,dtype=np.int32)],False,1,1)
    return a.astype(bool)

class TerminalStrokeTests(unittest.TestCase):
    def setUp(self):
        self.vert=np.array([[70.,20.],[70.,100.],[64.,95.]])
        self.horiz=np.array([[20.,40.],[100.,40.],[95.,46.]])
        self.corner=np.array([[40.,20.],[40.,100.],[50.,100.]])
    def test_short_hook_directions_separate(self):
        v=paths([self.vert])[0][0]; h=paths([self.horiz])[0][0]
        self.assertTrue(v.startswith('hook-short-'));self.assertTrue(h.startswith('hook-short-'));self.assertNotEqual(v,h)
    def test_short_corner_is_not_straight_or_hook(self):
        self.assertTrue(paths([self.corner])[0][0].startswith('turn-short-'))
    def test_probes_include_corner_and_end(self):
        for p in (self.vert,self.horiz,self.corner):
            _,q=paths([p])[0]
            self.assertEqual(q.shape,(9,2)); np.testing.assert_allclose(q[5],p[1]); np.testing.assert_allclose(q[-1],p[-1])
    def test_intact_terminal_accepted(self):
        for p in (self.vert,self.horiz,self.corner):
            b=mask(p);k=paths([p])[0][0]
            self.assertIn(k,observations([p],b,b))
    def test_missing_terminal_rejected_both_directions(self):
        for p in (self.vert,self.horiz,self.corner):
            a,b=mask(p),mask(p[:2]);k=paths([p])[0][0]
            self.assertNotIn(k,observations([p],a,b));self.assertNotIn(k,observations([p],b,a))
    def test_minor_jitter_and_long_hook(self):
        self.assertIsNone(short_terminal_knot([[50,20],[50,100],[49,99]]))
        self.assertEqual(paths([[[50,20],[50,100],[49,99]]])[0][0],'vertical')
        long=np.array([[0,0],[0,10],[0,20],[0,30],[0,40],[0,50],[-5,46],[-10,42],[-15,38]])
        self.assertEqual(paths([long])[0][0],'hook')
    def test_duplicate_and_invalid_points(self):
        p=np.insert(self.vert,1,self.vert[0],axis=0)
        a,b=paths([self.vert])[0],paths([p])[0];self.assertEqual(a[0],b[0]);np.testing.assert_allclose(a[1],b[1])
        self.assertEqual(paths([[],[1,2],[[0,0],[float('nan'),1]],[[0,0],[0,0]]]),[])
    def test_separate_profile_and_finite_field(self):
        a=mask(self.vert);p=self.vert.copy();p[-1,0]-=2;b=mask(p)
        obs=observations([self.vert],a,b);key=paths([self.vert])[0][0]
        self.assertIn(key,obs);profile=summarize([obs]*3)
        self.assertIn(key,profile);self.assertIsNone(local_field([self.horiz],profile))
        f=local_field([self.vert],profile);self.assertEqual(f.shape,(160,160,2));self.assertTrue(np.isfinite(f).all())

if __name__=='__main__':unittest.main()
