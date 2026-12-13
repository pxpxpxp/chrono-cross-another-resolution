"""Trace the installed Items caller, test active-grid bounds and save rectangle evidence."""
from pathlib import Path
from hashlib import sha256
from struct import unpack_from
from collections import Counter
import csv
import json
import sys

from build_party_hp import BASE
from cached_text import extract
from native_items import graphics, graphics_quads
from ps1_margins import STEM, DISCS, position
from test_native_items import select
from test_origins import modules
from test_ps1_layout import Frame
from test_ps1_stride import LineTrace
import verify_r6


def inputs(old,new):
    for disc in (1,2):
        p=(old/STEM.format(5,disc)).read_bytes()
        r=(new/STEM.format(6,disc)).read_bytes()
        assert sha256(p).hexdigest()==DISCS[disc][1]
        assert sha256(r).hexdigest()==verify_r6.DISCS[disc][1]
        data=(modules(p),modules(r),graphics(r),extract(r))
        a,b,gfx,bank=data
        assert a[:3]==b[:3] and position(a[3])==b[3]
        assert graphics(p)==gfx and extract(p)==bank
        if disc==1:
            common=data
        else:
            assert data==common
    return common


def panel(gfx,code,mode):
    # Verify Equipment panel arguments and call to the graphics wrapper.
    if mode==3:
        assert unpack_from('<10I',code,0x801e69d0-BASE)==(
            0x240400fd,0x2405014c,0x8e064000,0x8e82ee0c,0x24070036,
            0xafa00014,0xafb30018,0x24420014,0x0c075a2f,0xafa20010)
        x,y,n=253,332,54
    else:
        x,y,n=238,318,62  # Independently asserted by select() from the prologue.
    t=gfx[0x3090:]
    pos,=unpack_from('<H',t,10+2*n)
    count,=unpack_from('<I',t,pos)
    assert count=={3:15,4:14}[mode]
    commands=[]
    for j in range(count):
        dx,dy,u,c,w,h,page=unpack_from('<hhHHBBH',t,pos+4+12*j)
        a,b=x+dx,y+dy
        assert (u&255)+w<256 and (u>>8)+h<256
        commands.append((0x2c808080,a|b<<16,u|c<<16,a+w|b<<16,u+w|(page&511)<<16,
                         a|(b+h)<<16,u+(h<<8),a+w|(b+h)<<16,u+w+(h<<8)))
    if mode==4:
        assert commands==list(graphics_quads(gfx,(x,y,n)))
    return commands


def box(q):
    a,b,c,d=q[1]&65535,q[1]>>16,q[3]&65535,q[5]>>16
    assert q[3]>>16==b and q[5]&65535==a and q[7]==c|d<<16
    assert 0<=a<c<=512 and 0<=b<d<=224
    return a,b,c,d


def union(rects):
    return tuple(fn(g) for g,fn in zip(zip(*rects),(min,min,max,max)))


def area(a,b):
    return max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))


def measure(old,new,ledger,evidence):
    a,b,gfx,bank=inputs(old,new)
    print('R5 and R6 pinned. Both US disc pairs share the relevant menu modules and banks.',flush=True)
    summary=[]
    diagrams={}
    changes={}
    hits=[]
    for mode,name in [(4,'Items'),(3,'Equipment')]:
        q,r=(LineTrace(v[3],b'',mode,0,0,0) for v in (a,b))
        f=Frame(b[0],b'',mode,0,0,0)
        border=sorted(set(map(box,f.draw(panel(gfx,b[3],mode)))))
        walls=sorted(z for z in border if z[3]-z[1]>20)
        assert walls=={3:[(253,170,256,206),(486,170,489,206)],
                       4:[(238,163,241,199),(491,169,494,199)]}[mode]
        left,right=walls[0][2],walls[1][0]
        print(name,'frame',union(border),'side-wall inner bounds',left,right,'exclusive')
        counts=Counter()
        for slot in range((len(bank[mode][1])-1)//3):
            q.lines,r.lines=[],[]
            old_cmd,buttons=q.trace(gfx,bank[mode],slot)
            cmd,icons=r.trace(gfx,bank[mode],slot)
            assert icons==buttons and q.lines==r.lines and len(old_cmd)==len(cmd)==len(r.lines)
            assert len(q.calls)==len(r.calls)
            delta=[0,0,0]
            if mode==4:
                if slot==6:
                    delta=[-4]*3
                if slot==51:
                    delta[0]=25
                actual,origins,requests=select(b,gfx,bank[mode],slot,row=slot%15)
                assert actual==cmd and origins==r.calls and requests[1:]==icons
            assert [(x+delta[k],y) for k,(x,y) in enumerate(q.calls)]==r.calls
            if not cmd:
                continue
            prev,now=(f.draw(z) for z in (old_cmd,cmd)) if any(delta) else (None,f.draw(cmd))
            if prev is None:
                prev=now
            assert len(prev)==len(now)==2*len(cmd)
            glyphs=[[],[],[]]
            reference=[[],[],[]]
            for j,line in enumerate(r.lines):
                dx=delta[line]
                for p,t in [(old_cmd[j],cmd[j]),(prev[2*j],now[2*j]),(prev[2*j+1],now[2*j+1])]:
                    assert p[::2]==t[::2] and tuple(v+dx for v in p[1::2])==t[1::2]
                oldbox,newbox=[union(list(map(box,z[2*j:2*j+2]))) for z in (prev,now)]
                reference[line].append(oldbox)
                glyphs[line].append(newbox)
                counts['cells']+=1
                for ver,rect in ((5,oldbox),(6,newbox)):
                    for wall in border:
                        overlap=area(rect,wall)
                        if overlap:
                            hits.append((name,ver,slot,line+1,rect,wall,overlap))
            if mode==4 and slot in (6,51):
                diagrams[str(slot)]=dict(frame=border,R5=reference,R6=glyphs)
            last_end=None
            for line,row in enumerate(glyphs):
                if not row:
                    continue
                counts['lines']+=1
                prior=union(reference[line])
                curr=union(row)
                if prior!=curr:
                    changes[mode,slot,line+1]=(prior,curr)
                if last_end is not None:
                    assert curr[1]-last_end>=2
                last_end=curr[3]
                assert all(y[0]-x[2] in (1,5) for x,y in zip(row,row[1:]))
                counts['pairs']+=len(row)-1
                summary.append((name,slot,line+1,*prior,*curr,curr[0]-left,right-curr[2]))
            for icon in icons:
                extents=list(map(box,f.draw(list(graphics_quads(gfx,icon)))))
                assert all(not area(k,i) for k in extents for row in glyphs for i in row)
        print(name,dict(counts),'R6 min right clearance',min(t[-1] for t in summary if t[0]==name),flush=True)
    print('R5/R6 intersections',hits,flush=True)
    print('Changed lines',changes,flush=True)
    assert hits==[('Items',5,6,3,(490,197,493,199),(491,169,494,199),4)]
    assert set(changes)=={(4,6,1),(4,6,2),(4,6,3),(4,51,1)}
    assert changes[4,51,1][1]==(291,167,440,177)
    assert len(summary)==586 and min(min(t[-2:]) for t in summary)>=1
    with ledger.open('w') as file:
        w=csv.writer(file,lineterminator='\n')
        w.writerow('menu slot line x5 y5 right5 bottom5 x6 y6 right6 bottom6 left_gap6 right_gap6'.split())
        w.writerows(summary)
    evidence.write_text(json.dumps(diagrams))
    print('All coordinates half-open. Panel texture coverage and live composition unverified.')


if __name__=='__main__':
    measure(*map(Path,sys.argv[1:]))
