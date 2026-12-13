"""Host-only detail probes, independent of the private R12 sampling change."""
from pathlib import Path
from struct import pack_into, unpack_from
import sys

from test_ps1_badge_streams import inputs
from test_ps1_allocate import (BASE, detail, Frame, rows, both, convert, packet,
                               descriptor, mask, extent, vertical, table)
from ps1_native_ink import Ink, texture


def lift_header(code,dy):
    assert dy in (0,-1,-2)
    v = bytearray(code)
    for site,word,op,n in [(0x27b0,0x02e03021,0x26e60000,0),
                            (0x27e8,0x02e02821,0x26e50000,0),
                            (0x280c,0x26e5fffe,0x26e50000,-2),
                            (0x2838,0x26e50004,0x26e50000,4),
                            (0x2894,0x02e02821,0x26e50000,0),
                            (0x2964,0x02e03021,0x26e60000,0)]:
        k = 0x801e0000+site-BASE
        assert unpack_from('<I',v,k)==(word,)
        if dy:
            pack_into('<I',v,k,op|((n+dy*2)&65535))
    return bytes(v)


def levels(main,fr,gfx,ink,dy):
    cells = []
    for x in (297,325):
        for digit in range(10):
            cmd, = packet(descriptor(gfx[0x8d3c:],8+digit),x,344+2*dy,True)
            cells.extend(convert(fr,[cmd],ink))
    for y,num in ((342,1),(348,2)):
        c, = packet(descriptor(gfx[0x2aa8:],num),313,y+2*dy,True)
        active, = both(main,[c])
        cells.append(ink.art(active,suji_origin=(832,0)))
    return cells


def inspect(main,code,gfx,ink,out):
    out.mkdir(exist_ok=True)
    fr = Frame(main,b'',2,0,0,0)
    data,dxrows,base = [],[],{}
    for dy in (0,-1,-2):
        c = lift_header(code,dy)
        level = levels(main,fr,gfx,ink,dy)
        for f in (0,4,16,128,144,192,208):
            for color in (4,8,16,32,64,128):
                q = detail(c,gfx,flags=f,kind=0x80000000,color=color,line2='gypqj Mmt')
                if dy==0:
                    base[f,color] = q
                old = base[f,color]
                assert q.messages==old.messages and len(q.gcalls)==4
                assert q.gcalls==[(x,y+2*dy,font,index) for x,y,font,index in old.gcalls]
                for k,(a,b) in enumerate(zip(rows(old),rows(q),strict=True)):
                    amount = (dy<<17) if k>=4 else 0
                    assert [(v[0],*(w+(amount if i%2 else 0) for i,w in enumerate(v[1:],1)))
                            for v in a]==b
                both(main,q.commands)
                desc,tail,lead,suffix,lv,target = [convert(fr,v,ink) for v in rows(q)]
                header,tag = level+lv+target,lead+suffix
                assert q.rows[3][1]==401 and q.rows[-1][1:3]==(345,344+2*dy)
                assert extent(tail,1)[3]<=212
                rec = []
                for cut in (1,112):
                    rec.extend((vertical(header,tag,cut),len(mask(header,cut)&mask(tag,cut)),
                                len(mask(tag,cut)&mask(desc,cut))))
                data.append((q.messages[-1],q.messages[1],dy,extent(header,1)[1]-168,*rec))
                if not dy:
                    for dx in range(-4,12):
                        trial = [(x+dx,y,g) for x,y,g in suffix]
                        assert extent(trial,1)[2]<=486
                        dxrows.append((dx,extent(trial,1)[0]-extent(lead,1)[2],
                                       *(len(mask(header,z)&mask(lead+trial,z)) for z in (1,112)),
                                       vertical(header,lead+trial,112)))
    table(out/'ps1-r12-header.csv','target color headerDY margin gap shared detailShared '
          'gap112 shared112 detailShared112',data)
    for dy in (0,-1,-2):
        group = [r for r in data if r[2]==dy]
        assert len(group)==42
        overlaps = [sum(r[i]>0 for r in group) for i in (5,8)]
        print('Header Y delta',dy,'of 42, any/bright conflicts',overlaps,'min gap any/bright',
              *[min(r[i] for r in group) for i in (4,7)],'clearance from origin',min(r[3] for r in group))
        assert overlaps==([5,2] if not dy else [0,0])
    summary = []
    for dx in range(-4,12):
        group = [r for r in dxrows if r[0]==dx]
        assert len(group)==42
        summary.append((dx,group[0][1],sum(r[2]>0 for r in group),sum(r[3]>0 for r in group),
                        min(r[4] for r in group)))
    table(out/'ps1-r12-suffix.csv','suffixDX wordGap contacts brightContacts brightGap',summary)
    assert all(q[2] for q in summary)
    print('No common suffix shift clears all ink across 16 offsets. All header moves host-only.')


if __name__=='__main__':
    r11,r12,out = map(Path,sys.argv[1:])
    p,old,main,code,gfx = inputs(r11,r12)
    inspect(main,code,gfx,Ink(*texture(p)),out)
