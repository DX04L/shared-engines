import unittest
import numpy as np
import cv2
from source_resolution import prepare,render,_single_body
import test_source_proof

class ResolutionTests(unittest.TestCase):
    def sample(self,thickness):return (255-200*test_source_proof.TestProof().sample(thickness)).astype('uint8')
    def test_render_resolution_and_coverage(self):
        a=self.sample(4); before=a.copy();groups,meta=prepare(a);r,_=render(groups)
        self.assertEqual(meta['output_px'],768);self.assertEqual(meta['upscale'],4)
        for c in '一二三十工王':
            self.assertIsNone(r[c]['reason'],c)
            self.assertEqual(r[c]['alpha'].shape,(768,768))
        self.assertTrue(np.any((r['一']['alpha']>0)&(r['一']['alpha']<255)))
        np.testing.assert_array_equal(a,before)
    def test_keeps_source_weight(self):
        a,_=render(prepare(self.sample(4))[0]);b,_=render(prepare(self.sample(15))[0])
        self.assertGreater(b['一']['alpha'].sum(),2.4*a['一']['alpha'].sum())
    def test_reject_branchlike_cross_sections(self):
        a=np.zeros((15,80),bool);a[2:5,:]=True;a[10:13,:]=True;a[2:13,0]=True
        self.assertFalse(_single_body(a))
    def test_missing_vertical_and_blank(self):
        a=self.sample(4);a[:,190:]=255;r,_=render(prepare(a)[0]);self.assertIsNone(r['十']['alpha'])
        self.assertEqual(render(prepare(np.full((64,64),255,np.uint8))[0]),({},None))
    def test_native_crop_coordinates_and_alpha_size(self):
        groups,_=prepare(self.sample(6))
        for rows in groups.values():
            for r in rows:
                x,y,X,Y=r['box'];self.assertEqual(r['alpha'].shape,((Y-y)*4,(X-x)*4))
if __name__=='__main__':unittest.main()
