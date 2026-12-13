import tempfile
import unittest
from pathlib import Path
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from skeleton_intake import digest, inspect, scopes


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.directory=tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root=Path(self.directory.name)
        self.font=self.root/'fixture.ttf'
        pen=TTGlyphPen(None)
        pen.moveTo((100,100));pen.lineTo((800,100));pen.lineTo((800,800));pen.lineTo((100,800));pen.closePath()
        glyph=pen.glyph()
        empty=TTGlyphPen(None).glyph()
        fb=FontBuilder(1000,isTTF=True)
        fb.setupGlyphOrder(['.notdef','space','valid','empty'])
        fb.setupCharacterMap({32:'space',ord('天'):'valid',ord('地'):'empty'})
        fb.setupGlyf({'.notdef':empty,'space':empty,'valid':glyph,'empty':empty})
        fb.setupHorizontalMetrics({k:(1000,0) for k in ['.notdef','space','valid','empty']})
        fb.setupHorizontalHeader(ascent=850,descent=-150)
        fb.setupNameTable({'familyName':'Intake Fixture','styleName':'Regular','uniqueFontIdentifier':'IntakeFixture','fullName':'Intake Fixture','psName':'IntakeFixture'})
        fb.setupOS2();fb.setupPost();fb.save(self.font)
    def test_identity_hash(self):
        import hashlib
        b=self.font.read_bytes();d=digest(self.font)
        self.assertEqual(d['bytes'],len(b));self.assertEqual(d['sha256'],hashlib.sha256(b).hexdigest())
        self.assertEqual(d['git_blob'],hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest())
    def test_wrong_hash_fails(self):
        with self.assertRaisesRegex(ValueError,'SHA-256 mismatch'):
            inspect(self.font,0,{'proof':'天'},'0'*64)
    def test_mapped_but_empty_not_covered(self):
        r=inspect(self.font,0,{'proof':'天地玄'})
        v=r['scopes']['proof']
        self.assertEqual(v['cjk_valid'],1);self.assertIn('地',v['invalid']);self.assertIn('玄',v['missing'])
        self.assertNotIn(' ',v['invalid']);self.assertEqual(v['render_probes'],1);self.assertFalse(v['technical_pass'])
        self.assertFalse(r['runtime_enabled']);self.assertTrue(r['license_review_required'])
    def test_license_hash_does_not_grant_rights(self):
        p=self.root/'OFL.txt';p.write_text('fixture only')
        r=inspect(self.font,0,{'proof':'天'},digest(self.font)['sha256'],p)
        self.assertTrue(r['hash_verified']);self.assertEqual(r['license_file']['sha256'],digest(p)['sha256'])
        self.assertFalse(r['runtime_enabled']);self.assertTrue(r['license_review_required'])
    def test_scopes_exact_count(self):
        chars=''.join(chr(0x4e00+i) for i in range(4808))
        r=scopes(chars,'天地');self.assertEqual(len(r['moe']),4808);self.assertEqual(len(r['extended']),13000)
        self.assertTrue(set(chars)<=set(r['extended']))
        with self.assertRaises(ValueError): scopes('天'*4808,'天')
    def test_real_local_noto(self):
        p=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
        if not p.exists():self.skipTest('Noto TTC fixture unavailable')
        r=inspect(p,3,{'proof':'天地玄黃'})
        self.assertTrue(r['scopes']['proof']['technical_pass']);self.assertEqual(r['scopes']['proof']['render_probes'],4)

if __name__=='__main__': unittest.main()
