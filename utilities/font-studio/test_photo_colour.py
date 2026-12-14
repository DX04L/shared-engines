import unittest
import cv2
import numpy as np
from photo_colour import compare_red_channel


def fixture(seed=1, ruled=True):
    rng=np.random.default_rng(seed)
    h,w=240,280
    y,x=np.mgrid[:h,:w]
    paper=220+8*np.sin(x/80)+rng.normal(0,1,(h,w))
    a=np.clip(paper[:,:,None]+np.array([12,3,-10]),0,255).astype(np.uint8)
    rule=np.zeros((h,w),np.uint8); ink=np.zeros_like(rule)
    if ruled:
        for xx in (55,140,225): cv2.line(rule,(xx,5),(xx,h-6),1,1)
        a[rule>0]=[224,105,90]
    for xx in (55,140,225):
        for yy in (40,100,160,210):
            cv2.line(ink,(xx-12,yy),(xx+12,yy),1,2)
            cv2.line(ink,(xx,yy-10),(xx,yy+8),1,2)
            cv2.line(ink,(xx+6,yy),(xx+13,yy+7),1,1)
    a[ink>0]=[40,36,32]
    return a,ink.astype(bool),rule.astype(bool)


class PhotoColourTests(unittest.TestCase):
    def test_repeated_rules_and_crossing_recall(self):
        for seed in range(5):
            a,t,r=fixture(seed); before=a.copy(); out=compare_red_channel(a)
            self.assertEqual(out['rule_axes'],['vertical'])
            alt=out['alternative']['shape_candidate']; base=out['baseline']['shape_candidate']
            self.assertGreater((alt&t).sum()/t.sum(),.95)
            self.assertGreater((alt&t).sum(),(base&t).sum())
            self.assertLess((alt&r&~t).sum()/max(1,(r&~t).sum()),.02)
            np.testing.assert_array_equal(a,before)
            self.assertIsNone(out['scale_px_per_em'])
    def test_no_rules(self):
        a,_,_=fixture(ruled=False)
        self.assertIsNone(compare_red_channel(a)['alternative'])
    def test_single_red_line(self):
        a,_,_=fixture(ruled=False);a[10:230,20]=[224,105,90]
        self.assertIsNone(compare_red_channel(a)['alternative'])
    def test_gray(self):
        a,_,_=fixture();self.assertIsNone(compare_red_channel(a[:,:,0])['alternative'])
    def test_red_dots(self):
        a,_,_=fixture(ruled=False)
        for y in range(20,220,20):a[y:y+3,20:23]=[224,105,90]
        self.assertIsNone(compare_red_channel(a)['alternative'])

if __name__=='__main__':unittest.main()
