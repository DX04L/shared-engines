"""Reproducible held-out style benchmark on digital font faces, not handwriting acceptance."""
import argparse, json, os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from scipy.ndimage import distance_transform_edt
from skimage.morphology import skeletonize
import alignment, shape_style, stroke_style, topology_guard
import stroke_registration_v2 as v2

TRAIN='天地玄黃宇宙洪荒日月盈昃辰宿列張寒來暑往秋收冬藏閏餘成歲律呂調陽'
HOLDOUT='雲騰致雨露結為霜金生麗水玉出崑岡劍號巨闕珠稱夜光果珍菜重芥薑海鹹'

def render(font,c):
    box=font.getbbox(c); w,h=box[2]-box[0],box[3]-box[1]
    im=Image.new('L',(max(1,w)+16,max(1,h)+16),255)
    ImageDraw.Draw(im).text((8-box[0],8-box[1]),c,font=font,fill=0)
    a=np.asarray(im)<128; yy,xx=np.where(a)
    a=a[yy.min():yy.max()+1,xx.min():xx.max()+1]; h,w=a.shape
    factor=132/max(h,w); h,w=max(1,round(h*factor)),max(1,round(w*factor))
    a=cv2.resize(a.astype('uint8'),(w,h),interpolation=cv2.INTER_NEAREST)>0
    out=np.zeros((160,160),bool); y,x=(160-h)//2,(160-w)//2; out[y:y+h,x:x+w]=a
    return out

def distance(a,b):
    a=skeletonize(a); b=skeletonize(b)
    if not a.any() or not b.any(): return 160.
    return float((distance_transform_edt(~a)[b].mean()+distance_transform_edt(~b)[a].mean())/2)

def iou(a,b): return float(np.sum(a&b)/max(1,np.sum(a|b)))

def run(base,reference,base_face=0,reference_face=0):
    assert not set(TRAIN)&set(HOLDOUT)
    for path,index in [(base,base_face),(reference,reference_face)]:
        with TTFont(path,fontNumber=index,lazy=True) as tt:
            missing=[c for c in TRAIN+HOLDOUT if ord(c) not in tt.getBestCmap()]
            if missing: raise ValueError('Missing benchmark characters: '+''.join(missing))
    f=ImageFont.truetype(base,160,index=base_face); t=ImageFont.truetype(reference,160,index=reference_face)
    bases=[render(f,c) for c in TRAIN]; samples=[render(t,c) for c in TRAIN]
    shape=shape_style.fit(samples,bases); warped=[shape_style.warp(b,shape['shear']) for b in bases]
    profile=stroke_style.fit(samples,warped)
    ap=alignment.validated(TRAIN,warped,samples,distance); ap['family_scheme']='v1'
    previous=alignment.strokes
    try:
        alignment.strokes=v2; alt=alignment.validated(TRAIN,warped,samples,distance)
    finally: alignment.strokes=previous
    if alt.get('enabled') and (not ap.get('enabled') or alt.get('validation_gain',0)>ap.get('validation_gain',0)+.02):
        ap=alt; ap['family_scheme']='v2'
    rows=[]
    for c in HOLDOUT:
        b=render(f,c); tmask=render(t,c); field=None
        if ap['enabled']:
            if ap['family_scheme']=='v2':
                lines=alignment.guides(c)
                if lines and ap.get('families'): field=v2.local_field(lines,ap['families'])
            else: field=alignment.guide_field(c,ap)
        out,strength=topology_guard.guarded_apply(b,dict(shape,alignment=dict(ap,local=field)),profile)
        rows.append(dict(char=c,base_iou=iou(b,tmask),styled_iou=iou(out,tmask),base_distance=distance(b,tmask),styled_distance=distance(out,tmask),strength=strength,topology_ok=topology_guard.signature(b)==topology_guard.signature(out)))
    def avg(key): return float(np.mean([r[key] for r in rows]))
    return dict(base=Path(base).name,reference=Path(reference).name,training=len(TRAIN),held_out=len(rows),guide_supported_training=sum(alignment.guides(c) is not None for c in TRAIN),scheme=ap['family_scheme'],alignment_enabled=ap['enabled'],base_iou=avg('base_iou'),styled_iou=avg('styled_iou'),base_distance=avg('base_distance'),styled_distance=avg('styled_distance'),improved_iou=sum(r['styled_iou']>r['base_iou']+1e-6 for r in rows),degraded_iou=sum(r['styled_iou']<r['base_iou']-1e-6 for r in rows),fallback=sum(r['strength']==0 for r in rows),reduced=sum(0<r['strength']<1 for r in rows),topology_failures=sum(not r['topology_ok'] for r in rows),rows=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--reference',required=True);p.add_argument('--base-face',type=int,default=0);p.add_argument('--reference-face',type=int,default=0);p.add_argument('--output')
    a=p.parse_args(); result=run(a.base,a.reference,a.base_face,a.reference_face); data=json.dumps(result,ensure_ascii=False,indent=2)
    if a.output: Path(a.output).write_text(data,encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False))
