"""Native digital-font research comparison, disjoint training glyphs and holdouts.
Run with contour_style.py from candidate branch (cad560824987d731d4a3e0020cbf227fcd5d123d).
No photo input, OCR, full generation or automatic runtime selection.
"""
import argparse
import json
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from unlabelled_style import profile, width_transfer
import stroke_style
import contour_style

TRAIN = '一二三人八入大木小川心六七十上下中山水火天太犬文方王玉主土士工千干午牛羊米半不本末未禾女又寸石月日白目自田口四回因由申甲里立生正止北比此少步夕多外竹林森永丁可才子了'
HOLDOUT = '明信好春秋冬東西南雨雪風雲電花草茶鳥魚馬羊門開關道遠近海湖河清江城國園書畫詩語言說讀寫愛樂家安平光星'


def render(font, ch):
    im = Image.new('L',(192,192)); d = ImageDraw.Draw(im)
    d.text((16,16), ch, font=font, fill=255, anchor='lt')
    return np.asarray(im)>127


def pages(masks):
    for i in range(0,len(masks),16):
        p = np.zeros((768,768),bool)
        for j, m in enumerate(masks[i:i+16]):
            y,x = divmod(j,4); p[y*192:(y+1)*192,x*192:(x+1)*192]=m
        yield p,160


def signature(mask):
    a=np.ascontiguousarray(mask,dtype=np.uint8)
    _,_,stats,_=cv2.connectedComponentsWithStats(a,connectivity=8)
    components=int(np.sum(stats[1:,cv2.CC_STAT_AREA]>=6))
    contours,hierarchy=cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    holes=sum(1 for i,c in enumerate(contours) if hierarchy[0,i,3]>=0 and abs(cv2.contourArea(c))>=8) if hierarchy is not None else 0
    return components,holes


def run(base, target, base_face=3, target_face=3):
    train=list(dict.fromkeys(TRAIN)); holdout=[c for c in dict.fromkeys(HOLDOUT) if c not in train]
    b,t=[ImageFont.truetype(f,160,index=i) for f,i in [(base,base_face),(target,target_face)]]
    bases=[render(b,c) for c in train]; samples=[render(t,c) for c in train]
    bp=profile(pages(bases)); tp=profile(pages(samples))
    p=width_transfer(tp,bp); paired=stroke_style.fit(samples,bases)
    rows=[]
    for c in holdout:
        a,z=render(b,c),render(t,c)
        u=contour_style._guard(a,p,contour_style.apply,signature)
        v=contour_style._guard(a,paired,contour_style.apply,signature)
        rows.append([contour_style._iou(a,z),contour_style._iou(u,z),contour_style._iou(v,z),np.array_equal(a,u),signature(a)!=signature(u)])
    r=np.asarray(rows)
    return dict(training=len(train),held_out=len(holdout),base_paths=bp['accepted'],target_paths=tp['accepted'],ratios=p['ratios'],shared_strata=p['shared_strata'],base_iou=float(r[:,0].mean()),unlabelled_iou=float(r[:,1].mean()),paired_iou=float(r[:,2].mean()),unchanged=int(r[:,3].sum()),topology_failures=int(r[:,4].sum()))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('target');p.add_argument('--base-face',type=int,default=3);p.add_argument('--target-face',type=int,default=3);a=p.parse_args()
    print(json.dumps(run(a.base,a.target,a.base_face,a.target_face),indent=2))
