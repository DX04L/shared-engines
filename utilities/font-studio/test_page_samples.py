import unittest, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
from page_samples import extract_pages

class ReviewedPages(unittest.TestCase):
    def test_vertical_and_horizontal_boxes(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.png'; im=Image.new('L',(100,100),255); draw=ImageDraw.Draw(im)
            boxes=[[10,10,30,30],[10,50,30,70],[50,10,70,30],[50,50,70,70]]
            for x,y,_,_ in boxes:
                draw.line((x+3,y+3,x+16,y+16),fill=0,width=3)
                draw.line((x+3,y+16,x+16,y+3),fill=0,width=2)
            im.save(p)
            records=[dict(char=c,page=0,box=b) for c,b in zip('天地玄黃',boxes)]
            records.append(dict(char='宇',page=0,box=[-1,0,10,10]))
            labels,samples,rejected=extract_pages([p],records)
            self.assertEqual(labels,'天地玄黃'); self.assertEqual(len(samples),4); self.assertEqual(len(rejected),1)
            self.assertTrue(all(x.shape==(160,160) for x in samples))
    def test_insufficient_samples(self):
        with self.assertRaisesRegex(ValueError,'FS-SAMPLE-001'):
            extract_pages([],[])
if __name__=='__main__': unittest.main()
