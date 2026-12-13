import unittest
import numpy as np
from scipy.ndimage import label
from component_spacing import split, fit, apply


def signature(m):
    return label(m, np.ones((3,3)))[1]


def fixture(axis=1, gap=14, shifts=(0,0)):
    x=np.zeros((160,160),bool)
    x[35:125,20+shifts[0]:70+shifts[0]]=True
    x[35:125,70+gap+shifts[1]:140+shifts[1]]=True
    return x if axis==1 else x.T.copy()


class ComponentSpacingTests(unittest.TestCase):
    def test_axes(self):
        for axis in (0,1):
            self.assertEqual(split(fixture(axis))[0],axis)
    def test_ambiguous_or_touching(self):
        m=fixture(gap=0);self.assertIsNone(split(m))
        m=np.zeros((160,160),bool)
        for x in (15,90):
            for y in (15,90):m[y:y+55,x:x+55]=True
        self.assertIsNone(split(m))
    def test_repetition_not_support(self):
        a,b=fixture(),fixture(shifts=(2,-2))
        self.assertEqual(fit('天天天天',[a]*4,[b]*4),{})
    def test_learn_and_replay(self):
        for axis in (0,1):
            a,b=fixture(axis),fixture(axis,shifts=(2,-2))
            p=fit('天地玄黃',[a]*4,[b]*4)
            self.assertEqual(p[str(axis)]['count'],4)
            np.testing.assert_array_equal(apply(a,p,signature),b)
    def test_reject_overlap(self):
        a=fixture(gap=3);p={'1':{'shift':[5,-5]}}
        np.testing.assert_array_equal(apply(a,p,signature),a)
    def test_no_change_in_unsupported_layout(self):
        a=fixture(0);np.testing.assert_array_equal(apply(a,{'1':{'shift':[2,-2]}},signature),a)

if __name__=='__main__':unittest.main()
