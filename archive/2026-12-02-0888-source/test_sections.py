"""Read both versions back, exercise sprite dispatch, and match eight archived fields."""
import argparse
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

from build_equipment_spacing import Sectors, Target
from build_party_hp import resources
from compare_menu_images import ARCHIVES, INK, read_images
from menu_caller import MAIN, read_header
from menu_text_metrics import cstring
from party_spacing import parse, projection, raw_offset
from section_fit import recover
from sprite_trace import Frame, Sprite, Table
from status_spacing import MAIN_SIZE, FONT_SIZE
from test_alphabet import run
from test_menu_type import replay
from test_party_hp import GeneratedSource

PREVIOUS = ('178a75e2b55c601f01da4ebcda98364e3ea5b768e8ccb853e4754ebbc6b8a8d9',
            '44eb956e0c872f98ce1c45e162de335a108e3f70ee8b5f271dae88cb4240de97')
# Native X and Y fixtures before translation to the archived presentation grid.
LABELS = {'Weapon':(0x3de4,42,97), 'Armor':(0x3f08,42,121),
          'Accessories':(0x4014,42,145), 'Weapons':(0x47e0,253,12),
          's':(0x47b0,253,14), 'STAMINA RECOVERY':(0x3af4,42,60)}
BOXES = {'Weapon':(70,98,126,107), 'Armor':(73,121,128,130),
         'Accessories':(71,145,152,154), 'Weapons':(282,10,350,22),
         'STAMINA RECOVERY':(60,61,194,69), 'Silver Swallow':(75,108,185,117),
         'Mythril Mail':(72,131,184,142), 'Made out of mythril silver.':(264,170,470,182)}


def bounds(pts):
    return min(pts)[0],max(pts)[0]


