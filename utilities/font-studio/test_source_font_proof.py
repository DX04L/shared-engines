import io
import unittest
import cv2
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from source_font_proof import candidates,reconstruct,compile_proof,PROOF_GUIDES
from source_redraw import prepare


class FontProofTest(unittest.TestCase):
    def fixture(self, width=10):
        gray = np.full((512,512),255,np.uint8)
        for x,y,w in [(38,65,125),(63,137,103),(101,213,150)]:
            points=np.array([[x,y],[x+w//2,y-width//2],[x+w,y],[x+w,y+width],[x,y+width//2]],np.int32)
            cv2.fillPoly(gray,[points],0)
        for x,y,h in [(320,25,128),(370,129,105),(420,270,150)]:
            points=np.array([[x,y],[x+width,y],[x+width,y+h],[x+2,y+h],[x+3,y+h//2]],np.int32)
            cv2.fillPoly(gray,[points],0)
        return gray

    def test_reconstruct_and_compile_real_ttf(self):
        gray=self.fixture(); groups,_=prepare(gray)
        self.assertGreaterEqual(min(map(len,groups.values())),1)
        boxes=[r['box'] for rows in groups.values() for r in rows]
        first,second=candidates(gray,boxes)
        result=reconstruct(first)
        self.assertEqual(set(result),set(PROOF_GUIDES))
        chars=[c for c,r in result.items() if r['alpha'] is not None]
        self.assertGreaterEqual(len(chars),8)
        self.assertTrue(all(c in chars for c in '一二三十工王土士井'))
        self.assertGreaterEqual(len([r for r in reconstruct(second).values() if r['alpha'] is not None]),8)
        data,coverage=compile_proof(result,chars,name='原稿筆畫試作')
        self.assertEqual(coverage,''.join(chars))
        with TTFont(io.BytesIO(data)) as ttf:
            self.assertEqual(set(ttf.getBestCmap()),{32,*map(ord,coverage)})
            self.assertEqual(ttf['name'].getDebugName(1),'原稿筆畫試作')
        font=ImageFont.truetype(io.BytesIO(data),64)
        image=Image.new('L',(len(coverage)*64,90),255)
        ImageDraw.Draw(image).text((0,0),coverage,font=font,fill=0)
        self.assertLess(np.asarray(image).min(),200)

    def test_unreviewed_glyphs_are_not_mapped(self):
        gray=self.fixture(); groups,_=prepare(gray)
        boxes=[r['box'] for rows in groups.values() for r in rows]
        result=reconstruct(candidates(gray,boxes)[0])
        data,text=compile_proof(result,'一〇')
        self.assertEqual(text,'一')
        with TTFont(io.BytesIO(data)) as font:
            self.assertNotIn(ord('〇'),font.getBestCmap())
        with self.assertRaisesRegex(ValueError,'NO_REVIEWED_GLYPHS'):
            compile_proof(result,'〇')

    def test_missing_family_preserves_only_supported_shapes(self):
        gray=self.fixture(); groups,_=prepare(gray)
        boxes=[r['box'] for r in groups['horizontal']]
        result=reconstruct(candidates(gray,boxes)[0])
        self.assertIsNotNone(result['一']['alpha'])
        self.assertIsNone(result['十']['alpha'])


if __name__=='__main__':
    unittest.main()
