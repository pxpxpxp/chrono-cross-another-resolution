"""Private 1.5 highlight edit. Inputs are raw captures with matching timing logs."""
from functools import lru_cache
from pathlib import Path
import os, sys, math, subprocess as sp, csv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from test_ps1_intro15 import Record
from reel_ps1_21 import lut

W,H=1920,1080
HOME=Path(__file__).resolve().parent
OPEN=Path(os.environ['AR_INTRO'])
MENU=Path(os.environ['AR_MENU'])
SPEED=Path(os.environ['AR_SPEED'])
OUT=Path(os.environ['AR_OUTPUT'])
OUT.mkdir(exist_ok=True,parents=True)
FONT=Path(os.environ.get('REEL_FONTS','/usr/share/fonts/truetype'))/'artifacts'
FILES={'b':'space-grotesk/SpaceGrotesk_700Bold','s':'dm-sans/DMSans_400Regular',
       'd':'dm-sans/DMSans_700Bold','m':'dm-mono/DMMono_400Regular',
       'i':'fraunces/Fraunces_400Regular_Italic','c':'barlow-condensed/BarlowCondensed_700Bold'}
WHITE='#f5f6ed'
MINT='#74f1cf'
SEA='#177574'
BLUE='#8bc9ff'
GOLD='#ffcb80'
GRAY='#abc2cb'
RULE='#284854'
DEEP='#050e17'
NN=Image.Resampling.NEAREST
CUB=Image.Resampling.BICUBIC

@lru_cache(None)
def ff(k,n):
    return ImageFont.truetype(str(FONT/(FILES[k]+'.ttf')),n)


def word(d,x,y,msg,n,color=WHITE,k='d',anchor='lm',limit=0):
    font=ff(k,n)
    if limit:
        while font.getlength(msg)>limit:
            n-=1
            font=ff(k,n)
    l,t,r,b=d.textbbox((x,y),msg,font=font,anchor=anchor)
    assert 0<=l and r<=W and 0<=t and b<=H,(msg,l,t,r,b)
    d.text((x,y),msg,fill=color,font=font,anchor=anchor)
    return n


def ease(x):
    return 1-(1-min(1,max(0,x)))**3


@lru_cache(4)
def ground(flip=False,hero=False):
    # Muted deep-sea contour lines surround the menu area.
    y,x=np.mgrid[:H,:W].astype('f')
    if flip:x=W-x
    field=np.exp(-((x-1660)/1120)**2-((y-190)/810)**2)
    water=field*1.3+np.exp(-((x-150)/990)**2-((y-1350)/700)**2)
    a=np.stack([5+3*water,13+25*water,23+28*water],-1)
    phase=np.sqrt(((x-1820)/1.35)**2+(y-130)**2)+26*np.cos(x/118)+28*np.sin(y/90+x/221)
    line=np.maximum(0,1-np.abs((phase+21)%42-21)/1.1)
    a+=line[:,:,None]*np.array([4,15,16])*(.65 if hero else .30)
    return Image.fromarray(a.astype('uint8'))


def compass(d,x,y,r,color=RULE):
    for size in (r-57,r-7,r+3,r+60):
        d.ellipse((x-size,y-size,x+size,y+size),outline=color,width=1)
    for j in range(144):
        z=math.pi*j/72
        k=30 if j%12==0 else 15 if j%3==0 else 6
        pt=lambda rad:(x+round(rad*math.cos(z)),y+round(rad*math.sin(z)))
        d.line((pt(r-9),pt(r-9-k)),fill=color,width=3 if j%12==0 else 1)


def mast(d,sec,extra):
    word(d,54,52,'CHRONO CROSS',30,WHITE,'b')
    word(d,309,52,'Another Resolution',30,MINT,'b')
    word(d,623,52,'1.5',27,GOLD,'m')
    word(d,1864,52,extra,26,GRAY,'m','rm')
    word(d,1864-ff('m',26).getlength(extra)-34,52,sec,27,WHITE,'d','rm')
    d.line((55,92,1865,92),fill=RULE,width=2)


def bracket(d,rect,c=MINT,length=20,w=3):
    l,t,r,b=rect
    for x,dx in ((l,1),(r,-1)):
        for y,dy in ((t,1),(b,-1)):
            d.line(((x+dx*length,y),(x,y),(x,y+dy*length)),fill=c,width=w)


