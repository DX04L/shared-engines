"""Synthetic CJK volume test, not official Taiwan standard character list."""
import argparse, tempfile, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from font_studio import generate

def main():
    p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--face',type=int,default=3);p.add_argument('--count',type=int,default=4808);a=p.parse_args()
    sample='永木林森天地'
    with TTFont(a.base,fontNumber=a.face,lazy=True) as tt:
        available=[chr(c) for c in sorted(tt.getBestCmap()) if 0x4e00<=c<=0x9fff and chr(c) not in sample]
    count=a.count-len(sample)
    if not 0<count<=len(available): raise ValueError('Invalid target count')
    target=sample+''.join(available[i*len(available)//count] for i in range(count))
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp);im=Image.new('L',(len(sample)*190+20,180),255);f=ImageFont.truetype(a.base,130,index=a.face);draw=ImageDraw.Draw(im)
        for i,c in enumerate(sample):draw.text((20+i*190,5),c,font=f,fill=0,stroke_width=2)
        im.save(d/'sample.png');out=d/'pilot.ttf';start=time.monotonic()
        report=generate(d/'sample.png',sample,[(a.base,a.face)],target,out)
        with TTFont(out) as tt:
            cmap=tt.getBestCmap(); missing=[c for c in target if ord(c) not in cmap];empty=[c for c in target if ord(c) in cmap and tt['glyf'][cmap[ord(c)]].numberOfContours<=0]
        assert not missing and not empty and not report['missing'],(missing,empty,report['missing'])
        print({'target':len(target),'direct':report['direct_count'],'inferred':report['inferred_count'],'missing':len(missing),'empty':len(empty),'bytes':out.stat().st_size,'seconds':round(time.monotonic()-start,2),'scope':'evenly sampled base-font CJK glyphs, NOT official MOE set'})
if __name__=='__main__':main()
