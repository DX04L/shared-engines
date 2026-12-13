"""Native end-to-end Font Studio v0.5 smoke test. No external image upload.

Usage: python native_v05_smoke.py --base FONT --face 3 --scope proof|moe|extended
"""
import argparse
import json
import tempfile
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from font_studio import TARGET, generate
from page_samples import generate_pages
from repertoire import repertoire, EXTRA

def run(base, face, scope):
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        font=ImageFont.truetype(base,64,index=face)
        pages=[]; rows=[]
        for i,chars in enumerate(['天地玄黃','宇宙洪荒']):
            image=Image.new('L',(360,360),235)
            draw=ImageDraw.Draw(image)
            for j,c in enumerate(chars):
                x,y=(15,15+j*84) if i==0 else (15+j*84,15)
                draw.text((x+4,y+1),c,font=font,fill=10)
                rows.append(dict(char=c,page=i,box=[x,y,x+80,y+84]))
            p=root/f'page-{i}.png'; image.save(p); pages.append(p)
        rows.append(dict(char='月',page=0,box=[-1,0,20,20]))
        target=TARGET+'春夏秋冬山川日月手寫字體' if scope=='proof' else repertoire(scope)
        out=root/'proof.ttf'
        start=time.monotonic()
        r=generate_pages(pages,rows,[(base,face)],target,out,'FS Native Smoke')
        assert not r['invalid'] and not r['missing'] and r['coverage']==1
        assert r['sample_count']==8 and len(r['rejected_samples'])==1
        with TTFont(out) as f:
            assert all(ord(c) in f.getBestCmap() for c in target+EXTRA)
        image=Image.new('L',(900,100),255)
        ImageDraw.Draw(image).text((0,0),'天地玄黃春夏秋冬山川日月 ABC 123。',font=ImageFont.truetype(out,40),fill=0)
        assert image.getextrema()[0]==0
        print(json.dumps(dict(scope=scope,target=r['target_count'],direct=r['direct_count'],inferred=r['inferred_count'],missing=len(r['missing']),invalid=len(r['invalid']),coverage=r['coverage'],fallback=len(r['style_fallback']),reduced=len(r['style_reduced']),seconds=round(time.monotonic()-start,2)),ensure_ascii=False))
        legacy=root/'legacy.png'
        image=Image.new('L',(700,100),255)
        draw=ImageDraw.Draw(image)
        for i,c in enumerate('春夏秋冬山川日月'):
            draw.text((8+i*86,4),c,font=font,fill=0)
        image.save(legacy)
        old=generate(legacy,'春夏秋冬山川日月',[(base,face)],'春夏秋冬山川日月天地玄黃',root/'legacy.ttf','FS Legacy Smoke',True,True)
        assert not old['invalid'] and not old['missing'] and old['direct_count']==8

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--base',required=True)
    p.add_argument('--face',type=int,default=0)
    p.add_argument('--scope',choices=['proof','moe','extended'],default='proof')
    a=p.parse_args()
    run(a.base,a.face,a.scope)
