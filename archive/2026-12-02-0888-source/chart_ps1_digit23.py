"""Integer enlargements of directly recorded Disc 1 Status panels."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw
from reel_ps1_21 import lut,face,PALE,COOL,WARM,EDGE,DIM


def chart(stock,prior,current,out):
    page=Image.new('RGB',(1440,1296),'#09121d')
    d=ImageDraw.Draw(page)
    def text(x,y,label,n,c=PALE,anchor='lm'):
        d.text((x,y),label,font=face(n),fill=c,anchor=anchor)
    text(34,42,'CHRONO CROSS',34)
    text(320,42,'Another Resolution',34,COOL)
    text(1406,42,'Status  /  Serge',33,anchor='rm')
    d.line((34,86,1406,86),fill=EDGE,width=2)
    for i,(label,color,folder,key,s) in enumerate([('PS1',WARM,stock,'A1',2),
                                                    ('R22',DIM,prior,'G2',1),
                                                    ('R23',COOL,current,'G2',1)]):
        frame=np.fromfile(folder/(key+'-status.raw'),'<u2').reshape(240*s,512)
        def crop(x,y,w,h):
            return Image.fromarray(lut[frame[y*s:(y+h)*s,x:x+w]])
        y=122+i*291
        d.rectangle((34,y+80,40,y+166),fill=color)
        text(57,y+99,label,37,color)
        text(57,y+149,'480i' if i==0 else '240p',26,DIM)
        pane=crop(42,52,176,25)
        page.paste(pane.resize((1232,250),Image.Resampling.NEAREST),(174,y))
        # The lower panel isolates native digit pairs with neighboring
        # background only. The actual game text is never typeset.
        x=34+i*466
        text(x+220,1019,label,29,color,'mm')
        for j,xx in enumerate((82,138)):
            tile=crop(xx-2,53,19,8)
            page.paste(tile.resize((209,144),Image.Resampling.NEAREST),(x+j*231,1053))
    d.line((34,979,1406,979),fill=EDGE,width=2)
    d.line((34,1227,1406,1227),fill=EDGE,width=2)
    text(34,1260,'STR 26   /   ACC 87',25)
    text(1406,1260,'Disc 1   ·   PCSX-ReARMed   ·   2 MiB',24,DIM,'rm')
    page.save(out)


if __name__=='__main__':
    chart(*map(Path,sys.argv[1:]))
