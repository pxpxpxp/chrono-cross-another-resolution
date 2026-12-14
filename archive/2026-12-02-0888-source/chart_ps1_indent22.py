"""Make an exact comparison sheet from unmodified RGB565 menu samples."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw
from reel_ps1_21 import lut, face, PALE, DIM, WARM, COOL, EDGE, mono

def chart(root,output):
    im=Image.new('RGB',(1280,1520),'#09121d')
    d=ImageDraw.Draw(im)
    def text(x,y,t,n=30,c=PALE,anchor='lm',num=False):
        d.text((x,y),t,font=mono if num else face(n),fill=c,anchor=anchor)
    text(38,46,'CHRONO CROSS',36)
    text(343,46,'Another Resolution',36,COOL)
    text(1242,46,'Key Items',32,PALE,'rm')
    d.line((38,89,1242,89),EDGE,2)
    for label,number,top,lines,starts in [
            ('Einlanzer',6,136,42,[246,242,246]),
            ('Medical Book',51,1015,18,[266,291,266])]:
        text(38,top,label,37)
        text(1242,top,'Description' if number==6 else 'Heading',27,DIM,'rm')
        for i,(run,tag,name,c) in enumerate([('B','A1','PS1',WARM),('B','R2','R21',DIM),('C','R2','R22',COOL)]):
            y=top+41+i*(lines*6+20)
            frame=np.fromfile(root/run/'items'/'trace'/f'{tag}-item{number:02d}.raw','<u2').reshape(-1,512)
            m=frame.shape[0]//240
            assert m==(2 if i==0 else 1)
            clip=frame[171*m:(171+lines)*m,238:494]
            im.paste(Image.fromarray(lut[clip]).resize((1024,lines*6),Image.Resampling.NEAREST),(218,y))
            mid=y+lines*3
            d.rectangle((38,mid-31,43,mid+32),fill=c)
            text(62,mid-17,name,32,c)
            text(62,mid+21,f'X {starts[i]}',c=DIM,num=True)
            # Registration mark is outside the actual screenshot.
            mark=218+4*(starts[0]-238)
            d.polygon(((mark-6,y-11),(mark+6,y-11),(mark,y-3)),fill=WARM)
    d.line((38,1445,1242,1445),EDGE,2)
    text(38,1482,'PS1 480i   /   R21 and R22 240p',25,DIM)
    text(1242,1482,'Disc 1   ·   2 MiB   ·   PCSX-ReARMed   ·   Test inventory',23,DIM,'rm')
    im.save(output)

if __name__=='__main__':
    chart(*map(Path,sys.argv[1:]))
