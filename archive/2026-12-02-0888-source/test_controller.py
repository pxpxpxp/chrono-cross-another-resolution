"""Type 124. Trace Controller primitive selection, table budgets and packet output."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from zipfile import ZipFile

from build_equipment_spacing import Sectors, Target
from build_menu_type import FNV_LOAD
from build_party_hp import resources
from compact_type import original
from controller_fit import fixed
from controller_route import Fallback, Panel
from menu_caller import Caller, MAIN, read_header
from menu_text_metrics import HELPER_BASE, cstring
from section_fit import recover
from sprite_trace import Frame
from test_alphabet import run
from test_menu_type import replay
from test_party_hp import GeneratedSource
from test_sections import ARCHIVES, FONT_SIZE, MAIN_SIZE

PRIOR=('b33e82300c22a2dd2c462c7d645781878f2754a4a4555f44a79d4d852f9df5cd',
       '7a74ffa2444bb42a56e982a80fc95747a81b46922b08c23b24a90fc16d852ac1')
TITLE,PREFIX,END=0x5060,0x50f4,0x507c
CUSTOM=0x4f6c
LABELS={CUSTOM:(0x8018dca5,60,99),TITLE:(0x8018dd3b,58,96),PREFIX:(0x8018dd46,175,215)}


def read(root,out,disc):
    src=next((root/Path(next(iter(ARCHIVES))).stem).glob(f'*Disc{disc}.bps'))
    head=read_header(src,disc)
    base,_,gfx=resources(src.read_bytes())
    recover(base,gfx)
    source=GeneratedSource(base.source)
    with ZipFile(root/'Chrono_Cross_0888_Type123_Both_Discs.zip') as z:
        before=z.read(f'Chrono_Cross_0888_Type123_Disc{disc}.bps')
    assert sha256(before).hexdigest()==PRIOR[disc-1]
    after=(out/f'Chrono_Cross_0888_Type124_Disc{disc}.bps').read_bytes()
    print('Disc',disc,'Type 123 to 124',sha256(after).hexdigest())
    a,b=Target(source,before),Target(source,after)
    replay(a,b)

    def unpack(target):
        s=Sectors(target)
        return s.payload(263,0,MAIN_SIZE),s.payload(279,0,FONT_SIZE),s.payload(5113,0x43c10,len(gfx))

    m,f,g=unpack(a)
    n,h,q=unpack(b)
    assert g==q and m[:FNV_LOAD]==n[:FNV_LOAD] and m[FNV_LOAD+8:]==n[FNV_LOAD+8:]
    assert fixed(m,f)==h
    assert all(0x80190790<=i<0x801907e8 or 0x8019084c<=i<0x80190854 or 0x8019087c<=i<0x8019088c
               for i,(x,y) in enumerate(zip(f,h),HELPER_BASE) if x!=y)
    return head,(m,f,g),(n,h,q)


class Selector(Caller):
    stops=(0x801908e0,)

    def start(self,r,m):
        super().start(r,m)
        r[15],r[17],r[19],r[21],r[22],r[23]=self.width,self.x,self.y,self.pointer,1,self.mode
        m.update({0x8019d1c8:0 if self.layout<0 else 0xa000,0xa00c:self.layout,
                  0x801f5310:MAIN,0x801f3308:4,0x801f36f0:0})
        return 0x80190790

    def observe(self,pc,r,m):
        if pc in self.stops:
            self.args=tuple(r[k] for k in (2,3,15,17,19,21,22,23))


def dispatch(head,before,after):
    labels={p:w for p,w,_ in LABELS.values()}
    pointers={p+d for p in labels for d in (-1,0,1)}|{0x8018dd63,0x80010000}
    controls=hits=0
    for mode,layout,ptr,x,y,width in product(range(5,10),(-1,0,5,8),sorted(pointers),
                                           (42,90,250,278,375,376,464,465),(31,45,150,174),(112,168,196)):
        pair=[]
        for m,f,_ in (before,after):
            p=Selector(m,head,mode,x,y,width,layout=layout)
            p.pointer=ptr
            run(f,'',0,0,True,call=p)
            pair.append(p.args)
        a,b=pair
        if mode==5 and layout>=0 and ptr in labels:
            assert b==(labels[ptr],0,width,x,y,ptr,10,1)
            hits+=1
        else:
            assert a==b,(mode,layout,ptr,a,b)
            controls+=1
    print('Selector',hits,'target cases,',controls,'controls identical at fit entry')


def sample(head,data,pos,w,layout=8,quad=False,ready=0,batch=False,advances=None,y=306):
    m,f,g=data
    p=Panel(m,head,5,32,y,w,layout=layout,batched=batch,controller=2 if layout==8 else 1)
    p.advances=advances or {}
    pts=p.panel(f,g,pos,quad,ready)
    assert p.context==layout
    if pts:
        assert len(p.draws)==1
        text=cstring(m,p.request[0]-MAIN)
        k=0
        right=None
        for ch in text:
            n=len(original(f,1,ch))
            r=p.rects[k:k+n]
            k+=n
            if r:
                if right is not None:
                    assert min(x for x,y,a,b in r)>right,(text,ch,p.draws)
                right=max(x+a for x,y,a,b in r)
        assert k==len(p.rects)
    return p,pts


def labels(head,before,after):
    count=0
    for pos,w,layout,quad,ready,batch in product(LABELS,range(1,12),(5,8),(False,True),(0,1),(False,True)):
        a,old=sample(head,before,pos,w,layout,quad,ready,batch)
        b,new=sample(head,after,pos,w,layout,quad,ready,batch)
        ptr,width,end=LABELS[pos]
        assert a.request==b.request and b.request[0]==ptr
        assert b.cursor==42+len(cstring(before[0],ptr-MAIN))*w
        assert b.draws[0][2:4]==(1,8) and b.budget==width
        assert min(new)[0]==42 and max(new)[0]==end
        if old:
            assert a.cursor==b.cursor
            if a.draws[0][3]==8:
                assert {(x+42-min(old)[0],y) for x,y in old}==new
        if w in (4,5,6,7) and layout==8 and not (quad or ready or batch):
            print(hex(pos),'mock advance',w,'before', (min(old)[0],max(old)[0]) if old else 'declined',
                  'after',42,end,'cursor',b.cursor)
        count+=1
    print(count,'title and prefix pairs, all at 8/8, no touching letters')
    for pos in LABELS:
        ptr,_,_=LABELS[pos]
        t=cstring(before[0],ptr-MAIN)
        f=before[1]
        # Build real byte tables, including repeated letters. One witness per total.
        keys=Counter(f[0x801929f0-HELPER_BASE+ord(c)-32]-32 for c in t)
        witnesses={0:{}}
        for key,n in keys.items():
            witnesses={s+n*w:{**a,key:w} for s,a in witnesses.items() for w in range(4,9)}
        assert sorted(witnesses)==list(range(4*len(t),8*len(t)+1))
        scales=Counter()
        baseline=sample(head,after,pos,7)[1]
        for s,a in sorted(witnesses.items()):
            old,pts=sample(head,before,pos,4,advances=a)
            new,q=sample(head,after,pos,4,advances=a)
            assert q==baseline and new.cursor==42+s
            assert old.budget==s and (not pts or old.cursor==new.cursor)
            scales[old.draws[0][3] if pts else 0]+=1
        print(hex(pos),'nonuniform budget sweep',min(witnesses),max(witnesses),
              'before scale counts (0 declined)',sorted(scales.items()),'after identical masks',len(witnesses))


def neighbors(head,before,after):
    count=0
    for pos,layout,quad,batch,w in product((0x50e8,0x50d0,0x5088,0x50c4,END,0x4e6c),
                                           (5,8),(0,1),(0,1),(4,6,8)):
        a,old=sample(head,before,pos,w,layout,quad,1,batch)
        b,new=sample(head,after,pos,w,layout,quad,1,batch)
        assert (old,a.stop,a.draws,a.cursor)==(new,b.stop,b.draws,b.cursor)
        if pos==END:
            assert (min(new)[0],max(new)[0])==(238,240)
            assert {y for x,y in new}==set(range(150,157))
        if pos in (0x50e8,0x50d0,0x5088):
            assert b.stop==0x8018b278 and not b.request and not new
        if pos==0x50c4:
            assert b.stop==0x8018acfc and not new
        count+=1
    for y in (305,307):
        b,new=sample(head,after,0x50e8,6,y=y)
        assert b.stop==0x8018acfc and not new
    print(count,'unchanged neighbors. X84 Y304 consumed, Y303 and Y305 go to fallback.')
    print('0x50c4 enters fallback. Closing parenthesis ink X238..240 Y150..156.')
    for choice,batch in product(range(15),(0,1)):
        masks=[]
        for m,f,_ in (before,after):
            p=Frame(m,head,5,202,177,6,batched=batch,controller=1)
            masks.append(p.frame(f,choice,202))
            assert p.matched
        assert masks[0]==masks[1]
    print('All 30 Customize choice controls retain the matched override and packet masks')


def fallback(head,before,after):
    count=0
    for pos,y,quad,ready in product((0x50c4,0x50e8),(305,306,307),(False,True),(0,1)):
        if pos==0x50e8 and y==306:
            continue
        out=[]
        for m,f,g in (before,after):
            p=Fallback(m,head,5,32,y,6,layout=8)
            assert not p.panel(f,g,pos,quad,ready) and p.output
            out.append(p.output)
        assert out[0]==out[1]
        x0,y0,uv,pal,w,h,t=p.record
        x0+=32
        y0+=y
        pts=[(v&65535,v>>16) for v in out[0][1::2]]
        assert pts==[(x0,y0//2),(x0+w,y0//2),(x0,(y0+h)//2),(x0+w,(y0+h)//2)]
        assert out[0][2]==uv|pal<<16
        if pos==0x50c4 and y==306:
            _,suffix=sample(head,after,END,6)
            _,prefix=sample(head,after,PREFIX,6)
            box={(i,j) for i in range(x0,x0+w) for j in range(y0//2,(y0+h)//2)}
            assert not prefix&box and suffix&box=={(238,150)}
        count+=1
    print(count,'fallback pairs unchanged through linked output. Symbol box [227,239) x [150,153).')
    print('One parenthesis pixel in symbol bounds at 238,150. Texture alpha and actual visibility unknown.')


def verify(*data):
    dispatch(*data)
    labels(*data)
    neighbors(*data)
    fallback(*data)
    print('Synthetic geometry and width bytes. Preparation stub. No emulator or hardware run.')


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('inputs',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error('Tests require assertions')
    data=read(args.inputs,args.output,1)
    assert data==read(args.inputs,args.output,2)
    print('Both discs agree on dispatch, main, helper and graphics')
    verify(*data)
