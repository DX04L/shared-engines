"""Native geometry-only research benchmark, not a semantic decomposition test."""
from pathlib import Path
import json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from component_spacing import fit, apply, split


def render(font,c):
    box=font.getbbox(c);w,h=box[2]-box[0],box[3]-box[1]
    im=Image.new('L',(max(1,w)+16,max(1,h)+16),255)
    ImageDraw.Draw(im).text((8-box[0],8-box[1]),c,font=font,fill=0)
    b=np.asarray(im)<128;yy,xx=np.where(b)
    b=b[yy.min():yy.max()+1,xx.min():xx.max()+1];h,w=b.shape
    scale=132/max(h,w);h,w=max(1,round(h*scale)),max(1,round(w*scale))
    b=cv2.resize(b.astype('uint8'),(w,h),interpolation=cv2.INTER_NEAREST)>0
    out=np.zeros((160,160),bool);y,x=(160-h)//2,(160-w)//2
    out[y:y+h,x:x+w]=b
    return out


def signature(mask):
    a=np.ascontiguousarray(mask,dtype=np.uint8)
    _,_,stats,_=cv2.connectedComponentsWithStats(a,connectivity=8)
    components=int(np.sum(stats[1:,cv2.CC_STAT_AREA]>=6))
    contours,hierarchy=cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    holes=sum(1 for i,c in enumerate(contours) if hierarchy[0,i,3]>=0 and abs(cv2.contourArea(c))>=8) if hierarchy is not None else 0
    return components,holes


def run(base,reference,chars):
    common=set(map(ord,chars))
    for path,index in (base,reference):
        with TTFont(path,fontNumber=index,lazy=True) as tt:common.intersection_update(tt.getBestCmap())
    common=sorted(common)
    chars=''.join(chr(common[i]) for i in np.linspace(0,len(common)-1,384,dtype=int))
    train=''.join(c for i,c in enumerate(chars) if i%3!=2)
    hold=''.join(c for i,c in enumerate(chars) if i%3==2)
    assert not set(train)&set(hold)
    f=ImageFont.truetype(base[0],160,index=base[1]);g=ImageFont.truetype(reference[0],160,index=reference[1])
    a=[render(f,c) for c in train];b=[render(g,c) for c in train]
    profile=fit(train,a,b)
    rows=[]
    def iou(a,b):return float(np.sum(a&b)/max(1,np.sum(a|b)))
    for c in hold:
        a,b=render(f,c),render(g,c);out=apply(a,profile,signature)
        rows.append((iou(a,b),iou(out,b),not np.array_equal(a,out),signature(a)==signature(out)))
    x=np.array(rows);delta=x[:,1]-x[:,0]
    return dict(base=Path(base[0]).name,reference=Path(reference[0]).name,training=len(train),heldout=len(hold),profile=profile,base_iou=float(x[:,0].mean()),styled_iou=float(x[:,1].mean()),changed=int(x[:,2].sum()),improved=int((delta>1e-6).sum()),degraded=int((delta< -1e-6).sum()),topology_failures=int((x[:,3]==0).sum()))


if __name__=='__main__':
    sans=('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',3)
    bold=('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',3)
    serif=('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',3)
    kai=('/usr/share/fonts/truetype/arphic-bkai00mp/bkai00mp.ttf',0)
    chars=Path(__file__).with_name('moe4808.txt').read_text().strip()
    for a,b in [(sans,bold),(sans,serif),(serif,kai)]:print(json.dumps(run(a,b,chars),ensure_ascii=False),flush=True)
