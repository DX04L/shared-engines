"""Offline known-source digital-font diagnostic, no OCR or glyph pairs in profile."""
import json, random
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
import numpy as np
from geometry_profile import profile,compare

FONTS={
    'sans':('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',3),
    'serif':('/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc',3),
    'kai':('/usr/share/fonts/truetype/arphic-bkai00mp/bkai00mp.ttf',0),
}


def pages(chars,path,face,size):
    f=ImageFont.truetype(path,size,index=face);cell=size+24
    for start in range(0,len(chars),64):
        im=Image.new('L',(8*cell,8*cell),255);d=ImageDraw.Draw(im)
        for i,c in enumerate(chars[start:start+64]):
            x=(i%8)*cell;y=(i//8)*cell;l,t,r,b=f.getbbox(c)
            d.text((x+(cell-r+l)//2-l,y+(cell-b+t)//2-t),c,font=f,fill=0)
        yield np.asarray(im)<128


def main():
    common=set(range(0x4e00,0xa000))
    for path,face in FONTS.values():
        with TTFont(path,fontNumber=face,lazy=True) as tt:common.intersection_update(tt.getBestCmap())
    chars=list(map(chr,sorted(common)));random.Random(20261214).shuffle(chars)
    training,held=chars[:192],chars[192:384]
    refs={name:profile(pages(training,*args,128)) for name,args in FONTS.items()}
    print('reference',json.dumps({k:{'accepted':v['accepted'],'families':list(v['families'])} for k,v in refs.items()}),flush=True)
    for size in (128,96,48):
        for name,args in FONTS.items():
            p=profile(pages(held,*args,size));result=compare(p,refs)
            print(json.dumps(dict(source=name,size=size,accepted=p['accepted'],families=list(p['families']),**result)),flush=True)

if __name__=='__main__':main()
