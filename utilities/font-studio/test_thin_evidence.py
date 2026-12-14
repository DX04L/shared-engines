import unittest
import cv2
import numpy as np
from thin_evidence import extract_thin, extract_photo


class ThinEvidenceTests(unittest.TestCase):
    def test_native_one_pixel_directions(self):
        a=np.zeros((100,100),np.uint8)
        for start,end in [((10,10),(28,10)),((45,10),(45,28)),((10,45),(28,63)),((45,63),(63,45))]:
            cv2.line(a,start,end,1,1)
        p=a.astype(bool); before=p.copy()
        r=extract_thin(p,p)
        self.assertEqual({v['direction'] for v in r['paths']}, {'horizontal','vertical','down_diagonal','up_diagonal'})
        self.assertEqual(r['accepted'],4)
        self.assertFalse(r['width_transferable']);self.assertIsNone(r['scale_px_per_em'])
        np.testing.assert_array_equal(p,before)
        for row in r['paths']: self.assertNotIn('width',row)

    def test_threshold_merge_rejected(self):
        s=np.zeros((80,80),bool);s[30,10:20]=True;s[30,24:35]=True
        p=s.copy();p[30,20:24]=True
        self.assertEqual(extract_thin(s,p)['accepted'],0)

    def test_weak_growth_and_turn_rejected(self):
        s=np.zeros((80,80),bool);s[30,10:20]=True
        p=s.copy();p[30,20:40]=True
        self.assertEqual(extract_thin(s,p)['accepted'],0)
        s[30,20:30]=True;p=s.copy();p[30:50,29]=True
        self.assertEqual(extract_thin(s,p)['accepted'],0)

    def test_small_symmetric_threshold_change(self):
        s=np.zeros((80,80),bool);s[30,12:31]=True
        p=s.copy();p[30,11:32]=True
        self.assertEqual(extract_thin(s,p)['accepted'],1)

    def test_cross_edge_and_large_rule_rejected(self):
        p=np.zeros((100,100),bool);p[10,10:30]=True;p[3:18,20]=True
        p[0,30:50]=True;p[80,5:95]=True
        # Add a few ordinary-sized components to anchor the size estimate.
        for y in (35,50,65):p[y,10:25]=True
        r=extract_thin(p,p)
        self.assertEqual(r['accepted'],3)

    def test_existing_photo_pipeline_rule_crossing(self):
        a=np.full((180,180),220,np.uint8)
        a[25,15:32]=100;a[40:57,60]=100
        a[120,5:175]=40;a[112:129,90]=50
        r=extract_photo(a)
        self.assertEqual(r['accepted'],2)
        self.assertEqual({v['direction'] for v in r['paths']},{'horizontal','vertical'})

    def test_invalid_input(self):
        p=np.zeros((20,20),bool);s=p.copy();s[8,8]=True
        with self.assertRaises(ValueError):extract_thin(s,p)
        with self.assertRaises(ValueError):extract_thin(p,p,max_paths=0)

if __name__=='__main__':unittest.main()
