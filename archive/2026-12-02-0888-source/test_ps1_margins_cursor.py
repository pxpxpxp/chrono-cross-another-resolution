"""Compare R5/R6 Items across actual selection logic with injected inventory and inputs."""
from pathlib import Path
from itertools import product
import sys

from native_items import graphics_quads, Selection
from test_ps1_layout import Frame
from test_ps1_margins import area, box, inputs, union


class Cursor(Selection):
    # Continue past the new branch target into input polling. No input or sound request.
    stops=(0x801e7958,)

    def start(self,r,m):
        pc=super().start(r,m)
        m[0x8007e9ec]=0
        return pc

    def observe(self,pc,r,m):
        if pc==0x801e7958:
            assert r[20]==0x801f0000
            self.state=(r[29],r[30],r[20],r[21],r[22],r[23],m[0x801f4130],m[0x801f4128])
        if pc==0x801d57c4:
            assert r[7]==0x808080
        super().observe(pc,r,m)


def check(old,new):
    a,b,gfx,bank=inputs(old,new)
    f=Frame(b[0],b'',4,0,0,0)

    def compare(slot,row,frame,mapping):
        pair=[]
        for code in [a[3],b[3]]:
            v=Cursor(code,b'',4,0,0,0)
            v.row,v.frame=row,frame
            v.trace(gfx,bank[4],slot,mapping)
            assert v.panels==[(35,30,61),(238,318,62)]
            assert len(v.names)==bool(slot)
            assert v.icons==([(270,354,124+mapping[0]),(270,378,124+mapping[1])]
                             if slot==62 and frame>=21 else [])
            pair.append(v)
        q,r=pair
        assert q.state==r.state and q.names==r.names and q.icons==r.icons
        if slot:
            assert q.name_quad==r.name_quad
        if frame<21 or not slot:
            assert q.calls==r.calls==[] and q.commands==r.commands==[]
        elif slot in (6,51):
            assert q.calls==[(246,334),(246,358),(246,382)]
            assert r.calls==([(242,334),(242,358),(242,382)] if slot==6 else
                             [(271,334),(246,358),(246,382)])
        else:
            assert q.calls==r.calls and q.commands==r.commands
        return r

    for slot,row,frame in product((0,1,5,6,7,50,51,52,61,62,63,64),range(15),(20,21)):
        compare(slot,row,frame,(7,6))
    print('360 paired prologue and input-poll traces, 12 slots, 15 cursor rows, frames 20 and 21.')
    print('Name packet, both panels, visibility and cursor state agree. Synthetic inventory and no input.')
    for p,q in product(range(8),repeat=2):
        v=compare(62,(8*p+q)%15,21,(p,q))
        glyphs=list(map(box,f.draw(v.commands)))
        for i,icon in enumerate(v.icons):
            buttons=list(map(box,f.draw(list(graphics_quads(gfx,icon)))))
            assert all(not area(j,k) for j in glyphs for k in buttons)
            edge=union(buttons)[2]
            start=min(j[0] for j in glyphs if 179+12*i<=j[1]<191+12*i)
            assert start-edge==4
    print('All 64 mapping pairs preserved. Each button clears its label by four columns.')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
