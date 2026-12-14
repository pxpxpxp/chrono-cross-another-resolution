"""Frame-matched PS1 US and R21 menu comparison, from RGB565 at 30 Hz."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import subprocess as sp
import argparse
import os
import json

# x, y, width, height. y units are progressive lines on both sides.
shots=[
 ('slot','Continue','Slot selection',(263,184,182,19)),
 ('main','Main menu','HP and INNATE',(247,33,184,27)),
 ('serge','Status','Stat columns and stamina recovery',(37,52,186,25)),
 ('armor','Status','Armor and Mythril Mail',(42,121,164,23)),
 ('kid','Profile','Kid’s profile',(42,105,170,25)),
 ('equip','Equipment','Weapon and item name',(42,105,168,24)),
 ('allocate','Elements','Element grid instructions',(249,177,242,35)),
 ('action','Elements','Confirmation prompt',(225,176,246,36)),
 ('ein','Key items','Einlanzer',(224,173,279,41)),
 ('book','Key items','Medical Book',(224,173,279,41)),
 ('custom','Customize','Sound and window settings',(266,36,192,26)),
 ('window','Window frame','Arnian Wood',(167,170,208,28)),
 ('pad','Controller','Field controls',(11,55,334,40)),
 ('fight','Controller','Battle configuration',(27,21,330,36)),
 ('memory','Save / Load','Memory card prompt',(133,169,374,40)),
]
t=np.arange(65536,dtype=np.int32)
lut=np.stack([(t>>11)*255//31,((t>>5)&63)*255//63,(t&31)*255//31],axis=-1).astype(np.uint8)
def raws(d,label):
    w=640 if label in ('slot','memory') else 512
    return [np.memmap(d/(key+'-'+label+'.rgb'),dtype='<u2',mode='r').reshape(120,h,w)
            for key,h in [('A1',480),('R21',240)]]
PALE,COOL,WARM,DIM,EDGE='#f1f7ff','#80f5d0','#ffda9e','#bbcbdd','#354557'
fontdir=Path(os.getenv('REEL_FONTS', '/usr/share/fonts/truetype'))
def face(size,kind='dm-sans/DMSans_700Bold.ttf'):
    return ImageFont.truetype(str(fontdir/'artifacts'/kind),size)
head=face(34,'space-grotesk/SpaceGrotesk_700Bold.ttf')
sub=face(32)
mini=face(24,'dm-sans/DMSans_400Regular.ttf')
mono=ImageFont.truetype(str(fontdir/'dejavu/DejaVuSansMono.ttf'),26)
ox=(40,984)
def panel(i):
    key,screen,focus,box=shots[i]
    frame=Image.new('RGB',(1920,1080),'#09121d')
    p=ImageDraw.Draw(frame)
    def title(x,y,txt,f,c,a='lm'):
        p.text((x,y),txt,font=f,fill=c,anchor=a)
    title(40,37,'CHRONO CROSS',head,PALE)
    x=40+round(head.getlength('CHRONO CROSS'))+30
    title(x,37,'Another Resolution',head,COOL)
    title(1710,37,screen,head,PALE,'rm')
    if key in ('book','ein'):
        title(1710-head.getlength(screen)-24,39,'Test inventory',mini,DIM,'rm')
    title(1880,38,f'{i+1:02d} / {len(shots):02d}',mono,DIM,'rm')
    p.line((40,73,1880,73),fill=EDGE,width=2)
    for x,color,tag,mode in zip(ox,(WARM,COOL),('Original PS1','R21'),('480i','240p')):
        p.rectangle((x,90,x+5,113),fill=color)
        title(x+19,102,tag,sub,color)
        title(x+896,103,mode,mono,color,'rm')
    half=round(sub.getlength(focus)/2)
    title(960,827,focus,sub,PALE,'mm')
    p.line((40,828,930-half,828),fill=EDGE,width=2)
    p.line((990+half,828,1880,828),fill=EDGE,width=2)
    for j in range(len(shots)):
        u=40+round(j*1848/len(shots))
        v=40+round((j+1)*1848/len(shots))-9
        p.rectangle((u,1061,v,1064),fill=COOL if j<=i else EDGE)
    return frame
def render(m,rect):
    x,y,w,h=rect
    s=len(m)//240
    src=Image.fromarray(lut[m])
    big=src.resize((896,672),Image.Resampling.BICUBIC)
    ratio=320/src.width
    pw,ph=w*ratio,h
    scale=min(896/pw,192/ph)
    crop=src.crop((x,y*s,x+w,(y+h)*s)).resize((round(scale*pw),round(scale*ph)),Image.Resampling.NEAREST)
    return big,crop
def frames(d,i,numbers):
    label,_,_,rect=shots[i]
    src=raws(d,label)
    images=panel(i)
    prev=[None,None]
    for f in numbers:
        for k,x in enumerate(ox):
            m=src[k][f]
            assert m.any(), (label,k,f)
            if prev[k] is not None and np.array_equal(m,prev[k]):continue
            prev[k]=m
            scene,strip=render(m,rect)
            images.paste(scene,(x,130))
            images.paste(strip,(x+(896-strip.width)//2,855+(192-strip.height)//2))
        yield images
def encode(d,dest):
    meta=d.parent/'chapters.txt'
    with meta.open('w') as a:
        print(';FFMETADATA1\ntitle=Chrono Cross • Another Resolution | Original PS1 vs R21',file=a)
        for i,(_,name,focus,_) in enumerate(shots):
            print(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={4000*i}\nEND={4000*(i+1)}\ntitle={name} · {focus}',file=a)
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
         '-s','1920x1080','-r','30','-i','-','-f','ffmetadata','-i',str(meta),
         '-map','0:v','-map_metadata','1','-map_chapters','1','-an','-c:v','libx264',
         '-threads','6','-preset','veryfast','-crf','15','-g','120','-keyint_min','120',
         '-sc_threshold','0','-vf','scale=out_color_matrix=bt709,format=yuv420p',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-movflags','+faststart',str(dest)]
    with sp.Popen(cmd,stdin=sp.PIPE) as ff:
        for i,(label,*_) in enumerate(shots):
            for f in frames(d,i,range(120)):
                ff.stdin.write(f.tobytes())
            print(label,flush=True)
        ff.stdin.close()
        if ff.wait():raise RuntimeError('encoding failed')

def verify(d,video):
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_chapters',
            '-show_streams','-select_streams','v:0','-count_frames',str(video)]))
    stream=probe['streams'][0]
    assert int(stream['nb_read_frames'])==120*len(shots)
    assert (stream['width'],stream['height'],stream['r_frame_rate'])==(1920,1080,'30/1')
    assert len(probe['chapters'])==len(shots)
    # Check both panels against their own capture before and after each input.
    errors=[]
    samples=(35,104)
    for i,(label,name,focus,_) in enumerate(shots):
        chapter=probe['chapters'][i]
        assert chapter['tags']['title']==f'{name} · {focus}'
        assert float(chapter['start_time'])==4*i and float(chapter['end_time'])==4*(i+1)
        buf=sp.check_output(['ffmpeg','-v','error','-ss',str(4*i),'-threads','2','-i',str(video),
              '-vf',r'select=eq(n\,35)+eq(n\,104)','-frames:v','2','-fps_mode','passthrough',
              '-f','rawvideo','-pix_fmt','rgb24','-'])
        pair=np.frombuffer(buf,dtype=np.uint8).reshape(2,1080,1920,3)
        for decoded,expected in zip(pair,frames(d,i,samples)):
            for x in ox:
                for y,z in ((130,802),(855,1047)):
                    observed=decoded[y:z,x:x+896].astype(np.int16)
                    delta=np.abs(observed-np.asarray(expected)[y:z,x:x+896]).mean()
                    assert delta<9,(label,x,y,delta)
                    errors.append(delta)
    print(f'{len(shots)} chapters, {stream["nb_read_frames"]} frames. '
          f'{len(errors)} region checks, worst mean RGB error {max(errors):.3f}/255.')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command',choices=['encode','verify'])
    parser.add_argument('footage',type=Path)
    parser.add_argument('movie',type=Path)
    args=parser.parse_args()
    if args.command=='encode':
        encode(args.footage,args.movie)
    else:
        verify(args.footage,args.movie)
