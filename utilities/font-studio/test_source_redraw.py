import unittest
import numpy as np
from source_redraw import redraw,prepare,render
from test_source_resolution import ResolutionTests


def ribbon(jitter=0,taper=0,bend=0):
    x=np.arange(240);y=np.arange(80)[:,None];t=x/239
    c=40+bend*np.sin(np.pi*t)+jitter*np.sin(2*np.pi*x/8)
    w=15+taper*(2*t-1)
    return (np.abs(y-c)<=w/2).astype('uint8')*255


def measure(a):
    m=a>=128;y=np.arange(a.shape[0])[:,None];w=m.sum(0)
    return (y*m).sum(0)/w,w


class RedrawTests(unittest.TestCase):
    def test_jitter_removed_curve_retained(self):
        a=ribbon(3,0,8);b=redraw(a);self.assertIsNotNone(b)
        c,_=measure(a);d,_=measure(b)
        self.assertLess(np.std(np.diff(d,2)),.4*np.std(np.diff(c,2)))
        self.assertGreater(d[120]-d[0],6)
    def test_taper_retained(self):
        a=ribbon(2,6,4);b=redraw(a);self.assertIsNotNone(b)
        _,w=measure(b);self.assertGreater(w[-30:].mean()/w[:30].mean(),1.8)
        self.assertTrue(np.any((b>0)&(b<255)))
    def test_source_weight_retained(self):
        thin,_=render(prepare(ResolutionTests().sample(4))[0]);thick,_=render(prepare(ResolutionTests().sample(15))[0])
        for c in '一二三十工王':self.assertIsNotNone(thin[c]['alpha'],c);self.assertIsNotNone(thick[c]['alpha'],c)
        self.assertGreater(thick['一']['alpha'].sum(),2.4*thin['一']['alpha'].sum())
    def test_reject_multiple_sections(self):
        a=ribbon();a[5:8,:]=255;self.assertIsNone(redraw(a))
    def test_immutable_and_blank(self):
        a=ribbon(2,3,5);copy=a.copy();redraw(a);np.testing.assert_array_equal(a,copy)
        self.assertIsNone(redraw(np.zeros((40,80),np.uint8)))

if __name__=='__main__':unittest.main()