def progress(d,t,duration,n=1,i=0,color=MINT):
    for j in range(n):
        l=54+round(j*1820/n)
        r=54+round((j+1)*1820/n)-8
        d.rectangle((l,1044,r,1047),fill=RULE)
        if j<i or j==i:
            right=r if j<i else l+round((r-l)*(t+1)/duration)
            d.rectangle((l,1044,right,1047),fill=color)


def display(f,w=1040):
    return Image.fromarray(lut[f]).resize((w,w*3//4),CUB)


def small(f,rect,w,h):
    x,y,width,height=rect
    s=len(f)//240
    block=f[y*s:(y+height)*s,x:x+width]
    assert block.shape==(height*s,width)
    # Match screen aspect in each unfiltered detail. No re-typesetting of game text.
    scale=min(w/width,h/height*320/f.shape[1])
    return Image.fromarray(lut[block]).resize((round(width*scale),round(height*scale*f.shape[1]/320)),NN)


@lru_cache(16)
def stream(key):
    return Record(SPEED if key.endswith('race') else OPEN,key)


@lru_cache(8)
def raw(tag,key):
    width=640 if key in ('slot','memory') else 512
    return np.memmap(MENU/f'{tag}-{key}.rgb',mode='r',dtype='<u2').reshape(120,480 if tag=='A1' else 240,width)


# Each detail uses the same active screen rectangle in both builds.
TEXT=[
 ('name','NAME ENTRY','The PS1 alphabet','The name grid uses the game’s own|capital and lowercase letters.',(148,43,146,49)),
 ('main','MAIN MENU','HP at a glance','The slash keeps its original spacing.|The green bars above INNATE are back.',(248,30,180,23)),
 ('serge','STATUS','Clearer numerals','Each pair has a clear gap, even the|2 and 6 in Serge’s strength stat.',(42,52,176,25)),
 ('armor','STATUS','A one-pixel move','M.RES. sits one pixel farther left so|the period stays clear of the value.',(154,52,59,17)),
 ('kid','PROFILE','A shared baseline','Tall and short letters line up, and|the tail of the y still has room.',(45,98,168,33)),
 ('equip','EQUIPMENT','The original headings','Weapon, Armor and Accessories fit|their original openings in the frame.',(42,105,176,60)),
 ('armor','ARMOR','Mythril Mail','The y meets the rule at the original|height. A little extra space frees the t.',(44,120,173,25)),
 ('elements','ELEMENTS','Finer titles','Blending pairs of rows keeps thin|strokes visible at half the height.',(343,15,157,16)),
 ('allocate','ELEMENTS','Small signs count','The level badge and item count stay|clear of the Element name.',(24,145,180,13)),
 ('action','ELEMENTS','A readable choice','The prompt and the answer rows|keep the original line breaks.',(251,177,240,47)),
 ('ein','KEY ITEMS','Three lines, one edge','Five narrower spaces on the last line|keep the full stop inside the box.',(236,171,260,43)),
 ('book','KEY ITEMS','A deliberate indent','The title keeps its original inset.|The body starts at the left margin.',(236,171,260,43)),
 ('custom','CUSTOMIZE','Aligned options','The choices line up in columns so|each setting is easy to scan.',(266,37,191,37)),
 ('window','CUSTOMIZE','Mixed-case names','Full-height capitals and shorter vowels|keep the window name readable.',(170,169,203,30)),
 ('pad','CONTROLLER','Full instructions','The full Key Items instruction fits|beside the square button icon.',(41,69,308,25)),
 ('fight','CONTROLLER','Room for the title','The full battle screen title fits|between the two arrows.',(29,20,326,27)),
 ('memory','SAVE AND LOAD','The in-game selector','Both slot names stay on separate|lines beside the selection arrow.',(133,170,373,42)),
 ('slot','CONTINUE','Level slot labels','S and O now sit level with L and T.|The 2 keeps its bottom stroke.',(257,184,198,21)),
]


def inputs(key,t):
    if key=='name':
        return tuple(stream(k+'2name').frame(163+t) for k in 'AC')
    return tuple(raw(k,key)[t//2] for k in ('A1','R24'))


def text_page(i):
    key,topic,title,copy,box=TEXT[i]
    flip=(i//4)%2==1
    page=ground(flip).copy()
    d=ImageDraw.Draw(page)
    mast(d,'Menu lettering',f'{i+1:02} / {len(TEXT):02}')
    left=1160 if flip else 56
    x=56 if flip else 822
    w=1040
    y=159
    word(d,left,158,topic,28,MINT,'m')
    word(d,left,249,title,70,WHITE,'b',limit=704)
    for k,line in enumerate(copy.split('|')):
        word(d,left,339+47*k,line,37,WHITE,'s',limit=698)
    d.line((left,454,left+700,454),fill=RULE,width=2)
    d.line((left,744,left+700,744),fill=RULE,width=2)
    for yy,label,fmt,c in [(503,'Original PS1','480i',GOLD),(792,'Version 1.5','240p',MINT)]:
        d.rectangle((left,yy-14,left+6,yy+13),fill=c)
        word(d,left+21,yy,label,33,c,'d')
        word(d,left+700,yy,fmt,28,c,'m','rm')
    bracket(d,(x-9,y-9,x+w+8,y+788),RULE,32,3)
    word(d,x,989,'VERSION 1.5   /   240p',26,MINT,'m')
    suffix='Test inventory' if key in ('ein','book') else 'Disc 1   /   2 MB'
    word(d,x+w,989,suffix,26,GRAY,'m','rm')
    return page,left,x,y


def menu_run(i):
    key,topic,title,copy,box=TEXT[i]
    page,left,x,y=text_page(i)
    prior=None
    for t in range(0,240,2):
        f=page.copy()
        d=ImageDraw.Draw(f)
        pair=inputs(key,t)
        orig,new=pair
        if prior is None or not np.array_equal(prior,new):
            full=display(new)
            prior=new
        f.paste(full,(x,y))
        for src,cy in zip(pair,(633,922)):
            tile=small(src,box,700,188)
            f.paste(tile,(left+(700-tile.width)//2,cy-tile.height//2))
        a,b,r,h=box
        xx=1040/new.shape[1]
        yy=780/240
        # Corners sit outside the measured patch of the image.
        off=round(17*(1-ease((t-3)/20)))+5
        if t>=4 and t<221:
            bracket(d,(x+round(a*xx)-off,y+round(b*yy)-off,x+round((a+r)*xx)+off,
                       y+round((b+h)*yy)+off),MINT,17,3)
        progress(d,t+1,240,len(TEXT),i)
        yield f


def encode(name,frames,fps,n):
    p=OUT/(name+'.mp4')
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080',
         '-r',str(fps),'-i','-','-an','-vf','fps=60,format=yuv420p','-c:v','libx264','-preset',
         'veryfast','-crf','16','-g','120','-threads','4','-video_track_timescale','60000',
         '-movflags','+faststart',str(p)]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for i,frame in enumerate(frames):
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        assert proc.wait()==0 and (i+1)*60==n*fps
    nf=int(sp.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries',
                            'stream=nb_frames','-of','csv=p=0',str(p)]))
    assert nf==n,(nf,n)
    print(name,nf,p.stat().st_size,flush=True)


def hero(t,closing=False):
    page=ground(False,True).copy()
    d=ImageDraw.Draw(page)
    cx,cy,r=1330,540,551
    compass(d,cx,cy,r)
    theta=210+0.43*t
    for n,c in ((0,MINT),(180,GOLD)):
        d.arc((cx-r,cy-r,cx+r,cy+r),theta+n,theta+24+n,c,4)
    w=976
    x,y=cx-w//2,cy-366
    page.paste(display(stream('C2logo').frame((352 if closing else 96)+t),w),(x,y))
    bracket(d,(x-10,y-10,x+w+9,y+741),MINT,32)
    word(d,85,124,'CHRONO CROSS',38,GOLD,'m')
    d.line((87,199,87+round(584*ease(t/39)),199),fill=SEA,width=3)
    for n,s in enumerate(('Another','Resolution')):
        dx=round((1-ease((t-n*5)/28))*56)
        word(d,78+dx,325+n*125,s,124,WHITE,'b',limit=680)
    word(d,85,632,'1.5',166,MINT,'b')
    word(d,85,814,'US EDITION    /    DISCS 1 + 2',31,GOLD,'m')
    word(d,85,889,'240p menus on both discs' if closing else 'PS1 lettering in 240p',44,WHITE,'d')
    word(d,85,953,'2 MB and experimental 8 MB' if closing else 'Menu detail and loading times',35,GRAY,'s')
    return page


def why(t):
    page=ground().copy()
    d=ImageDraw.Draw(page)
    mast(d,'Opening the menu','Disc 1   /   2 MB')
    word(d,54,163,'One video mode',68,WHITE,'b')
    word(d,1864,150,'The original switches to 480i. Keeping the menu at 240p',36,WHITE,'s','rm')
    word(d,1864,195,'lets your display stay in sync when you leave the field.',36,WHITE,'s','rm')
    for x,k,title,c in [(56,'A2race','Original PS1',GOLD),(980,'C2race','Version 1.5',MINT)]:
        f=stream(k).frame(t+20)
        page.paste(display(f,884),(x,310))
        bracket(d,(x-6,304,x+889,978),RULE,18)
        word(d,x,261,title,38,c,'b')
        label='480i' if len(f)==480 else '240p'
        word(d,x+884,261,label,34,c,'m','rm')
    word(d,960,1010,'PCSX-ReARMed   /   Display sync time is outside the emulator measurement.',24,GRAY,'m','mm')
    progress(d,t,300)
    return page


def stats():
    with (HOME/'ps1-speed15.csv').open() as src:
        steps=list(csv.DictReader(src))
    with (HOME/'ps1-intro15.csv').open() as src:
        intro=list(csv.DictReader(src))
    events={}
    for row in steps:
        assert row['US_2MB']==row['US_8MB']
        events[row['event']]=(int(row['step']),row['button'],
                              tuple(int(row[k]) for k in ('US_2MB','v15_2MB','v15_8MB')))
    for event,step,button in [('Start_to_choices',24,'Start'),('Continue_to_slots',535,'X')]:
        assert intro[0][event]==intro[1][event]
        events[event]=(step,button,tuple(int(intro[i][event]) for i in [0,2,3]))
    return events


TIMES=stats()
RACES=[
 ('main','Opening Main',40),
 ('status','Opening Status',327),
 ('kid','Switching to Kid',535),
 ('equipment','Opening Equipment',1490),
 ('reopen','Reopening Main',1165),
 ('Continue_to_slots','Continue to card slots',475),
]
COLORS=(GOLD,BLUE,MINT)
LABELS=('Original PS1','1.5   /   2 MB','1.5   /   8 MB')


def bumper(t):
    page=ground(False,True).copy()
    d=ImageDraw.Draw(page)
    compass(d,1530,516,340)
    for j,k in enumerate([1,2,3]):
        r=258-j*41
        d.arc((1530-r,516-r,1530+r,516+r),-90,-90+max(1,round((355-55*j)*ease((t-j*8)/107))),COLORS[j],13)
    word(d,1530,500,'60',124,WHITE,'b','mm')
    word(d,1530,592,'Hz',44,MINT,'m','mm')
    word(d,100,183,'CHRONO CROSS   /   ANOTHER RESOLUTION 1.5',31,MINT,'m')
    word(d,90,386,'Menu speed',148,WHITE,'b')
    word(d,100,548,'Original PS1',57,GOLD,'b')
    word(d,516,548,'2 MB',57,BLUE,'b')
    word(d,785,548,'8 MB',57,MINT,'b')
    word(d,100,720,'Each timer starts on the same button press',45,WHITE,'s')
    word(d,100,781,'and stops when the destination text appears.',45,WHITE,'s')
    word(d,100,950,'US DISC 1    /    PCSX-ReARMed    /    8 MB EXPERIMENTAL',29,GRAY,'m')
    progress(d,t,180)
    return page


def race(i,t):
    event,title,start=RACES[i]
    press,button,counts=TIMES[event]
    n=start+t-press
    page=ground().copy()
    d=ImageDraw.Draw(page)
    mast(d,'Menu speed',f'{i+1:02} / {len(RACES):02}')
    word(d,54,164,title,68,WHITE,'b',limit=1250)
    word(d,1864,169,('Ready   /   ' if n<0 else 'Pressed   /   ')+button,35,GRAY if n<0 else WHITE,'m','rm')
    if 0<=n<16:
        d.rectangle((1440,210,1864,212),fill=MINT)
    for j,(tag,count,c,text) in enumerate(zip(('A2','C2','C8'),counts,COLORS,LABELS)):
        x=54+j*614
        w=584
        clip=stream(tag+('title' if event=='Continue_to_slots' else 'race'))
        assert clip.rows[press,1]=={'Triangle':9,'X':0,'R1':11}[button]
        a=clip.frame(start+t)
        word(d,x,261,text,36,c,'b')
        page.paste(display(a,w),(x,308))
        bracket(d,(x-6,302,x+w+5,751),c if n>=count else RULE,22)
        elapsed=max(0,min(n,count))
        d.rectangle((x,785,x+w,792),fill=RULE)
        if elapsed:
            d.rectangle((x,785,x+round(w*elapsed/max(counts)),792),fill=c)
        word(d,x,853,f'{elapsed/60:.2f} s',68,WHITE if n>=0 else GRAY,'m')
        word(d,x+w,862,f'{elapsed} frames',29,GRAY,'m','rm')
        if n>=count:
            delta=round(abs(count/counts[0]-1)*100)
            message='Original time' if j==0 else f'{delta}% '+('less wait' if count<counts[0] else 'longer')
            word(d,x,947,message,44,c,'b')
        elif n>=0:
            word(d,x,947,'Loading' + '·'*((n//12)%4),36,GRAY,'s')
    note='Empty cards   /   Slot selection only' if event=='Continue_to_slots' else 'US Disc 1   /   Real time'
    word(d,54,1009,note,25,GRAY,'m')
    word(d,1864,1009,'PCSX-ReARMed   /   60 Hz   /   8 MB experimental',25,GRAY,'m','rm')
    progress(d,t,240,len(RACES),i)
    return page


def result(t):
    page=ground().copy()
    d=ImageDraw.Draw(page)
    mast(d,'US Disc 1','PCSX-ReARMed   /   60 Hz')
    word(d,54,171,'Time to visible text',73,WHITE,'b')
    word(d,1864,175,'Frames   /   Lower is faster',36,GRAY,'s','rm')
    ends=(1000,1400,1800)
    for x,s,c in zip(ends,LABELS,COLORS):
        word(d,x,281,s,37,c,'b','rm')
    rows=[('First Main','main'),('Open Status','status'),('Switch to Kid','kid'),
          ('Open Equipment','equipment'),('Reopen Main','reopen'),('Start to title choices','Start_to_choices'),
          ('Continue to slots','Continue_to_slots')]
    for j,(name,k) in enumerate(rows):
        y=364+83*j
        cnt=TIMES[k][2]
        d.line((55,y-40,1864,y-40),fill=RULE,width=2)
        word(d,56,y,name,41,WHITE,'d')
        for x,n,c in zip(ends,cnt,COLORS):
            width=round(155*n/max(cnt)*ease((t-2*j)/30))
            d.rectangle((x-285,y-7,x-130,y+7),fill=RULE)
            if width:d.rectangle((x-285,y-7,x-285+width,y+7),fill=c)
            word(d,x,y,f'{n}',42,WHITE,'m','rm')
    d.line((55,905,1864,905),fill=RULE,width=2)
    word(d,56,955,'Both modes cut the wait for Status and Equipment. Main reopened faster only at 8 MB.',35,WHITE,'s')
    word(d,56,1006,'8 MB uses an experimental emulator configuration. Hardware timing remains untested.',29,GRAY,'s')
    progress(d,t,480)
    return page


SEGMENTS=[('title',240),('why',300)]+[('menu%02d'%i,240) for i in range(len(TEXT))]+[
    ('speed',180)]+[('race%d'%i,240) for i in range(len(RACES))]+[('results',480),('end',180)]


def produce(name):
    n=dict(SEGMENTS)[name]
    if name.startswith('menu'):
        return encode(name,menu_run(int(name[4:])),30,n)
    fn={'title':hero,'end':lambda t:hero(t,True),'why':why,'speed':bumper,'results':result}.get(name)
    if name.startswith('race'):
        fn=lambda t:race(int(name[-1]),t)
    encode(name,(fn(t) for t in range(n)),60,n)


FILM='Chrono_Cross_Another_Resolution_v1.5_Highlights.mp4'


def soundtrack():
    # Only audio recorded from 1.5. A continuous menu bed covers the detail cuts.
    import wave
    samples_per_step=735
    starts={}
    duration=0
    for name,n in SEGMENTS:
        starts[name]=duration
        duration+=n
    a=np.zeros((duration*samples_per_step,2),np.float32)
    def add(source,first,begin,end,gain,fadein,fadeout):
        key=(SPEED if source.endswith('race') else OPEN)/(source+'.pcm')
        track=np.memmap(key,dtype='<i2',mode='r').reshape(-1,2)
        clip=track[first*735:(first+end-begin)*735].astype('f')
        assert len(clip)==735*(end-begin)
        clip*=gain
        clip[:735*fadein]*=np.linspace(0,1,735*fadein)[:,None]
        clip[-735*fadeout:]*=np.linspace(1,0,735*fadeout)[:,None]
        a[begin*735:end*735]+=clip
    add('C2logo',96,0,starts['why']+23,1.95,4,33)
    add('C2race',10,starts['why']-10,starts['menu00']+20,.96,32,30)
    # Start the musical bed under the grid, duck it during the timed footage.
    bed=starts['menu00']-10
    add('C2menu',50,bed,starts['end']+24,.95,30,48)
    b=starts['race0']
    c=starts['race5']
    end=starts['results']
    envelope=np.interp(np.arange((end-b+16)*735)/735,
                       [0,16,c-b,c-b+16,end-b-16,end-b+16],[1,.08,.08,.38,.38,1])
    a[(b-8)*735:(end+8)*735]*=envelope[:,None]
    for i,(event,title,first) in enumerate(RACES):
        b=starts['race%d'%i]
        last=i==len(RACES)-1
        add('C8title' if last else 'C8race',first-8,b-8,b+248,1.25 if last else .94,16,16)
    add('C2logo',328,starts['end']-24,duration,1.95,48,54)
    a*=min(1.25,28900/np.abs(a).max())
    with wave.open(str(OUT/'mix.wav'),'wb') as f:
        f.setparams((2,2,44100,len(a),'NONE','uncompressed'))
        f.writeframes(np.rint(a).astype('<i2').tobytes())


def assemble():
    soundtrack()
    names={'title':'Another Resolution 1.5','why':'Keeping the display at 240p',
           'menu00':'Name entry and Main','menu02':'Status and Profile','menu05':'Equipment and Armor',
           'menu07':'Elements','menu10':'Key Items','menu12':'Customize and Controller',
           'menu16':'Memory cards','speed':'Loading times in 2 MB and 8 MB',
           'results':'Frame counts and tradeoffs','end':'Both US discs'}
    names.update({'race%d'%i:r[1] for i,r in enumerate(RACES)})
    meta=[';FFMETADATA1','title=Chrono Cross • Another Resolution 1.5','artist=Another Resolution']
    toc=[]
    pos=0
    with (OUT/'edit.txt').open('w') as f:
        for key,n in SEGMENTS:
            print(f"file '{key}.mp4'",file=f)
            if key in names:
                toc.append((pos,names[key]))
            pos+=n
    assert pos==119*60
    for (start,s),(end,_) in zip(toc,toc[1:]+[(pos,None)]):
        meta.extend(['[CHAPTER]','TIMEBASE=1/60',f'START={start}',f'END={end}',f'title={s}'])
    (OUT/'chapters.txt').write_text('\n'.join(meta)+'\n')
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','edit.txt','-i','mix.wav',
            '-f','ffmetadata','-i','chapters.txt','-map','0:v','-map','1:a','-map_metadata','2',
            '-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',
            FILM],cwd=OUT,check=True)


if __name__=='__main__':
    assert __debug__
    for name in sys.argv[1:] or [k for k,_ in SEGMENTS]+['assemble']:
        if name=='assemble':
            assemble()
        else:
            produce(name)
