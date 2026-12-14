"""R24. Fit the small US menu figures to the five-row captions."""
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import unpack_from
import sys

from party_spacing import require
from ps1_headings import PAGES, STEM, Sectors, Target, compose, staged, verify_mapping
from verify_r23 import DISCS, check_sectors, stream_hash

ART='7bbcfdc9883d4038eb3fa21f6607a2203f87cad0d268de935f8f64c26f1c0c53'
TABLE='8194de22095c719b233acbac75e9756b6641e2cf3056e3e493fdd2e22610cd3b'
U=(6,14,22,31,39,47,56,64,72,80)
WIDTH=(7,6,8,8,8,8,7,8,8,8)


# Palette indices at the five output rows. Preserve the original eight-column
# advance and the bearing on 1. Taper the curves, keep the centers of 6 and 9
# open on opposite sides and leave the last column of every advance clear.
ROWS=(
    ('08dcd80', '9e101e9', 'dc000cd', '9e101e9', '08dcd80'),  # 0
    ('002be2', '4ccbe2', '000be2', '000be2', '000be2'),  # 1
    ('09dcbc90', '0b3009e0', '0002bd60', '07db1000', '0dcccbc0'),  # 2
    ('6dcbc900', '33008e40', '00bcca10', '330006e0', '6dcbc930'),  # 3
    ('0005cd20', '009c9e20', '4e807e20', 'dccccec0', '00008e20'),  # 4
    ('0bccccb0', '0ea00000', '0dcbbd70', '040005e0', '09cbcc60'),  # 5
    ('09dcb80', 'ae10000', 'dcbccd6', 'bc100bc', '09cbc91'),  # 6
    ('0cbbbcd0', '00006e40', '0006d900', '004dc000', '00bd3000'),  # 7
    ('08dcc800', '0e900ae0', '05ccc500', '1eb00bd0', '08ccc800'),  # 8
    ('19cbc900', 'cb000cb0', '6dccbcd0', '00001ea0', '08bcd900'),  # 9
)


def fit(art,table,blank=False):
    require(sha256(art).hexdigest()==ART and sha256(table).hexdigest()==TABLE,
            'Unexpected R23 graphics or sprite directory')
    start,=unpack_from('<I',art,0x90)
    require(art[start+4:start+8]==b'wind' and
            unpack_from('<I4H',art,start+64)==(13580,832,0,64,106),'Wrong wind TIM')
    levels=[(c>>5)&31 for c in unpack_from('<16H',art,start+32)]
    require(levels==[0,11,*range(11,25)],'Wrong shade ramp')
    output=bytearray(art)
    for d in range(10):
        left,top,u,v,pal,w,h,page=unpack_from('<hhBBHBBH',table,0x37b0+16*d)
        require((left,top,u,v,pal,w,h,page&511)==(int(d==1),0,U[d],20,0x34f6,WIDTH[d],10,13),
                'Unexpected digit')
        require(len(ROWS[d])==5 and all(len(row)==w for row in ROWS[d]),'Invalid figure')
        for y in range(5):
            for x in range(w):
                col=u+x
                a=start+76+128*(v+2*y)+col//2
                shift=4*(col%2)
                # Both phases are opaque if nonzero. To expose the true menu
                # behind a figure, clear both. Keep every other first sample.
                index=0 if blank else int(ROWS[d][y][x],16)
                covered=((art[a]|art[a+128])>>shift)&15
                require(not index or covered,'Ink outside the original footprint')
                if not index:
                    output[a]&=~(15<<shift)
                output[a+128]=(output[a+128]&~(15<<shift))|(index<<shift)
    return bytes(output)


def build(src,patch,d,*,blank=False):
    require((sha256(src).hexdigest(),sha256(patch).hexdigest())==DISCS[d],
            'Expected verified R23 patch and matching clean US disc')
    check_sectors(src)
    prior=Target(src,patch)
    sectors=Sectors(prior)
    art=sectors.payload(1010,0,117864)
    revised=fit(art,sectors.payload(1068,0,38904),blank)
    for lba,offset in PAGES:
        require(sectors.payload(lba,offset,len(art),revised)==art,'Menu copies disagree')
    for item in (6185,6189):
        staged(sectors,item,art,revised)
    edits=dict(sectors.edits())
    target=Target(src,compose(prior,edits))
    verify_mapping(prior,target,edits)
    crc,digest=stream_hash(src,target.patch)
    require(crc==int.from_bytes(target.patch[-8:-4],'little'),'Output CRC mismatch')
    print('K'+str(d),sha256(target.patch).hexdigest(),digest)
    return target.patch


if __name__=='__main__':
    parent,one,two,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=False)
    for d,path in enumerate((one,two),1):
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            patch=build(src,(parent/STEM.format(23,d)).read_bytes(),d)
            (out/STEM.format(24,d)).write_bytes(patch)
