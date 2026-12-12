"""Delivery tests on synthetic glyphs only; no real personal images or cloud calls."""
import base64, http.client, io, json, os, tempfile, threading, unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from font_studio import generate
from local_app import handler

class DeliveryTest(unittest.TestCase):
    def setUp(self):
        path=os.environ.get('FONT_STUDIO_TEST_SANS','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
        if not Path(path).exists(): self.skipTest('Set test font path')
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.d=Path(self.tmp.name);self.sample='永木林森天地';self.extra='春夏秋冬山川日月';self.base=self.d/'base.otf'
        with TTFont(path,fontNumber=3) as font:
            sub=subset.Subsetter();sub.populate(text=self.sample+self.extra);sub.subset(font);font.save(self.base)
        im=Image.new('L',(len(self.sample)*190+20,180),255);draw=ImageDraw.Draw(im);f=ImageFont.truetype(path,130,index=3)
        for i,c in enumerate(self.sample):draw.text((20+i*190,5),c,font=f,fill=0)
        self.photo=self.d/'sample.png';im.save(self.photo)
    def check_font(self,raw):
        with TTFont(io.BytesIO(raw)) as tt:
            actual={chr(cp) for cp in tt.getBestCmap() if 0x3400<=cp<=0x9fff}
            self.assertEqual(actual,set(self.sample+self.extra))
    def test_full_selected_base_scope(self):
        out=self.d/'result.ttf';r=generate(self.photo,self.sample,[(self.base,0)],None,out,guard_topology=True)
        self.assertEqual(r['target_count'],14);self.assertEqual(r['missing'],[])
        self.assertEqual(r['style_full_count']+len(r['style_reduced'])+len(r['style_fallback']),r['inferred_count'])
        self.check_font(out.read_bytes())
    def test_loopback_upload_download(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),handler([],None))
        port=server.server_port;server.RequestHandlerClass=handler([(self.base,0)],None,port)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        boundary='test-boundary-950';b=boundary.encode()
        data=b'--'+b+b'\r\nContent-Disposition: form-data; name="image"; filename="test.png"\r\nContent-Type: image/png\r\n\r\n'+self.photo.read_bytes()+b'\r\n--'+b+b'\r\nContent-Disposition: form-data; name="text"\r\n\r\n'+self.sample.encode()+b'\r\n--'+b+b'--\r\n'
        def req(method,path,headers=None,body=None):
            c=http.client.HTTPConnection('127.0.0.1',port,timeout=30)
            try:
                c.request(method,path,body=body,headers=headers or {});res=c.getresponse();return res.status,res.read()
            finally:c.close()
        self.assertEqual(req('GET','/')[0],200)
        self.assertEqual(req('GET','/',{'Host':'foreign.invalid'})[0],403)
        self.assertEqual(req('POST','/generate',{'Origin':'https://foreign.invalid'},b'x')[0],403)
        status,raw=req('POST','/generate',{'Origin':f'http://127.0.0.1:{port}','Content-Type':f'multipart/form-data; boundary={boundary}'},data)
        self.assertEqual(status,200,raw[:500]);result=json.loads(raw);self.check_font(base64.b64decode(result['font']))
        self.assertEqual(result['report']['missing'],[]);self.assertTrue(set(result['preview'])<=set(self.extra))
if __name__=='__main__': unittest.main()
