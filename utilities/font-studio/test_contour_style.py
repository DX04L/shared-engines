import unittest
from unittest.mock import patch
import numpy as np
import contour_style as c
import stroke_style

class ContourStyleTests(unittest.TestCase):
    def setUp(self):
        self.mask=np.zeros((160,160),bool)
        self.mask[45:115,75:85]=True
    def profile(self,ratio):
        return dict(global_ratio=ratio,ratios=[[ratio,ratio]]*4)
    def test_neutral_is_exact(self):
        np.testing.assert_array_equal(c.apply(self.mask,self.profile(1.)),self.mask)
    def test_empty_is_exact(self):
        x=np.zeros_like(self.mask)
        np.testing.assert_array_equal(c.apply(x,self.profile(2.)),x)
    def test_width_direction(self):
        self.assertGreater(c.apply(self.mask,self.profile(1.5)).sum(),self.mask.sum())
        self.assertLess(c.apply(self.mask,self.profile(.6)).sum(),self.mask.sum())
    def test_minimum_distinct_count(self):
        self.assertEqual(c.choose('天地天天',[self.mask]*4,[self.mask]*4,None)['method'],'legacy')
    def test_fold_excludes_every_duplicate(self):
        labels='天地玄黃宇宙洪荒天'
        bases=[self.mask.copy() for _ in labels]
        targets=[self.mask.copy() for _ in labels]
        marker={id(b):label for b,label in zip(bases,labels)}
        train=set(); seen=[]
        def fit(s,b):
            train.clear();train.update(marker[id(x)] for x in b);return self.profile(1.)
        def guard(b,p,method,signature):
            self.assertNotIn(marker[id(b)],train);seen.append(marker[id(b)]);return b
        with patch.object(stroke_style,'fit',side_effect=fit),patch.object(c,'_guard',side_effect=guard):
            r=c.choose(labels,bases,targets,None)
        self.assertEqual(r['validation_characters'],8)
        self.assertEqual(r['method'],'legacy')
        self.assertEqual(seen.count('天'),4)
    def test_select_only_improvement(self):
        labels='天地玄黃宇宙洪荒';base=self.mask;target=c.apply(base,self.profile(1.5))
        def guard(b,p,method,signature):
            return target if method is c.apply else base
        with patch.object(stroke_style,'fit',return_value=self.profile(1.5)),patch.object(c,'_guard',side_effect=guard):
            r=c.choose(labels,[base]*8,[target]*8,None)
        self.assertEqual(r['method'],'contour')

if __name__=='__main__': unittest.main()
