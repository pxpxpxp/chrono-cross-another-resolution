"""Check private US inputs, packed stages and all 15 heading references."""
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import unpack_from
import sys

import test_ps1_headings as prior
import verify_r17
import verify_r18
from ps1_gear18 import DEST, SOURCE, LAYOUT, FIELDS, PIXELS, clean, fit, rows, nibble


def audit(src,a,b,d,e):
    original,stock=clean(src)
    assert fit(src,a,d)==(b,e)
    allow=bytearray(len(a))
    for x,y,w,h in (*LAYOUT.values(),*DEST.values()):
        for v in range(y,y+h):
            for u in range(x,x+w):
                allow[PIXELS+128*v+u//2]|=15<<(4*(u%2))
    assert not any((i^j)&~m for i,j,m in zip(a,b,allow))
    assert b[PIXELS+32*128+63:PIXELS+32*128+128]==a[PIXELS+32*128+63:PIXELS+32*128+128]
    ids={i:word for word,items in FIELDS.items() for i in items}
    assert len(ids)==15
    restored=bytearray(e)
    for table in (d,e):
        for pos in range(0,len(table)-11,2):
            x,y,c,w,h,p=unpack_from('<BBHBBH',table,pos+4)
            if c!=0x36b6 or p&0x19f!=12:
                continue
            if any(u<x+w and x<u+dx and v<y+h and y<v+dy
                   for u,v,dx,dy in (*LAYOUT.values(),*DEST.values())):
                assert pos in ids,hex(pos)
    for pos,name in ids.items():
        x,y,u,v,c,w,h,p=unpack_from('<hhBBHBBH',e,pos)
        sx,sy,su,sv,sc,sw,sh,sp=unpack_from('<hhBBHBBH',stock,pos)
        assert (x,y,c,w,p)==(sx,0 if name=='s' else sy,sc,sw,sp)
        assert (su,sv,sw,sh)==SOURCE[name] and (u,v,w,h)==DEST[name]
        for j,line in enumerate(rows(original,name)):
            assert len(line)==w
            for i,value in enumerate(line):
                assert nibble(b,u+i,v+2*j)==nibble(b,u+i,v+2*j+1)==value
        restored[pos:pos+12]=d[pos:pos+12]
    assert restored==d
    # The last stock Accessories scanline is empty. Its trimmed height
    # preserves the five sampled rows. Weapons uses the same final s.
    assert all(nibble(original,x,18)==0 for x in range(131,202))
    assert [row[-6:] for row in rows(original,'Accessories')[1:]]==rows(original,'s')
    print('15 references. Clean US widths and X positions. No other directory or texture changes.')


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    old,new,first,second=map(Path,sys.argv[1:])
    result=[]
    for d,path in enumerate((first,second),1):
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            result.append(prior.test_disc(old,new,path,d,revs=(17,18),
                          checks=(verify_r17,verify_r18),audit=lambda *args:audit(src,*args)))
    assert result[0]==result[1]
    print('Matching menu resources on both discs',*result[0])
