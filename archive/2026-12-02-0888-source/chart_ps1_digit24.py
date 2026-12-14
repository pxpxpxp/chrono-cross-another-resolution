"""Lossless Status detail and 4:3 in-menu comparison from private Disc 1 captures."""
from pathlib import Path
import sys
import subprocess as sp

import numpy as np
from PIL import Image,ImageDraw

from reel_ps1_21 import PALE,COOL,WARM,DIM,EDGE,lut,face,head,sub,mini,mono

LABELS=(('PS1','480i',WARM),('R23','240p',DIM),('R24','240p',COOL))
BG='#09121d'
SHOTS=(('serge','Status   /   Serge','MAG. and M.RES.',154,213),
       ('kid','Status   /   Kid','ACC. and AGL.',99,155),
       ('armor','Status   /   Serge','STR. and RES.',46,102))


def chart(stock,prior,current,out):
    page=Image.new('RGB',(1060,1580),BG)
    d=ImageDraw.Draw(page)
    bold=face(35)
    d.text((26,44),'CHRONO CROSS',font=head,fill=PALE,anchor='lm')
    d.text((310,44),'Another Resolution',font=head,fill=COOL,anchor='lm')
    d.text((1034,44),'Status',font=bold,fill=PALE,anchor='rm')
    d.line((26,86,1034,86),fill=EDGE,width=2)
    for j,(scene,name) in enumerate((('status','Serge'),('kid','Kid'))):
        start=94+708*j
        d.text((26,start+32),name,font=sub,fill=PALE,anchor='lm')
        d.line((144,start+34,1034,start+34),fill=EDGE,width=2)
        for i,(label,mode,color) in enumerate(LABELS):
            folder,key,s=[(stock,'A1',2),(prior,'G2',1),(current,'G2',1)][i]
            data=np.fromfile(folder/f'{key}-{scene}.raw','<u2').reshape(240*s,512)
            strip=Image.fromarray(lut[data[52*s:77*s,42:218]])
            y=start+66+i*214
            d.rectangle((26,y+56,31,y+143),fill=color)
            d.text((47,y+82),label,font=bold,fill=color,anchor='lm')
            d.text((47,y+124),mode,font=mono,fill=DIM,anchor='lm')
            page.paste(strip.resize((880,200),Image.Resampling.NEAREST),(154,y))
    d.line((26,1516,1034,1516),fill=EDGE,width=2)
    d.text((26,1548),'US Disc 1   /   PCSX-ReARMed   /   2 MiB',font=mini,fill=DIM,anchor='lm')
    d.text((1034,1548),'Native pixel detail',font=mini,fill=DIM,anchor='rm')
    page.save(out)


def frames(stock,prev,work):
    for i,(key,scene,focus,left,right) in enumerate(SHOTS):
        canvas=Image.new('RGB',(1920,1080),BG)
        d=ImageDraw.Draw(canvas)
        d.text((36,42),'CHRONO CROSS',font=head,fill=PALE,anchor='lm')
        d.text((322,42),'Another Resolution',font=head,fill=COOL,anchor='lm')
        d.text((1728,42),scene,font=head,fill=PALE,anchor='rm')
        d.text((1884,42),f'0{i+1} / 03',font=mono,fill=DIM,anchor='rm')
        d.line((36,78,1884,78),fill=EDGE,width=2)
        d.text((960,634),focus,font=sub,fill=PALE,anchor='mm')
        d.line((36,635,755,635),fill=EDGE,width=2)
        d.line((1165,635,1884,635),fill=EDGE,width=2)
        d.text((36,1037),'US Disc 1   /   PCSX-ReARMed   /   2 MiB',font=mini,fill=DIM,anchor='lm')
        d.text((1884,1037),'Matched detail   /   10× horizontal',font=mini,fill=DIM,anchor='rm')
        clips=[]
        for j,(tag,mode,color) in enumerate(LABELS):
            x=36+j*624
            d.rectangle((x,99,x+5,123),fill=color)
            title='Original PS1' if j==0 else tag
            d.text((x+19,111),title,font=sub,fill=color,anchor='lm')
            d.text((x+600,111),mode,font=mono,fill=color,anchor='rm')
            root,ver,s=[(work,'A1',2),(prev,'R23',1),(work,'R24',1)][j]
            clip=np.memmap(root/f'footage/{ver}-{key}.rgb',mode='r',dtype='<u2').reshape(120,240*s,512)
            # Prove the close-up is from the same profile as the still.
            folder=stock if j==0 else root/'vfinal/trace'
            tag=('A1' if j==0 else 'G2')+('-kid' if key=='kid' else '-status')
            ref=np.fromfile(folder/(tag+'.raw'),'<u2').reshape(240*s,512)
            sel=np.s_[52*s:69*s,left:right]
            assert all(np.array_equal(f[sel],ref[sel]) for f in clip),(key,ver)
            clips.append((clip,x,s))
        for n in range(120):
            for clip,x,s in clips:
                src=Image.fromarray(lut[clip[n]])
                canvas.paste(src.resize((600,450),Image.Resampling.BICUBIC),(x,146))
                tile=src.crop((left,52*s,right,69*s))
                w=(right-left)*10
                canvas.paste(tile.resize((w,272),Image.Resampling.NEAREST),(x+(600-w)//2,700))
            d.rectangle((36,1063,36+round(1847*(120*i+n+1)/360),1066),fill=COOL)
            yield canvas


def encode(stock,prev,work,path):
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080',
         '-r','30','-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-g','120',
         '-threads','5','-crf','14','-preset','veryfast','-movflags','+faststart',str(path)]
    samples={}
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for n,frame in enumerate(frames(stock,prev,work)):
            proc.stdin.write(frame.tobytes())
            if n%120 in (0,60,119):
                samples[n]=np.array(frame)
    assert proc.returncode==0
    cmd=['ffmpeg','-v','error','-i',str(path),'-pix_fmt','rgb24','-f','rawvideo','-']
    errors=[]
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        for n in range(360):
            buf=proc.stdout.read(1920*1080*3)
            assert len(buf)==1920*1080*3
            if n in samples:
                decoded=np.frombuffer(buf,np.uint8).reshape(1080,1920,3)
                diff=np.abs(decoded.astype(int)-samples[n])
                for x in (36,660,1284):
                    for a,b in ((146,596),(676,996)):
                        errors.append(np.mean(diff[a:b,x:x+600]))
        assert not proc.stdout.read(1)
    assert proc.returncode==0 and len(errors)==54 and max(errors)<4
    print('360 frames. 54 decoded regions, maximum mean RGB error %.3f/255.'%max(errors))


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    stock,prev,work,out=map(Path,sys.argv[1:])
    chart(stock,prev/'vfinal/trace',work/'vfinal/trace',out/'Chrono_Cross_R24_Status.png')
    encode(stock,prev,work,out/'Chrono_Cross_PS1_R23_R24_Status.mp4')
