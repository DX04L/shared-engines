"""Font Studio loopback-only UI adapter. No cloud, no persistence."""
import argparse, base64, json, tempfile
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from font_studio import generate, TARGET

HTML='''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Font Studio Pilot</title><style>
:root{color-scheme:light dark;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}body{max-width:680px;margin:44px auto;padding:0 20px}h1{letter-spacing:-.04em;font-size:34px;margin:0}p{line-height:1.6;color:GrayText}section{padding:20px;border:1px solid #8884;border-radius:16px;margin:20px 0}label{display:block;font-weight:600;margin:12px 0 6px}input,button{font:inherit;box-sizing:border-box}input[type=text]{width:100%;border:1px solid #8886;border-radius:9px;padding:11px;background:transparent}button,a.download{display:inline-block;border:0;border-radius:10px;background:#0069d9;color:white;padding:12px 20px;text-decoration:none;font-weight:600;cursor:pointer}button:disabled{opacity:.5}img{max-width:100%;max-height:200px;display:none;margin-top:14px}#preview{font-size:30px;line-height:1.65;overflow-wrap:anywhere}pre{white-space:pre-wrap;word-break:break-word;font-size:12px;color:GrayText}#status{white-space:pre-wrap}</style>
<h1>Font Studio <small style="font-size:14px;color:GrayText">Pilot 0.4</small></h1><p>將一張手寫照片轉換成測試字體。影像只在你的本機處理。</p>
<form id="form"><section><label for="image">1. 上傳文字照片</label><input required type="file" accept="image/*" id="image" name="image"><img id="thumb" alt="樣本照片"><p>請先使用背景乾淨、水平排列且字與字之間留白的照片。</p><label for="text">2. 確認文字（選填）</label><input id="text" name="text" type="text" placeholder="留白則使用本機繁體 OCR"><label for="name">字體名稱</label><input id="name" name="name" type="text" value="Font Studio Pilot" maxlength="80"></section><button id="go">分析並生成字體</button></form>
<p id="status" role="status"></p><section id="result" hidden><h2>生成結果</h2><p id="counts"></p><div id="preview"></div><p>以下為本機產生的測試字體，不代表已完成筆跡還原。</p><a class="download" id="download" download="FontStudioPilot.ttf">下載測試 TTF</a><details><summary>分析報告</summary><pre id="report"></pre></details></section>
<script>const $=id=>document.getElementById(id);let imageURL,fontURL,face;$('image').onchange=()=>{if(imageURL)URL.revokeObjectURL(imageURL);const f=$('image').files[0];if(f){imageURL=URL.createObjectURL(f);$('thumb').src=imageURL;$('thumb').style.display='block'}};$('form').onsubmit=async e=>{e.preventDefault();$('go').disabled=true;$('result').hidden=true;$('status').textContent='正在分析骨架並生成字體…';try{const res=await fetch('/generate',{method:'POST',body:new FormData(e.target)}),data=await res.json();if(!res.ok)throw Error(data.error);if(face)document.fonts.delete(face);if(fontURL)URL.revokeObjectURL(fontURL);const bytes=Uint8Array.from(atob(data.font),x=>x.charCodeAt(0));fontURL=URL.createObjectURL(new Blob([bytes],{type:'font/ttf'}));face=await new FontFace('PilotPreview','url('+fontURL+')').load();document.fonts.add(face);$('preview').style.fontFamily='PilotPreview';$('preview').textContent=data.preview;$('counts').textContent='原始樣本 '+data.report.direct_count+' 字・推算 '+data.report.inferred_count+' 字・缺字 '+data.report.missing.length+' 字';$('report').textContent=JSON.stringify(data.report,null,2);$('download').href=fontURL;$('result').hidden=false;$('status').textContent='測試字體已生成。'}catch(err){$('status').textContent=err.message}finally{$('go').disabled=false}};</script></html>'''

def handler(candidates,target,port=8765,guard_topology=False):
    allowed_hosts={f'127.0.0.1:{port}',f'localhost:{port}'}
    class Handler(BaseHTTPRequestHandler):
        def send(self,status,body,content_type):
            self.send_response(status)
            self.send_header('Content-Type',content_type)
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.end_headers()
            self.wfile.write(body)
        def do_GET(self):
            if self.headers.get('Host') not in allowed_hosts:
                return self.send(403,b'Local host required','text/plain')
            if self.path=='/': self.send(200,HTML.encode(),'text/html; charset=utf-8')
            else: self.send(404,b'Not found','text/plain')
        def do_POST(self):
            if self.path!='/generate': return self.send(404,b'Not found','text/plain')
            try:
                host=self.headers.get('Host')
                if host not in allowed_hosts or self.headers.get('Origin')!=f'http://{host}' or self.headers.get('Sec-Fetch-Site')=='cross-site':
                    return self.send(403,b'Local same-origin request required','text/plain')
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=15*1024*1024: raise ValueError('Image limit: 15 MB')
                header=self.headers.get('Content-Type','')
                if not header.startswith('multipart/form-data;'): raise ValueError('Expected a photo upload')
                raw=self.rfile.read(length)
                msg=BytesParser(policy=default).parsebytes(('Content-Type: '+header+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+raw)
                fields={part.get_param('name',header='content-disposition'):part.get_payload(decode=True) for part in msg.iter_parts()}
                if not fields.get('image'): raise ValueError('Please select an image')
                text=fields.get('text',b'').decode('utf-8')
                name=fields.get('name',b'Font Studio Pilot').decode('utf-8')[:80] or 'Font Studio Pilot'
                with tempfile.TemporaryDirectory() as tmp:
                    source=Path(tmp)/'sample'; source.write_bytes(fields['image']); output=Path(tmp)/'result.ttf'
                    r=generate(source,text,candidates,target,output,name,guard_topology=guard_topology)
                    from fontTools.ttLib import TTFont
                    with TTFont(output) as tt: cmap=tt.getBestCmap()
                    preview=''.join(c for c in dict.fromkeys(TARGET if target is None else target) if ord(c) in cmap and c not in r['sample_text'])[:40]
                    if not preview: preview=''.join(chr(cp) for cp in cmap if 0x3400<=cp<=0x9fff and chr(cp) not in r['sample_text'])[:40] or r['sample_text']
                    data={'report':r,'preview':preview,'font':base64.b64encode(output.read_bytes()).decode('ascii')}
                self.send(200,json.dumps(data,ensure_ascii=False).encode(),'application/json; charset=utf-8')
            except Exception as e:
                self.send(400,json.dumps({'error':str(e)},ensure_ascii=False).encode(),'application/json; charset=utf-8')
    return Handler

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--base',action='append',required=True,help='FONT_PATH or FONT_PATH::TTC_FACE_INDEX')
    p.add_argument('--port',type=int,default=8765)
    charset=p.add_mutually_exclusive_group()
    charset.add_argument('--all-cjk',action='store_true')
    charset.add_argument('--target-file')
    p.add_argument('--guard-topology',action='store_true')
    a=p.parse_args(); candidates=[]
    for v in a.base:
        path,sep,index=v.rpartition('::')
        candidates.append((path,int(index)) if sep else (v,0))
    target=None if a.all_cjk else Path(a.target_file).read_text(encoding='utf-8') if a.target_file else TARGET
    if target is not None:
        import re
        target=''.join(re.findall(r'[\u3400-\u9fff]',target))
    print(f'Open http://127.0.0.1:{a.port}')
    ThreadingHTTPServer(('127.0.0.1',a.port),handler(candidates,target,a.port,a.guard_topology)).serve_forever()
if __name__=='__main__': main()
