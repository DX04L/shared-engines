"""Regression tests for outline-first TTF compilation."""
import tempfile
import unittest
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from font_studio import compile_font, compile_glyphs, glyph


class OutlineCompilation(unittest.TestCase):
    def test_mask_and_outline_api_equivalence(self):
        a=np.zeros((160,160),bool); a[35:125,70:90]=True
        b=a.copy(); b[70:90,30:130]=True
        masks={'一':a,'十':b}
        outlines={c:glyph(m) for c,m in masks.items()}
        self.assertTrue(all(isinstance(g,Glyph) for g in outlines.values()))
        with tempfile.TemporaryDirectory() as directory:
            legacy=Path(directory)/'masks.ttf'; compact=Path(directory)/'outlines.ttf'
            compile_font(masks,legacy,'FS Outline Test')
            compile_glyphs(outlines,compact,'FS Outline Test')
            with TTFont(legacy) as first, TTFont(compact) as second:
                self.assertEqual(first.getGlyphOrder(),second.getGlyphOrder())
                self.assertEqual(first.getBestCmap(),second.getBestCmap())
                self.assertEqual(first['hmtx'].metrics,second['hmtx'].metrics)
                for key in first.getGlyphOrder():
                    self.assertEqual(first['glyf'][key].compile(first['glyf']),
                                     second['glyf'][key].compile(second['glyf']))
                self.assertEqual(set(second.getBestCmap()),{32,ord('一'),ord('十')})

if __name__=='__main__': unittest.main()
