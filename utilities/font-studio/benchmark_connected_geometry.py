"""Known-source diagnostic; no glyph identities supplied to the extractors."""
import json
import random
from collections import Counter
import numpy as np
from fontTools.ttLib import TTFont
from benchmark_geometry_profile import FONTS, pages
from stroke_geometry import extract_geometry
from connected_geometry import extract_connected


def probe(masks):
    groups={};total=Counter()
    for mask in masks:
        a=extract_geometry(mask);b=extract_connected(mask)
        total.update(isolated=a['accepted'],connected=b['accepted'])
        for d in ('horizontal','vertical','down_diagonal','up_diagonal'):
            rows=[r['directions'][d]['median'] for r in b['rows'] if d in r['directions']]
            if len(rows)>=5:groups.setdefault(d,[]).append(np.median(rows,axis=0))
    return dict(total=dict(total),families={d:np.median(v,axis=0).tolist() for d,v in groups.items() if len(v)>=2})


def rank(target,refs):
    common=set(target['families'])
    for p in refs.values():common.intersection_update(p['families'])
    if len(common)<2:return dict(shared=sorted(common),candidate=None,scores={})
    scores={k:float(np.mean([np.mean(abs(np.array(target['families'][d])-p['families'][d])/[.2,.1]) for d in sorted(common)])) for k,p in refs.items()}
    order=sorted(scores,key=scores.get);margin=scores[order[1]]-scores[order[0]]
    return dict(shared=sorted(common),candidate=order[0] if margin>=.10 else None,scores=scores,margin=margin)


def main():
    common=set(range(0x4e00,0xa000))
    for path,face in FONTS.values():
        with TTFont(path,fontNumber=face,lazy=True) as tt:common.intersection_update(tt.getBestCmap())
    chars=list(map(chr,sorted(common)));random.Random(20261215).shuffle(chars)
    train,held=chars[:128],chars[128:256]
    refs={name:probe(pages(train,*args,128)) for name,args in FONTS.items()}
    print('reference',json.dumps(refs),flush=True)
    for size in (128,96,48):
        for name,args in FONTS.items():
            p=probe(pages(held,*args,size))
            print(json.dumps(dict(source=name,size=size,**p,**rank(p,refs))),flush=True)

if __name__=='__main__':main()
