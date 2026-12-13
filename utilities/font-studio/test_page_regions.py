"""Reviewed-region invariance and duplicate protection."""
import tempfile
import unittest
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from page_samples import extract_pages


class PageRegionTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.chars='天地玄黃'
        self.tiles=[]
        for i in range(4):
            tile=Image.new('L',(64,64),255); d=ImageDraw.Draw(tile)
            d.rectangle((10+i,8,19+i,50),fill=0)
            d.rectangle((10+i,18+i*5,45,23+i*5),fill=0)
            self.tiles.append(tile)
        self.horizontal,self.hrows=self.page('horizontal',[(i*64,0) for i in range(4)],(256,64))
        self.vertical,self.vrows=self.page('vertical',[(0,i*64) for i in range(4)],(64,256))

    def page(self,name,positions,size):
        im=Image.new('L',size,255); rows=[]
        for (x,y),tile,c in zip(positions,self.tiles,self.chars):
            im.paste(tile,(x,y)); rows.append(dict(page=0,char=c,box=[x,y,x+64,y+64]))
        p=self.root/(name+'.png'); im.save(p); return p,rows

    def test_same_glyphs_independent_of_layout_and_order(self):
        a,am,ar=extract_pages([self.horizontal],self.hrows)
        b,bm,br=extract_pages([self.vertical],list(reversed(self.vrows)))
        self.assertEqual(ar,[]); self.assertEqual(br,[])
        by_char=dict(zip(b,bm))
        for c,m in zip(a,am):np.testing.assert_array_equal(m,by_char[c])

    def test_same_region_with_conflicting_label(self):
        with self.assertRaisesRegex(ValueError,'FS-SAMPLE-006'):
            extract_pages([self.horizontal],self.hrows+[dict(self.hrows[0],char='春')])

    def test_same_region_with_same_label(self):
        with self.assertRaisesRegex(ValueError,'FS-SAMPLE-006'):
            extract_pages([self.horizontal],self.hrows+[self.hrows[0]])

    def test_contained_crop_is_not_a_new_sample(self):
        with self.assertRaisesRegex(ValueError,'FS-SAMPLE-006'):
            extract_pages([self.horizontal],self.hrows+[dict(page=0,char='春',box=[2,2,58,58])])

    def test_same_coordinates_on_different_pages_allowed(self):
        a,m,r=extract_pages([self.horizontal,self.horizontal],self.hrows+[dict(self.hrows[0],page=1)])
        self.assertEqual(len(a),5);self.assertEqual(r,[])

    def test_invalid_box_is_rejected_not_conflict(self):
        a,m,r=extract_pages([self.horizontal],self.hrows+[dict(page=0,char='春',box=[-1,0,63,64])])
        self.assertEqual(len(a),4);self.assertEqual(len(r),1)

if __name__=='__main__': unittest.main()
