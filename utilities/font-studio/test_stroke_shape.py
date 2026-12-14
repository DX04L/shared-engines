import unittest
import numpy as np
from stroke_shape import describe_path


def path(kind='straight'):
    t=np.linspace(0,1,65)
    if kind=='straight': xy=np.c_[64*t,0*t]
    elif kind=='curve': xy=np.c_[64*t,13*np.sin(np.pi*t)]
    else: xy=np.c_[64*np.minimum(t,.5),64*np.maximum(t-.5,0)]
    radius=2+2*t
    return xy,radius


class ShapeTests(unittest.TestCase):
    def test_geometry_families(self):
        for k,f in [('straight','straight'),('curve','curved'),('corner','corner')]:
            self.assertEqual(describe_path(*path(k))['family'],f)
    def test_reversal_no_pen_order(self):
        x,r=path('curve');a=describe_path(x,r);b=describe_path(x[::-1],r[::-1]);self.assertEqual(a,b)
        self.assertLess(a['relative_width'][0],a['relative_width'][-1])
        self.assertFalse(a['calibrated_width'])
    def test_translation_scale(self):
        x,r=path('curve');a=describe_path(x,r);b=describe_path(x*3+[90,55],r*3)
        for key in ('lateral','progress','turns','relative_width'):
            np.testing.assert_allclose(a[key],b[key],atol=1e-12)
    def test_mirrored_bend(self):
        x,r=path('curve');a=describe_path(x,r);x[:,1]*=-1;b=describe_path(x,r)
        np.testing.assert_allclose(a['lateral'],-np.array(b['lateral']),atol=1e-12)
    def test_thin_and_short_rejected(self):
        x,r=path();self.assertIsNone(describe_path(x,np.ones(len(r))))
        self.assertIsNone(describe_path(x[:5],r[:5]))
    def test_invalid_paths(self):
        x,r=path();x[4]=x[3];self.assertIsNone(describe_path(x,r))
        x[4]=np.nan;self.assertIsNone(describe_path(x,r))
        with self.assertRaises(ValueError):describe_path(x,r[:5])
    def test_immutable(self):
        x,r=path('corner');xx=x.copy();rr=r.copy();describe_path(x,r)
        np.testing.assert_array_equal(x,xx);np.testing.assert_array_equal(r,rr)

if __name__=='__main__':unittest.main()