def inspect_pair(root,out,disc):
    path=next((root/Path(next(iter(ARCHIVES))).stem).glob(f'*Disc{disc}.bps'))
    header=read_header(path,disc)
    base,_,gfx=resources(path.read_bytes())
    recover(base,gfx)
    source=GeneratedSource(base.source)
    earlier=next(root.glob(f'*Type121*/*Disc{disc}.bps')).read_bytes()
    assert sha256(earlier).hexdigest()==PREVIOUS[disc-1]
    current=next(out.glob(f'*Type122*Disc{disc}.bps')).read_bytes()
    print('Type 121 to 122, disc',disc,sha256(current).hexdigest())
    a,b=Target(source,earlier),Target(source,current)
    delta=replay(a,b)
    sectors=Sectors(b)
    allowed={36,1075,1076,5113+(0x43c10+0x4014)//2048,5113+(0x43c10+0x47e0)//2048,
             5113+(0x43c10+0x3de4)//2048}
    for entry in (6186,6190):
        u,v=unpack_from('<II',sectors.payload(24,4*entry,8))
        allowed.update(range(u&0x7fffff,v&0x7fffff))
    assert delta <= allowed and {1075,1076} <= delta
    def read(t):
        s=Sectors(t)
        return s.payload(263,0,MAIN_SIZE),s.payload(279,0,FONT_SIZE),s.payload(5113,0x43c10,len(gfx))
    m,f,prev=read(a)
    now,ft,new=read(b)
    assert (m,f)==(now,ft)
    assert [(i,x,y) for i,(x,y) in enumerate(zip(prev,new)) if x!=y]==[
        (0x3de4,32,35),(0x4014,33,35),(0x47e0,32,35)]
    return m,f,header,prev,new


def labels(m,f,head,g,batched=False):
    masks={}
    for key,(pos,x,y) in LABELS.items():
        p=Sprite(m,head,3,x,y,0,batched=batched)
        pts=p.trace(f,g,pos)
        assert cstring(m,p.request[0]-MAIN)==('Weapon' if key=='Weapons' else key)
        assert p.draws[0][2:4]==(0,8)
        masks[key]={(i-1,j+2) for i,j in pts}
    return masks


def names(font):
    result={}
    for key,left,top in [('Silver Swallow',81,104),('Mythril Mail',81,128),
                         ('Made out of mythril silver.',287,168)]:
        _,rects=run(font,key,1,8,True)
        result[key]={(left+x+i,top+y+j) for x,y,w,h in rects for i in range(w) for j in range(h)}
    return result


def archived(root,header,gfx):
    # Use the parent font for the parent capture. Lighter Pixel Font has different ink.
    filename=list(ARCHIVES)[1]
    image,=read_images(root/filename,['Chrono_Cross_MRES_Menu_Comparison.png'])
    with ZipFile(root/filename) as z:
        patch=z.read(next(n for n in z.namelist() if n.endswith('Disc1.bps')))
    assert sha256(patch).hexdigest()=='b9f9d9ce1251faf3e891fa9fd3ab67bd8e0c81414b1b79869bea2cf393a55f41'
    get=projection(patch,parse(patch)[3])
    def block(lba,n):
        return bytes(get(raw_offset(lba,i)) for i in range(n))
    main,font=block(263,MAIN_SIZE),block(279,FONT_SIZE)
    assert block(937,4096)==header
    parent_gfx=bytes(get(raw_offset(5113,0x43c10+i)) for i in range(len(gfx)))
    for pos,_,_ in LABELS.values():
        assert parent_gfx[pos:pos+12]==gfx[pos:pos+12]
    masks=labels(main,font,header,parent_gfx)
    masks['Weapons'] |= masks.pop('s')
    # Independently fitted strings with no observed packet IDs.
    masks.update(names(font))
    for key,(l,t,r,b) in BOXES.items():
        actual={(i,j) for i in range(l,r) for j in range(t,b)
                if image.getpixel((568+(2*i+1)*526//1024,151+(2*j+1)*394//448))==INK}
        assert masks[key]==actual,(key,len(actual),len(masks[key]^actual))
        print(key,len(actual),'parent pixels matched')
    from compare_menu_images import RULE
    for rule in (116,140):
        pts={(i,rule) for i in range(80,177)
             if image.getpixel((568+(2*i+1)*526//1024,151+(2*rule+1)*394//448))==RULE}
        assert len(pts)==(97 if rule==116 else 93)
        assert len(pts | {(i,j) for d in masks.values() for i,j in d if j==rule})==97
    return image,masks


def verify(m,f,h,prev,new):
    before,after=[labels(m,f,h,g) for g in (prev,new)]
    for g,fields in ((prev,before),(new,after)):
        assert labels(m,f,h,g,True)==fields
    for key in before:
        dx={'Weapon':3,'Weapons':3,'Accessories':2}.get(key,0)
        assert {(x+dx,y) for x,y in before[key]}==after[key]
        print(key,bounds(before[key]),'->',bounds(after[key]))
    assert [bounds(after[k])[0] for k in ('Weapon','Armor','Accessories')]==[76]*3
    assert [min(d['s'])[0]-max(d['Weapons'])[0]-1 for d in (before,after)]==[4,1]
    for key,rule in [('Weapon',80),('Armor',73),('Accessories',106),('s',85)]:
        left=252 if key=='s' else 41
        assert left+rule-1-max(after[key])[0]>=2
    for mode in (2,3):
        for pos in (0x3af4,0x40d8):
            p=Sprite(m,h,mode,42,60,0)
            pts=p.trace(f,new,pos)
            assert {(i-1,j+2) for i,j in pts}==after['STAMINA RECOVERY']
            assert p.request[-1]==118*256+5
    print('Both recovery records agree in modes 2 and 3, 118 px budget')
    # Exercise the actual two-row table matcher and final override, including both packet modes.
    for batch in (False,True):
        for i in range(15):
            for x,y in ((194,165),(202,177)):
                p=Frame(m,h,5,x,y,6,batched=batch,controller=1)
                pts=p.frame(f,i,202)
                assert p.matched and p.budget==136 and p.draws[0][2:4]==(1,8)
                assert min(pts)[0]>=x and max(pts)[0]<x+136
                ys={j for _,j in pts}
                assert min(ys)==y-int(y==177 and i==5) and max(ys)<=y+8
                if y==165:
                    previous=max(ys)
                else:
                    assert min(ys)-previous-1>=4
                if i==13 and y==177 and not batch:
                    print(p.name,'ink',bounds(pts),'within',x,x+135)
    print('60 matched Customize draws at final 8/8, within width and at least four blank rows')
    for pos,mode in ((0x3a9c,3),(0x3aac,4),(0x3abc,5),(0x3ad8,6),(0x3ae4,5),
                     (0x3a8c,1),(0x3a70,2),(0x4f6c,5),(0x4bb8,4),(0x4d14,4),
                     (0x45b0,1),(0x45bc,1),(0x4e6c,2),(0x5060,5),(0x50e8,5),
                     (0x50f4,5),(0x507c,5),(0x50d0,5),(0x5088,5)):
        p=Sprite(m,h,mode,490 if pos<0x3af4 else 32,12,0)
        pts=p.trace(f,new,pos)
        if not p.request:
            assert pos in (0x50d0,0x5088) and p.stop==0x8018f50c
            print(hex(pos),'empty replacement')
            continue
        name=cstring(m,p.request[0]-MAIN)
        if not pts:
            assert pos==0x50f4 and (p.request[-1]>>8)==40
            print(hex(pos),name,'40 px draw declined')
            continue
        assert min(pts)[0]>=0 and max(pts)[0]<640 and all(0<=j<240 for _,j in pts)
        print(hex(pos),name,'X',p.request[1],'budget',p.request[-1]>>8,'ink',bounds(pts))
    for w in range(4,9):
        row=[]
        for off,x in ((0x3b46,42),(0x3b63,238)):
            p=Table(m,h,5,x,12,w)
            pts=p.trace(f,off)
            row.append((p.budget,bounds(pts) if pts else None))
        assert row[0][0]==28*w and row[1]==(28,(238,240))
        print('Controller mock advance',w,'prefix and suffix',row)
    for key,pts in names(f).items():
        print('Role 1 at 8/8',key,'projected ink',bounds(pts),'Y',min(y for x,y in pts),max(y for x,y in pts))
        if key=='Mythril Mail':
            same=sum(j==140 for i,j in pts)
            print('Projected pixels on Y=140 rule',same,'after a two-row lift',sum(j-2==140 for i,j in pts))
            assert same and max(j for i,j in pts)==140
            assert min(j for i,j in pts)-2-max(j for i,j in after['Armor'])-1==2
    return before,after


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('inputs',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error('Assertions required')
    data=inspect_pair(args.inputs,args.output,1)
    assert data==inspect_pair(args.inputs,args.output,2)
    archived(args.inputs,data[2],data[3])
    verify(*data)
    print('Host fixtures only. No emulator or hardware run.')
