#!/usr/bin/env python3
"""Local PDF preflight; candidate flags only, never marks an answer verified."""
import argparse, json, re, sys
from pathlib import Path
import fitz

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pdf"))
from pdf_core import sha256_file, native_text, page_features, render_page

CJK = re.compile(r'[\u3400-\u9fff]')
QUESTION = re.compile(r'^\s*(?:[（(][^）)\n]{0,5}[）)]\s*)?(\d{1,3})[.、．)）]')
SECTION = re.compile(r'([一二三四五六七八九十]+)[、．.]\s*([^\n]{0,24}(?:題|問題|評量))')

def inspect(path, cache=None, render=None):
    digest=sha256_file(path)
    record={'title':path.name,'bytes':path.stat().st_size,'sha256':digest,'pages':[]}
    if cache: cache.mkdir(parents=True, exist_ok=True)
    if render: render.mkdir(parents=True, exist_ok=True)
    try:
        with fitz.open(path) as doc:
            for i,page in enumerate(doc,1):
                t=native_text(page)
                cjk=len(CJK.findall(t)); n=len(re.sub(r'\s','',t)); bad=t.count('\ufffd')+t.count('\x00')
                q=[int(m.group(1)) for line in t.splitlines() if (m:=QUESTION.match(line))]
                features=page_features(page); images=features["imageCount"]; vectors=features["drawingCount"]
                flag='text-candidate' if cjk>=80 and bad/max(n,1)<.02 else 'visual-first'
                p={'page':i,'textChars':n,'cjkChars':cjk,'replacementChars':bad,'imageCount':images,'drawingCount':vectors,'numberedLineCandidates':len(q),'sections':[m.group(1)+'、'+m.group(2).strip() for m in SECTION.finditer(t)][:12],'route':flag,'needsLayoutReview':bool(images or vectors>20)}
                record['pages'].append(p)
                if cache: (cache/f'{digest}-p{i:02d}.txt').write_text(t,encoding='utf-8')
                if render and flag=='visual-first': render_page(page, render/f'{digest}-p{i:02d}.png', scale=1.7)
        record['status']='visual-first' if any(p['route']=='visual-first' for p in record['pages']) else 'text-candidate'
    except Exception as e: record.update(status='read-blocked',error=str(e))
    return record

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('files',nargs='+',type=Path);ap.add_argument('--cache',type=Path);ap.add_argument('--render',type=Path);args=ap.parse_args()
    print(json.dumps([inspect(p,args.cache,args.render) for p in args.files],ensure_ascii=False,indent=2))
