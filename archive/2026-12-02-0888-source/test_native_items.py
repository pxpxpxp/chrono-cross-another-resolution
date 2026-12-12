"""US Type 127. Compare the linked Items output with Type 126 using native quads."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from zipfile import ZipFile

from cached_text import CHARS, extract
from description_origins import item_title
from description_records import Transform, OUT
from native_items import Selection, graphics, graphics_quads, linked, descriptor
from test_origins import modules, measure

PREVIOUS = ('5c317e319b873e986efcd3844459cfbd84e4555387f9d7acf14dba31d695ea20',
            'ea2fc08840510252a71712a8f9dbab3d849f2bd8bc3af3b9d89da532405a775c')


def read(root,out,disc):
    with ZipFile(root/'Chrono_Cross_0888_Type126_Both_Discs.zip') as z:
        old = z.read(f'Chrono_Cross_0888_Type126_Disc{disc}.bps')
    assert sha256(old).hexdigest()==PREVIOUS[disc-1]
    new = (out/f'Chrono_Cross_0888_Type127_Disc{disc}.bps').read_bytes()
    print('Disc',disc,sha256(new).hexdigest(),flush=True)
    a,b = modules(old),modules(new)
    assert a[:3]==b[:3] and item_title(a[3])==b[3]
    gfx,banks = graphics(new),extract(new)
    assert gfx==graphics(old) and banks==extract(old)
    assert gfx[0x8d34:0x8d38]==b'usfo'
    return a,b,gfx,banks[4]


def check_table(main,gfx):
    lookup = {}
    for i in range(78):
        uv,d = unpack_from('<HH',main,0x3c5c+4*i)
        adj = main[0x3d94+i]
        lookup[uv] = (-(adj&1),adj>>1,d>>7&15,d>>11,chr(d&127))
    assert len(lookup)==78
    table = gfx[0x8d3c:]
    for ch,num in {**CHARS,'/':7,'&':75,':':77,'"':72}.items():
        if num:
            x,y,u,c,w,h,t = descriptor(table,num)
            assert lookup[u]==(x,y,w,h,ch) and c==0x2c20 and t&511==8
    for num in (94,95):
        x,y,u,c,w,h,t = descriptor(table,num)
        assert lookup[u]==(x,y,w,h,'"')
    assert descriptor(table,95)[2]==0x4dfa
    assert descriptor(table,84)==(0,0,0x418b,0x2c20,8,16,0x1008)
    assert 0x418b not in lookup
    print('78 native records matched, including both extra quote forms. ID 84 has no match.')


def select(data,gfx,bank,slot,row=0,mapping=(7,6),frame=21):
    p = Selection(data[3],b'',4,0,0,0)
    p.row,p.frame = row,frame
    commands,icons = p.trace(gfx,bank,slot,mapping)
    assert p.panels==[(35,30,61),(238,318,62)]
    assert icons==([(270,354,124+mapping[0]),(270,378,124+mapping[1])]
                   if slot==62 and frame>=21 else [])
    assert len(p.names)==bool(slot)
    if slot:
        assert p.name_quad[1]==75|((46+row*24)<<16)
    return commands,p.calls,p.panels[1:]+icons


def project(data,gfx,packets,reverse=False):
    commands,_,requests = packets
    extra = [cmd for req in requests for cmd in graphics_quads(gfx,req)]
    p = Transform(data[0],data[2],4,0,0,0)
    _,count,error,rows = p.prepare(data[1],extra+commands[::-1] if reverse else commands+extra)
    if error:
        assert not p.output and not p.admitted and not rows
        return None
    assert p.admitted and p.output==OUT-65536 and count==len(commands)
    ink,boxes = linked(p)
    assert ink=={(x+i,y+j-4) for x,y,w,h in p.rects for i in range(w) for j in range(h)}
    assert len(boxes)==14+len(requests)-1
    assert min(b[0] for b in boxes)==238 and max(b[2] for b in boxes)==494
    assert all(241<=x<491 and 163<=y<201 for x,y in ink)
    for l,t,r,b in boxes:
        assert not any(l<=x<r and t<=y<b for x,y in ink)
    assert all(d[3]==8 for d in p.draws)
    return ink,boxes,rows


def init(data):
    global inputs
    inputs = data


def inspect(slot):
    a,b,gfx,bank = inputs
    row = slot%15
    before,after = [select(data,gfx,bank,slot,row) for data in (a,b)]
    if slot==0:
        assert before==after and before[:2]==([],[])
        return None
    assert after[1]==[(284 if slot==51 else 246,334),(246,358),(246,382)]
    if slot!=51:
        assert before==after
    else:
        assert before[1][0]==(246,334)
        assert before[2]==after[2]
        assert len(before[0])==len(after[0])
        for old,new in zip(before[0],after[0]):
            dx = 38 if old[1]>>16<358 else 0
            assert tuple(w+(dx if i in (1,3,5,7) else 0) for i,w in enumerate(old))==new
    result = project(b,gfx,after)
    if 54<=slot<=60:
        assert result is None and project(a,gfx,before) is None
        return None
    ink,boxes,rows = result
    if slot==51:
        earlier,prior,_ = project(a,gfx,before)
        assert boxes==prior and {(x+38 if y<179 else x,y) for x,y in earlier}==ink
        assert rows[0][-1]=='= "Cray\'s Anatomy" ='
        assert min(x for x,y in ink if y<179)==304 and max(x for x,y in ink if y<179)==427
        assert result==project(b,gfx,after,True)
    parts = [{(x,y) for x,y in ink if k//2<=y<k//2+12} for _,k,_,_,_ in rows]
    assert all(parts) and set.union(*parts)==ink
    gaps = [min(y for x,y in v)-max(y for x,y in u)-1 for u,v in zip(parts,parts[1:])]
    assert min(gaps,default=99)>=3
    distances = []
    for *_,text in rows:
        for scale in (6,7):
            measure(b[1],text,scale,distances)
    assert min(distances,default=99)>=1
    return len(rows),min(gaps,default=99),max(ink)[0],len(distances),min(distances,default=99)


def check_buttons(data):
    a,b,gfx,bank = data
    for slot in (0,51,62,64):
        for row in range(15):
            for frame in (20,21):
                left,right = [select(d,gfx,bank,slot,row,frame=frame) for d in (a,b)]
                if frame==20:
                    assert left==right and right[:2]==([],[])
                elif slot!=51:
                    assert left==right
                else:
                    assert right[1][0]==(284,334)
    print('120 paired inventory cases across all 15 cursor rows and both sides of the visibility test')
    expected = None
    for num in range(8):
        packets = select(b,gfx,bank,62,mapping=(num,7-num))
        for reverse in (True,False):
            ink,boxes,rows = project(b,gfx,packets,reverse)
            if expected is None:
                expected = ink
            assert ink==expected
            for k,(l,t,r,z) in enumerate(boxes[14:]):
                assert (l,r)==((270,294) if (num,7-num)[k]<4 else (267,294))
                assert min(x for x,y in ink if 179+12*k<=y<191+12*k)-r==4
    print('16 mixed projections, all 8 button records in both positions and two orders, gap 4')


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('root',type=Path)
    cli.add_argument('out',type=Path)
    if not __debug__:
        cli.error('Assertions required')
    args = cli.parse_args()
    data = read(args.root,args.out,1)
    assert data==read(args.root,args.out,2)
    print('Both discs agree on text, graphics and decoded modules. Running shared inputs once.')
    check_table(data[1][0],data[2])
    with ProcessPoolExecutor(4,initializer=init,initargs=(data,)) as pool:
        results = list(pool.map(inspect,range(65)))
    excluded = [i for i,r in enumerate(results) if not r]
    assert excluded==[0,54,55,56,57,58,59,60]
    n,gap,right,pairs,space = zip(*(r for r in results if r))
    print('Slot zero skipped. Dummy slots 54-60 still rejected. Only slot 51 line 1 changed.')
    print(len(n),'linked triples,',sum(n),'lines. Min clear rows',min(gap),'max ink X',max(right))
    print(sum(pairs),'forced 6/8 and 7/8 pairs, minimum blank columns',min(space))
    print('Heading X 266..389 -> 304..427. Left/right margins 28/104 -> 66/66.')
    check_buttons(data)
    print('Host traces only. No emulator, hardware or texture opacity results.')
