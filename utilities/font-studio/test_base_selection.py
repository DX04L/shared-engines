import tempfile
import unittest
from pathlib import Path
import numpy as np
from PIL import ImageFont
from base_selection import reviewed_candidate, rank_reviewed


def entry(name, scores):
    return (float(np.mean(list(scores.values()))), -10, name, 0, None, {}, [], []), dict(file=name, face=0, status='eligible', distinct_samples=len(scores), character_scores=scores)


class BaseSelectionTests(unittest.TestCase):
    def test_shared_evidence(self):
        a, x = entry('A', dict(zip('天地玄黃宇', [2,2,2,2,30])))
        b, y = entry('B', dict(zip('天地玄黃', [4,4,4,4])))
        self.assertEqual(rank_reviewed([a,b],[x,y],'天地玄黃宇')[0][2], 'A')
        self.assertEqual(x['comparison_characters'], 4)
        self.assertAlmostEqual(y['coverage_penalty'], .8)
    def test_partial_intersection_uses_own_evidence(self):
        a,x=entry('A',dict.fromkeys('天地玄黃',1.))
        b,y=entry('B',dict.fromkeys('天宇宙洪',2.))
        self.assertEqual(rank_reviewed([a,b],[x,y],'天地玄黃宇宙洪')[0][2],'A')
        self.assertFalse(x['common_comparison'])
    def test_no_eligible(self):
        self.assertEqual(rank_reviewed([],[],''),[])
    def test_corrupt_file_isolated(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.ttf';p.write_bytes(b'not a font')
            s,d=reviewed_candidate(p,0,'天地玄黃',[None]*4,set(),'天地',False,None,None)
            self.assertIsNone(s);self.assertEqual(d['status'],'unreadable-or-invalid')
    def test_distinct_balance_and_real_font(self):
        p='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
        if not Path(p).exists(): self.skipTest('local Noto fixture missing')
        labels='天天天地玄黃';samples=[9,9,9,1,1,1];calls=[]
        def render(f,c):
            self.assertIsInstance(f,ImageFont.FreeTypeFont);calls.append(c);return c
        s,d=reviewed_candidate(p,3,labels,samples,set(labels),labels,False,render,lambda a,b:a)
        self.assertEqual(d['distinct_samples'],4);self.assertEqual(s[0],3.);self.assertEqual(len(calls),4)
    def test_missing_target(self):
        p='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
        if not Path(p).exists(): self.skipTest('local Noto fixture missing')
        s,d=reviewed_candidate(p,3,'天地玄黃',[None]*4,{'\U0010ffff'},'天地',False,None,None)
        self.assertIsNone(s);self.assertEqual(d['status'],'missing-target')
    def test_invalid_render(self):
        p='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
        if not Path(p).exists(): self.skipTest('local Noto fixture missing')
        def bad(f,c): raise ValueError('empty glyph')
        s,d=reviewed_candidate(p,3,'天地玄黃',[None]*4,set(),'天地',False,bad,None)
        self.assertIsNone(s);self.assertEqual(d['status'],'unreadable-or-invalid')

if __name__=='__main__': unittest.main()
