"""Independent host checks for private R22/R23 US stat digits. No image output."""
from hashlib import sha256
from itertools import product
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import unpack_from
import sys
import numpy as np

from party_spacing import decoded_overlay
from ps1_headings import PAGES, TABLES, STEM, Sectors, Target
from ps1_tracking_pixels import pair_gap
from verify_r22 import DISCS, check_sectors

CAPS = [9,25,26,33,34,59,60,75,76,83,84]


def resources(src,patch):
    s = Sectors(Target(src,patch))
    art,cache = (s.payload(lba,off,117864) for lba,off in PAGES)
    table,copy = (s.payload(lba,off,38904) for lba,off in TABLES)
    assert art==cache and table==copy
    tails = []
    for key in (6185,6189):
        lo,hi = unpack_from('<II',s.payload(24,4*key,8))
        first = lo&0x7fffff
        block = s.payload(first,0,((hi&0x7fffff)-first)*2048)
        assert decoded_overlay(block,len(art),True)[0]==art
        start = (unpack_from('<I',block)[0]+7)&~7
        end = start+4+unpack_from('<I',block,start)[0]
        assert start+4<end<=len(block) and not any(block[end:])
        assert (len(block)-end)//8==lo>>24
        tails.append(block[start:end])
    return art,table,tails


def check(old,new,table):
    w, = unpack_from('<I',old,0x90)
    assert old[w+4:w+8]==b'wind' and unpack_from('<4H',old,w+68)==(832,0,64,106)
    green = np.array([(c>>5)&31 for c in unpack_from('<16H',old,w+32)])
    def indices(data):
        a = np.frombuffer(data,np.uint8,128*106,w+76)
        return np.stack((a&15,a>>4),axis=-1).reshape(106,256)
    before,after = indices(old),indices(new)
    expected = bytearray(old)
    positions,broken = [],[]
    masks = [[],[]]
    for digit in range(10):
        x,y,u,v,c,width,h,page = unpack_from('<hhBBHBBH',table,0x37b0+16*digit)
        assert (x,y,v,c,h,page&511)==(int(digit==1),0,20,0x34f6,10,13)
        for col in range(u,u+width):
            a,b = green[before[20:22,col]]
            if a==24 and 0<b<20:
                positions.append(col)
                target = (3*a+b+2)//4
                color = min(range(1,16),key=lambda k:abs(green[k]-target))
                i,shift = w+76+128*21+col//2,4*(col%2)
                expected[i] = (expected[i]&~(15<<shift))|(color<<shift)
        for version,data in enumerate((before,after)):
            rows = green[data[20:30,u:u+width]]
            img = np.where(rows[1::2],rows[1::2],rows[::2]*78//128)
            masks[version].append((x,0,img))
            top = np.flatnonzero(img[0]>=20)
            assert len(top)
            if np.any(np.diff(top)!=1):
                assert version==0
                broken.append(digit)
    assert positions==CAPS and new==expected and broken==[0,2,3,6,8,9]
    print('11 top texels changed. Continuous bright tops at G >= 20/31 for all ten digits.')
    for cutoff in (1,12,14,16,18,20):
        def gaps(cells):
            return [pair_gap(a,(b[0]+8,0,b[2]),cutoff) for a,b in product(cells,repeat=2)]
        a,b = map(gaps,masks)
        assert len(a)==100 and min(b)>=0 and a==b
        print('G',cutoff,'of 31, adjacent pairs 00 to 99, contacts before and after',a.count(0),b.count(0))


if __name__=='__main__':
    if not __debug__:
        sys.exit('Enable assertions')
    parent,build,one,two = map(Path,sys.argv[1:])
    for disc,path in enumerate((one,two),1):
        a,b = [(folder/STEM.format(r,disc)).read_bytes() for folder,r in ((parent,22),(build,23))]
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            assert (sha256(src).hexdigest(),sha256(a).hexdigest())==DISCS[disc]
            check_sectors(f)
            old,table,tails = resources(src,a)
            new,records,suffixes = resources(src,b)
        assert records==table and tails==suffixes
        if disc==1:
            reference = old,new,table
            check(*reference)
        assert (old,new,table)==reference
        print('US',disc,'direct, cache, two packed copies and renderer tails checked.')
