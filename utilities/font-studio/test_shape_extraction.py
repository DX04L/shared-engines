import unittest
import cv2
import numpy as np
from stroke_first import extract


def fixture():
    a=np.zeros((180,180),np.uint8)
    cv2.line(a,(20,25),(65,25),1,5)
    cv2.polylines(a,[np.array([[25,75],[35,68],[45,65],[55,68],[65,75]],np.int32)],False,1,5)
    cv2.polylines(a,[np.array([[100,35],[135,35],[135,65]],np.int32)],False,1,5)
    cv2.line(a,(20,125),(60,125),1,5)
    cv2.line(a,(40,105),(40,145),1,5)
    return a.astype(bool)


class ExtractionTests(unittest.TestCase):
    def test_opt_in_preserves_prior_fields(self):
        a=fixture(); before=a.copy(); old=extract(a); new=extract(a,include_shape=True)
        self.assertEqual(old['accepted'],3)
        self.assertTrue(all(p.get('shape') is not None for p in new['paths']))
        self.assertEqual({p['shape']['family'] for p in new['paths']},{'straight','curved','corner'})
        for p in new['paths']:p.pop('shape')
        self.assertEqual(old,new);np.testing.assert_array_equal(a,before)
    def test_budget(self):
        r=extract(fixture(),1,include_shape=True)
        self.assertEqual(r['accepted'],1);self.assertIn('shape',r['paths'][0]);self.assertEqual(r['rejected']['budget'],2)

class ProfileTests(unittest.TestCase):
    def test_duplicates_and_minimum(self):
        from stroke_shape import profile_shapes
        a=fixture();b=np.roll(a,2,axis=0);c=np.roll(a,4,axis=0)
        small=profile_shapes([a,a]);self.assertEqual(small['duplicate_pages'],1);self.assertEqual(small['families'],{})
        r=profile_shapes([a,b,c],minimum=3);self.assertEqual(r['accepted'],9)
        self.assertEqual(len(r['families']),3)
        self.assertTrue(all(v['support']==3 and v['sources']==3 and len(v['median'])==34 for v in r['families'].values()))
        self.assertFalse(r['calibrated_width'])
    def test_bend_sides_not_mixed(self):
        from stroke_shape import profile_shapes
        a=np.zeros((220,150),np.uint8)
        for y in (30,90,150):
            for x,sign in ((35,1),(105,-1)):
                pts=np.array([[x-20,y],[x-10,y+sign*7],[x,y+sign*10],[x+10,y+sign*7],[x+20,y]],np.int32)
                cv2.polylines(a,[pts],False,1,5)
        r=profile_shapes([a],minimum=3)
        self.assertEqual(set(r['families']),{'horizontal:curved:positive','horizontal:curved:negative'})
    def test_empty_and_invalid(self):
        from stroke_shape import profile_shapes
        self.assertEqual(profile_shapes([])['families'],{})
        with self.assertRaises(ValueError):profile_shapes([np.zeros((2,2))])
        with self.assertRaises(ValueError):profile_shapes([],minimum=2)

if __name__=='__main__':unittest.main()
