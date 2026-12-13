"""R18. Refit only the three equipment headings using the matching clean US disc."""
from hashlib import sha256
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import pack_into, unpack_from
import sys

from party_spacing import require
from ps1_headings import (FIELDS, LAYOUT, PAGES, TABLES, PIXELS, STEM, Sectors,
                          Target, staged, compose, verify_mapping)
from verify_r17 import DISCS, check_sectors

BASE='25391ff57058be892ff1138018c1d0cd773606ddaabdb6fa824e85b836d5aab2'
DIRECTORY='b3e8e6074dbce1232361730fe2f0c8d88022efb8e9efbc0be3192665650e0df9'
ICON='4bcded6e8905ad82ba69f8c75c974421778c9c611a713d5194f9c375599de77c'
STOCK='e29bd88e339b6aafdc22f09d6ac8fcd9705e9822413eb84bc9d9d6fd10d93fda'
# Read the original 480i word rectangles, including the separate s in Weapons.
SOURCE={'Weapon':(43,32,46,12),'Armor':(90,32,36,10),'Accessories':(131,8,71,11),
        's':(172,35,6,7)}
DEST={'Weapon':(43,32,46,12),'Armor':(90,32,36,10),'Accessories':(131,8,71,10),
      's':(193,0,6,8)}


def clean(src):
    def data(lba,n):
        return b''.join(src[i*2352+24:i*2352+2072]
                        for i in range(lba,lba+(n+2047)//2048))[:n]
    resource=data(998,0x3970)
    table=data(1056,38904)
    require(sha256(resource[0x1824:]).hexdigest()==ICON and
            sha256(table).hexdigest()==STOCK,'US artwork or directory differs')
    return resource,table


def nibble(buf,x,y):
    return (buf[PIXELS+128*y+x//2]>>(4*(x%2)))&15


def put(buf,x,y,c):
    off=PIXELS+128*y+x//2
    shift=4*(x%2)
    buf[off]=(buf[off]&~(15<<shift))|(c<<shift)


def rows(art,name):
    u,v,w,h=SOURCE[name]
    palette=unpack_from('<16H',art,0x1824+32)
    levels=[4]+[(c>>5)&31 for c in palette[1:]]
    def at(x,j):
        return nibble(art,u+x,v+j) if 0<=j<h else 0
    def pair(a,b):
        if a==b:
            return a
        low,high=sorted((levels[a],levels[b]))
        return min(range(1,16),key=lambda i:abs(5*levels[i]-2*low-3*high))
    base=[[pair(at(x,j),at(x,j+1)) for x in range(w)]
          for j in range(0,DEST[name][3],2)]
    # Fit native strokes to the existing palette. Clear only the columns
    # where the original anti-alias fringes could connect adjoining letters.
    ramp=(0,0,1,2,4,6,8,10,10,11,12,12,13,14,14,15)
    out=[[ramp[val] for val in r] for r in base]
    gaps={'Weapon':(11,17,24,31,39),'Armor':(8,13,23,30),
          'Accessories':(0,9,15,22,29,35,42,49,54,57,64),'s':()}
    for row in out:
        for col in gaps[name]:
            row[col]=0
    # Hints on the original 240p grid. Preserve the eye of e, separate
    # the dot of i, and keep the two s curves from closing at half height.
    for col in {'Weapon':(12,), 'Accessories':(23,58)}.get(name,()):
        out[2][col+1:col+4]=[6,0,6]
        out[3][col+1:col+5]=[12,12,12,5]
        out[4][col+1:col+5]=[10,9,8,5]
    for col in {'Accessories':(30,36,65),'s':(0,)}.get(name,()):
        start=0 if name=='s' else 1
        for j,line in enumerate(((4,10,11,10,7,0),(12,10,8,4,0,0),
                                 (0,1,7,11,12,0),(6,11,10,9,4,0))):
            out[start+j][col:col+6]=line
    if name=='Armor':
        # The helmet overlaps the edge of the A on its middle row.
        out[2][1]=0
        out[1][10:13]=[9,11,9]
        out[2][11:13]=[6,0]
        out[1][32:36]=[9,9,11,6]
    if name=='Accessories':
        out[1][55]=out[1][56]=0
        out[0][55:57]=[11,13]
        for col in (10,16):
            out[3][col+2:col+6]=[0,0,0,0]
    if name=='Weapon':
        out[2][18:22]=[2,4,7,9]
        out[3][20:22]=[0,2]
        out[1][18:23]=[4,9,10,10,7]
        # Keep the lower tip clear of the blade below the W.
        out[4][2:5]=[0,12,6]
    return out


def fit(src,base,table):
    original,stock=clean(src)
    require(sha256(base).hexdigest()==BASE and sha256(table).hexdigest()==DIRECTORY,
            'Wrong R17 resources')
    require(original[0x1824:PIXELS]==base[0x1824:PIXELS],'Palette or TIM layout changed')
    pixels,records=bytearray(base),bytearray(table)
    # Remove only the previous heading work. The independent Elements
    # rectangle at (126,32) and other R17 adjustments stay intact.
    for u,v,w,h in LAYOUT.values():
        for y in range(v,v+h):
            for x in range(u,u+w):
                put(pixels,x,y,nibble(original,x,y))
    for name,(u,v,w,h) in DEST.items():
        grid=rows(original,name)
        for y,line in enumerate(grid):
            for x,c in enumerate(line):
                for row in (v+2*y,v+2*y+1):
                    put(pixels,u+x,row,c)
        for i in FIELDS[name]:
            left,top,a,b,clut,sw,sh,page=unpack_from('<hhBBHBBH',stock,i)
            require((a,b,sw,sh)==SOURCE[name] and clut==0x36b6 and
                    page&0x19f==12,'Unknown gear reference')
            # Weapons is assembled from two independent pieces. Its final
            # letter shares the 240p body line of Weapon. Rounding its odd
            # relative offset independently would put it one line lower.
            if name=='s':
                top=0
            pack_into('<hhBBHBBH',records,i,left,top,u,v,clut,w,h,page)
    return bytes(pixels),bytes(records)


def build(src,patch,d):
    require(sha256(src).hexdigest()==DISCS[d][0] and sha256(patch).hexdigest()==DISCS[d][1],
            'Expected clean US disc and matching R17 BPS')
    check_sectors(src)
    prior=Target(src,patch)
    s=Sectors(prior)
    art,table=s.payload(1010,0,117864),s.payload(1068,0,38904)
    pixels,records=fit(src,art,table)
    for copies,indices,old,new in ((PAGES,(6185,6189),art,pixels),
                                   (TABLES,(6186,6190),table,records)):
        for lba,offset in copies:
            require(s.payload(lba,offset,len(new),new)==old,'Cache mismatch')
        for idx in indices:
            staged(s,idx,old,new)
    edits=dict(s.edits())
    out=Target(src,compose(prior,edits))
    verify_mapping(prior,out,edits)
    print('US',d,len(edits),'edited bytes with parity',sha256(out.patch).hexdigest())
    return out.patch


if __name__=='__main__':
    parent,one,two,out=map(Path,sys.argv[1:])
    results={}
    for d,path in enumerate((one,two),1):
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            results[d]=build(src,(parent/STEM.format(17,d)).read_bytes(),d)
    out.mkdir(exist_ok=False)
    for d,result in results.items():
        (out/STEM.format(18,d)).write_bytes(result)
