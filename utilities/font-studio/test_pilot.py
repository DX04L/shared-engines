import os, tempfile, unittest
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from font_studio import generate, TARGET

class PilotTest(unittest.TestCase):
    def test_end_to_end(self):
        sans=os.environ.get('FONT_STUDIO_TEST_SANS','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
        serif=os.environ.get('FONT_STUDIO_TEST_SERIF','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc')
        if not all(Path(p).exists() for p in (sans,serif)): self.skipTest('Set test font paths')
        text='永木林森天地'; target=''.join(dict.fromkeys(TARGET))[:100]
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); im=Image.new('L',(len(text)*190+20,180),255); f=ImageFont.truetype(sans,130,index=3)
            draw=ImageDraw.Draw(im)
            for i,c in enumerate(text): draw.text((20+i*190,5),c,font=f,fill=0,stroke_width=2)
            im.save(d/'sample.png'); out=d/'pilot.ttf'
            r=generate(d/'sample.png',text,[(sans,3),(serif,3)],target,out)
            self.assertEqual(r['direct_count'],len(text)); self.assertGreaterEqual(r['inferred_count'],94); self.assertEqual(r['missing'],[])
            self.assertEqual(r['selected']['file'],Path(sans).name)
            with TTFont(out) as tt:
                cmap=tt.getBestCmap(); self.assertTrue(all(ord(c) in cmap for c in target+text)); self.assertTrue(all(tt['glyf'][cmap[ord(c)]].numberOfContours>0 for c in target+text))
            f2=ImageFont.truetype(str(out),48); self.assertIsNotNone(f2.getmask('天地玄黃').getbbox())
            print('RESULT:',r)
            with self.assertRaises(ValueError): generate(d/'sample.png','永木',[(sans,3)],target,d/'bad.ttf')
if __name__=='__main__': unittest.main()
