"""Independent resource, coverage and pair checks on the two R24 US patches."""
from hashlib import sha256
from itertools import product
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import unpack_from
import sys

import numpy as np
from ps1_headings import STEM
from ps1_tracking_pixels import pair_gap
from test_ps1_digit23 import resources
from test_ps1_digit_frames23 import U, WIDTH
from verify_r23 import DISCS, check_sectors


def check(old,new,table):
    start, = unpack_from('<I',old,0x90)
    assert old[start+4:start+8]==b'wind'
    levels=np.array([(c>>5)&31 for c in unpack_from('<16H',old,start+32)])
    def texels(data):
        raw=np.frombuffer(data,np.uint8,128*106,start+76)
        return np.stack([raw&15,raw>>4],axis=1).reshape(106,256)
    a,b=texels(old),texels(new)
    allowed=np.zeros_like(a,dtype=bool)
    cells=[[],[]]
    for digit,(u,width) in enumerate(zip(U,WIDTH)):
        x,y,h,v,c,w,n,page=unpack_from('<hhBBHBBH',table,0x37b0+16*digit)
        assert (x,y,h,v,c,w,n,page&511)==(int(digit==1),0,u,20,0x34f6,width,10,13)
        sel=np.s_[v:v+10,u:u+w]
        allowed[sel]=True
        for i,tex in enumerate((a,b)):
            g=levels[tex[sel]]
            ink=np.where(g[1::2],g[1::2],g[::2]*78//128)
            cell=np.zeros((5,8),int)
            cell[:,x:x+w]=ink
            cells[i].append(cell)
        before,after=cells[0][-1],cells[1][-1]
        assert not np.any((before==0)&(after!=0))
        assert np.any(before!=after) and not np.any(after[:,-1])
        top=np.flatnonzero(after[0]>=20)
        assert len(top)>=2 and np.all(np.diff(top)==1)
        assert (after>=20).any(axis=1).all()
    assert np.array_equal(a[~allowed],b[~allowed])
    lo,hi=start+76,start+76+128*106
    assert old[:lo]==new[:lo] and old[hi:]==new[hi:]
    print(np.count_nonzero(a!=b),'changed texture samples. All ten figures stay inside the source ink.')
    # Center bars of 3, 5, 6, 8, 9 must survive, and 6 / 9 must open on opposite sides.
    for d in [3,5,6,8,9]:
        assert np.min(cells[1][d][2,3:5])>=20
    assert cells[1][6][1,4:].max()==cells[1][9][3,:4].max()==0
    # 0 has a seven-column bowl. Its center is column 3, with lightly
    # shaded corners at columns 2 and 4, and three clear pixels midway.
    zero=cells[1][0]
    assert not np.any(zero[1:4,3]) and not np.any(zero[2,2:5])
    assert np.max(zero[1:4,2:5])<=11
    for d,rows in [(6,[3]),(8,[1,3]),(9,[1])]:
        assert np.all(cells[1][d][rows,3:5]==0)
    for cutoff in (1,11,12,14,16,18,20):
        masks={ (c>=cutoff).tobytes() for c in cells[1] }
        assert len(masks)==10
        def gaps(font):
            return [pair_gap((0,0,l),(8,0,r),cutoff) for l,r in product(font,repeat=2)]
        prev,now=map(gaps,cells)
        assert len(now)==100 and min(now)>=1
        print('G',cutoff,'of 31. Contacts among 100 pairs, R23',prev.count(0),
              'R24',now.count(0),'minimum clear columns',min(now))


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    parent,build,one,two=map(Path,sys.argv[1:])
    for disc,path in enumerate((one,two),1):
        a,b=[(folder/STEM.format(r,disc)).read_bytes() for folder,r in ((parent,23),(build,24))]
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            assert (sha256(src).hexdigest(),sha256(a).hexdigest())==DISCS[disc]
            check_sectors(f)
            old,table,tails=resources(src,a)
            new,records,suffixes=resources(src,b)
        assert records==table and tails==suffixes
        if disc==1:
            reference=old,new,table
            check(*reference)
        assert (old,new,table)==reference
        print('US',disc,'direct, cached and two packed copies checked. Renderer tails unchanged.')
