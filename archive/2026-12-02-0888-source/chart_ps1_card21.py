"""RGB565 sampling chart for a private US Disc 1 selector comparison."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def chart(stock,old,new,out):
    def frame(path,tag,height):
        return np.fromfile(path/(tag+'-selector.raw'),'<u2').reshape(height,640).astype(int)
    frames = [frame(stock,'A1',480),frame(old,'H1',240),frame(new,'H1',240)]
    plot = Image.new('RGB',(1320,665),'#0c141f')
    draw = ImageDraw.Draw(plot)
    def label(x,y,s,sz=22,color='#eaf2fd',bold=False):
        face = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
        draw.text((x,y),s,font=ImageFont.truetype(face,sz),fill=color)
    label(32,22,'ANOTHER RESOLUTION    /    CONTINUE',17,'#7deacf',True)
    label(32,54,'SLOT  /  baseline comparison',34,bold=True)
    label(957,65,'US Disc 1   ·   2 MiB   ·   Emulator',18,'#b0bfd0')
    for i,(img,title,accent) in enumerate(zip(frames,['Original PS1','R20','R21'],
                                            ['#ffd495','#b4c6dc','#7deacf'])):
        x = 32+i*426
        s = len(img)//240
        label(x,124,title,23,accent,True)
        label(x+300,128,'480i' if not i else '240p',19,accent)
        for top,left,y,w,h in [(172,382,184,66,19),(418,140,174,66,11)]:
            # One square per PS1 source pixel, doubled vertically on 240p.
            data = img[y*s:(y+h)*s,left:left+w]
            rgb = np.stack([(data>>11)*255//31,((data>>5)&63)*255//63,(data&31)*255//31],-1)
            rgb = rgb.repeat(12//s,0).repeat(6,1).astype('uint8')
            plot.paste(Image.fromarray(rgb),(x,top))
        slots = ((img[194*s:202*s,387:425]>>5)&63)>=40
        extents = []
        for a,b in [(0,9),(10,18),(19,29),(30,38)]:
            rows = np.flatnonzero(slots[:,a:b].any(axis=1))
            extents.append((int(rows[0]),int(rows[-1])))
        assert all((a-extents[1][0])==(b-extents[1][1]) for a,b in extents)
        offsets = [j[0]-extents[1][0] for j in extents]
        assert offsets == ([1,0,1,0] if i==1 else [0,0,0,0])
        label(x,566,'S and O one row low' if i==1 else 'Shared baseline',20,accent,True)
    draw.line((32,609,1280,609),fill='#384557',width=1)
    label(32,622,'SLOT 1, SLOT 2 and SELECT    /    Native RGB565 samples    /    Bright stroke threshold ≥ 40 of 63 green levels',18,'#bacadd')
    plot.save(out)


if __name__=='__main__':
    chart(*map(Path,sys.argv[1:]))
