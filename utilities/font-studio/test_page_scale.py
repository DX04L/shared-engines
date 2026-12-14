import unittest
import cv2
import numpy as np
from page_scale import estimate_grid, from_photo, relative_grid_scale


def grid(px=40, py=40, size=240):
    a=np.zeros((size,size),np.uint8)
    for x in range(15,size-10,px): a[4:-4,x]=1
    for y in range(15,size-10,py): a[y,4:-4]=1
    return a


class GridTests(unittest.TestCase):
    def test_regular_rectangular_grid(self):
        a=grid(40,50,260);before=a.copy();r=estimate_grid(a)
        self.assertEqual(r['x']['pitch_px'],40);self.assertEqual(r['y']['pitch_px'],50)
        self.assertIsNone(r['scale_px_per_em']);self.assertFalse(r['width_transferable'])
        np.testing.assert_array_equal(a,before)

    def test_relative_scale_requires_explicit_same_grid(self):
        a=estimate_grid(grid());b=estimate_grid(np.repeat(np.repeat(grid(),2,0),2,1))
        self.assertIsNone(relative_grid_scale(a,b))
        self.assertEqual(relative_grid_scale(a,b,same_physical_grid=True),2.)

    def test_anisotropic_distortion_rejected(self):
        a=estimate_grid(grid());b=estimate_grid(grid(44,55,320))
        self.assertIsNone(relative_grid_scale(a,b,same_physical_grid=True))

    def test_single_axis_no_scale(self):
        a=np.zeros((240,240),bool);a[15:230:40,4:-4]=True
        r=estimate_grid(a);self.assertEqual(r['y']['pitch_px'],40)
        self.assertIsNone(r['x']['pitch_px'])
        self.assertIsNone(relative_grid_scale(r,r,same_physical_grid=True))

    def test_missing_line_not_guessed(self):
        a=np.zeros((240,240),bool);a[[15,55,135,175,215],4:-4]=True
        self.assertEqual(estimate_grid(a)['y']['status'],'irregular-rules')

    def test_short_strokes_do_not_vote(self):
        a=np.zeros((240,240),np.uint8)
        for y in range(15,230,40):
            for x in range(15,230,40):cv2.line(a,(x,y),(x+10,y),1,2)
        self.assertIsNone(estimate_grid(a)['y']['pitch_px'])

    def test_photo_native_grid(self):
        a=240-160*grid();r=from_photo(a)
        self.assertEqual(r['x']['pitch_px'],40);self.assertEqual(r['y']['pitch_px'],40)
        self.assertIsNone(r['scale_px_per_em'])

    def test_thick_band_rejected(self):
        a=grid();a[85:100,4:-4]=1
        self.assertEqual(estimate_grid(a)['y']['status'],'ambiguous-thick-rule')

    def test_bad_input(self):
        with self.assertRaises(ValueError):estimate_grid(np.zeros((32,32,3)))
        with self.assertRaises(ValueError):estimate_grid(np.zeros((20,20)))

if __name__=='__main__':unittest.main()
