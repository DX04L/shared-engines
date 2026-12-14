import unittest
import numpy as np
from stroke_patch import warp_patch


def fixture(length=80, radius=5, bend=0., taper=0., y0=64):
    y,x=np.indices((128,160));t=(x-30)/length;u=np.clip(t,0,1)
    center=y0+length*bend*np.sin(np.pi*u)
    width=radius*(1+taper*(2*u-1))
    a=((t>=0)&(t<=1)&(abs(y-center)<=width))
    return a,(30,y0),(30+length,y0)


def iou(a,b):return (a&b).sum()/(a|b).sum()


class PatchTests(unittest.TestCase):
    def test_neutral_exact(self):
        a,p,q=fixture();out,status=warp_patch(a,p,q,np.zeros(17),np.ones(17))
        self.assertEqual(status,'neutral');np.testing.assert_array_equal(a,out)

    def test_bend_and_taper_holdout(self):
        t=np.linspace(0,1,17)
        for length,radius in [(48,4),(64,5),(96,6)]:
            a,p,q=fixture(length,radius);target,_,_=fixture(length,radius,.08,.25)
            out,status=warp_patch(a,p,q,.08*np.sin(np.pi*t),1+.25*(2*t-1))
            self.assertEqual(status,'applied');self.assertGreater(iou(out,target),.88)
            self.assertGreater(iou(out,target),iou(a,target)+.2)

    def test_mirror_bend(self):
        a,p,q=fixture();t=np.linspace(0,1,17);target,_,_=fixture(bend=-.08)
        out,status=warp_patch(a,p,q,-.08*np.sin(np.pi*t),np.ones(17))
        self.assertEqual(status,'applied');self.assertGreater(iou(out,target),.9)

    def test_reject_cross(self):
        a,p,q=fixture();a[25:104,65:70]=True
        out,status=warp_patch(a,p,q,np.zeros(17),np.ones(17)*1.1)
        self.assertEqual(status,'outside-stroke-corridor');np.testing.assert_array_equal(a,out)

    def test_reject_invalid_shape_and_clipping(self):
        a,p,q=fixture(y0=6);t=np.linspace(0,1,17)
        out,status=warp_patch(a,p,q,-.12*np.sin(np.pi*t),np.ones(17))
        self.assertEqual(status,'clipping');np.testing.assert_array_equal(a,out)
        self.assertEqual(warp_patch(a,p,q,np.zeros(17),np.ones(17)*2)[1],'out-of-bounds-profile')

    def test_disconnected_and_abrupt(self):
        a,p,q=fixture();a[10,10]=True
        self.assertEqual(warp_patch(a,p,q,np.zeros(17),np.ones(17))[1],'ambiguous-topology')
        a[10,10]=False;b=np.zeros(17);b[8]=.1
        self.assertEqual(warp_patch(a,p,q,b,np.ones(17))[1],'abrupt-profile')

    def test_input_validation(self):
        a,p,q=fixture()
        with self.assertRaises(ValueError):warp_patch(a,p,q,np.zeros(16),np.ones(17))

if __name__=='__main__':unittest.main()
