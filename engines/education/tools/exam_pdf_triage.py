#!/usr/bin/env python3
"""Local PDF preflight; candidate flags only, never marks an answer verified."""
import argparse, hashlib, json, re
from pathlib import Path
import fitz

CJK = re.compile(r'[\u3400-\u9fff]')
QUESTION = re.compile(r'^\s*(?:[（(][^）)\n]{0,5}[）)]\s*)?(\d{1,3})[.、．)）]')
SECTION = re.compile(r'([一二三四五六七八九十]+)[、．.]\s*([^\n]{0,24}(?:題|問題|評量))')

def inspect(path, cache=None, render=None):
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    record={'title':path.name,'bytes':path.stat().st_size,'sha256':digest,'pages':[]}
    if cache: cache.mkdir(parents=True, exist_ok=True)
    if render: render.mkdir(parents=True, exist_ok=True)
    try:
        with fitz.open(path) as doc:
            for i,page in enumerate(doc,1):
                t=page.get_text('text',sort=True)
                cjk=len(CJK.findall(t)); n=len(re.sub(r'\s','',t)); bad=t.count('\ufffd')+t.count('\x00')
                q=[int(m.group(1)) for line in t.splitlines() if (m:=QUESTION.match(line))]
                images=len(page.get_image_info()); vectors=len(page.get_drawings())
                flag='text-candidate' if cjk>=80 and bad/max(n,1)<.02 else 'visual-first'
                p={'page':i,'textChars':n,'cjkChars':cjk,'replacementChars':bad,'imageCount':images,'drawingCount':vectors,'numberedLineCandidates':len(q),'sections':[m.group(1)+'、'+m.group(2).strip() for m in SECTION.finditer(t)][:12],'route':flag,'needsLayoutReview':bool(images or vectors>20)}
                record['pages'].append(p)
                if cache: (cache/f'{digest}-p{i:02d}.txt').write_text(t,encoding='utf-8')
                if render and flag=='visual-first': page.get_pixmap(matrix=fitz.Matrix(1.7,1.7),alpha=False).save(render/f'{digest}-p{i:02d}.png')
        record['status']='visual-first' if any(p['route']=='visual-first' for p in record['pages']) else 'text-candidate'
    except Exception as e: record.update(status='read-blocked',error=str(e))
    return record

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('files',nargs='+',type=Path);ap.add_argument('--cache',type=Path);ap.add_argument('--render',type=Path);args=ap.parse_args()
    print(json.dumps([inspect(p,args.cache,args.render) for p in args.files],ensure_ascii=False,indent=2))
