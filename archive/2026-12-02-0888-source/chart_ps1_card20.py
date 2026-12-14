"""RGB565 sampling chart for a private US Disc 1 selector comparison."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def chart(stock,old,new,out):
    def frame(path,tag,height):
        return np.fromfile(path/(tag+'-selector.raw'),'<u2').reshape(height,640).astype(int)
    frames = [frame(stock,'A1',480),frame(old,'H1',240),frame(new,'H1',240)]
    plot = Image.new('RGB',(1320,565),'#0c141f')
    draw = ImageDraw.Draw(plot)
    def label(x,y,s,sz=22,color='#eaf2fd',bold=False):
        face = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
        draw.text((x,y),s,font=ImageFont.truetype(face,sz),fill=color)
    label(32,22,'ANOTHER RESOLUTION    /    CONTINUE',17,'#7deacf',True)
    label(32,54,'Memory card lettering',34,bold=True)
    label(957,65,'US Disc 1   ·   2 MiB   ·   Emulator',18,'#b0bfd0')
    for i,(img,title,accent) in enumerate(zip(frames,['Original PS1','R19','R20'],
                                            ['#ffd495','#b4c6dc','#7deacf'])):
        x = 32+i*426
        s = len(img)//240
        label(x,124,title,23,accent,True)
        label(x+300,128,'480i' if not i else '240p',19,accent)
        for top,left,y,w,h in [(172,140,174,66,11),(316,382,193,66,10)]:
            # One square per PS1 source pixel, doubled vertically on 240p.
            data = img[y*s:(y+h)*s,left:left+w]
            rgb = np.stack([(data>>11)*255//31,((data>>5)&63)*255//63,(data&31)*255//31],-1)
            rgb = rgb.repeat(12//s,0).repeat(6,1).astype('uint8')
            plot.paste(Image.fromarray(rgb),(x,top))
        row = ((img[183*s-1]>>5)&63)>=40
        feet = [int(row[a:b].sum()) for a,b in ((156,164),(165,173))]
        assert feet==([2,1] if i==1 else [7,6])
        label(x,449,'E    '+str(feet[0])+' px       L    '+str(feet[1])+' px',22,accent,True)
    draw.line((32,493,1280,493),fill='#384557',width=1)
    label(32,514,'Bright pixels on the bottom row of E and L in SELECT   ·   Green ≥ 40/63   ·   Captured RGB565',19,'#bacadd')
    plot.save(out)


if __name__=='__main__':
    chart(*map(Path,sys.argv[1:]))
