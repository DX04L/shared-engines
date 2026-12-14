import unittest
import cv2
import numpy as np
from photo_ink import analyze


def fixture(seed=4, ruled=True):
    rng=np.random.default_rng(seed);h,w=360,400
    y,x=np.mgrid[:h,:w];paper=205+14*np.sin(x/95)+10*np.cos(y/75)+rng.normal(0,1.5,(h,w))
    truth=np.zeros((h,w),np.uint8)
    for cy in range(45,330,70):
        for cx in range(45,360,75):
            cv2.line(truth,(cx-13,cy),(cx+13,cy),1,2)
            cv2.line(truth,(cx,cy-14),(cx,cy+14),1,2)
            cv2.line(truth,(cx,cy),(cx+11,cy+10),1,1)
    rule=np.zeros_like(truth)
    if ruled:
        for cy in range(25,h,70): cv2.line(rule,(4,cy),(w-5,cy),1,1)
        for cx in range(45,w,75): cv2.line(rule,(cx,4),(cx,h-5),1,1)
    gray=np.clip(paper-14*rule-95*truth,0,255).astype(np.uint8)
    return gray,truth.astype(bool),rule.astype(bool)


class PhotoInkTests(unittest.TestCase):
    def test_native_resolution_and_input_unchanged(self):
        a,t,r=fixture();before=a.copy();out=analyze(a)
        self.assertEqual(out['confident'].shape,a.shape);self.assertIsNone(out['scale_px_per_em'])
        np.testing.assert_array_equal(a,before)
    def test_synthetic_recall_precision(self):
        for seed in (1,2,3,4,5):
            a,t,r=fixture(seed);out=analyze(a);m=out['confident']
            self.assertGreater(np.sum(m&t)/t.sum(),.90)
            self.assertGreater(np.sum(m&t)/max(1,m.sum()),.95)
            self.assertLess(np.sum(m&r&~t)/max(1,np.sum(r&~t)),.02)
    def test_dark_rule_not_trusted(self):
        a=np.full((200,200),220,np.uint8);a[90,10:190]=40
        r=analyze(a);self.assertGreater(r['ambiguous'].sum(),100);self.assertEqual(r['confident'].sum(),0)
        self.assertGreater(r['possible'].sum(),100)
        self.assertEqual(r['shape_candidate'].sum(),0)
    def test_hysteresis_keeps_connected_faint_ink(self):
        a=np.full((160,160),210,np.uint8)
        a[80,40:51]=100;a[80,51:54]=180;a[80,54:62]=196;a[120,80:94]=196
        r=analyze(a)
        self.assertTrue(r['shape_candidate'][80,58]);self.assertFalse(r['confident'][80,58])
        self.assertFalse(r['shape_candidate'][120,85])
    def test_rule_intersection_not_cut_into_candidate(self):
        a=np.full((200,200),220,np.uint8);a[90,10:190]=40;a[80:101,100]=50
        r=analyze(a);self.assertFalse(r['shape_candidate'].any())
        self.assertTrue(r['possible'][90,100])
    def test_blank_and_gradient(self):
        a=np.tile(np.linspace(160,230,200,dtype=np.uint8),(200,1));r=analyze(a)
        self.assertEqual(r['confident'].sum(),0)
    def test_rgb_and_validation(self):
        a,_,_=fixture();rgb=np.repeat(a[:,:,None],3,axis=2)
        np.testing.assert_array_equal(analyze(a)['confident'],analyze(rgb)['confident'])
        for bad in (a.astype(float),a[:10],np.zeros((200,200,4),np.uint8)):
            with self.assertRaises(ValueError):analyze(bad)

if __name__=='__main__':unittest.main()
