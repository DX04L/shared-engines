"""Reject mapped but unusable target outlines before expensive font generation."""
import tempfile
import unittest
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from base_selection import reviewed_candidate, rank_reviewed


def fixture(path, blank=False, degenerate=False):
    pen = TTGlyphPen(None)
    pen.moveTo((100, 100)); pen.lineTo((800, 100)); pen.lineTo((800, 800)); pen.lineTo((100, 800)); pen.closePath()
    valid = pen.glyph()
    empty = TTGlyphPen(None).glyph()
    pen = TTGlyphPen(None)
    pen.moveTo((100, 100)); pen.lineTo((100, 800)); pen.lineTo((100, 500)); pen.closePath()
    line = pen.glyph()
    glyphs = {'.notdef': empty, 'space': empty, 'valid': valid,
              'target': empty if blank else line if degenerate else valid}
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap({32: 'space', **{ord(c): 'valid' for c in '天地玄黃'}, ord('宇'): 'target'})
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({k: (1000, 0) for k in glyphs})
    fb.setupHorizontalHeader(ascent=850, descent=-150)
    fb.setupNameTable({'familyName': 'Required Outline Test', 'styleName': 'Regular', 'uniqueFontIdentifier': 'OutlineTest', 'fullName': 'OutlineTest', 'psName': 'OutlineTest'})
    fb.setupOS2(); fb.setupPost(); fb.save(path)


class RequiredOutlineTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.labels = '天地玄黃'
        self.required = set(self.labels + '宇 ')

    def candidate(self, path, required=None, score=0):
        return reviewed_candidate(path, 0, self.labels, [score]*4,
            self.required if required is None else required, self.labels+'宇', False,
            lambda f, c: c, lambda a, b: a)

    def test_mapped_blank_required_character(self):
        p = self.root/'empty.ttf'; fixture(p, blank=True)
        source, detail = self.candidate(p)
        self.assertIsNone(source)
        self.assertEqual(detail['status'], 'invalid-target-outline')
        self.assertEqual(detail['invalid_target_count'], 1)

    def test_degenerate_required_outline(self):
        p = self.root/'line.ttf'; fixture(p, degenerate=True)
        source, detail = self.candidate(p)
        self.assertIsNone(source)
        self.assertEqual(detail['status'], 'invalid-target-outline')

    def test_empty_space_is_allowed(self):
        p = self.root/'good.ttf'; fixture(p)
        source, detail = self.candidate(p)
        self.assertIsNotNone(source)
        self.assertEqual(detail['status'], 'eligible')
        self.assertEqual(detail['required_outlines_checked'], 6)

    def test_unneeded_blank_is_not_rejected(self):
        p = self.root/'unused.ttf'; fixture(p, blank=True)
        source, detail = self.candidate(p, set(self.labels+' '))
        self.assertIsNotNone(source)
        self.assertEqual(detail['required_outlines_checked'], 5)

    def test_reject_bad_candidate_and_rank_survivor(self):
        a, b = self.root/'bad.ttf', self.root/'good.ttf'
        fixture(a, blank=True); fixture(b)
        bad, bad_detail = self.candidate(a)
        good, good_detail = self.candidate(b, score=10)
        self.assertIsNone(bad)
        self.assertEqual(rank_reviewed([good], [bad_detail, good_detail], self.labels)[0][2], str(b))


if __name__ == '__main__': unittest.main()
