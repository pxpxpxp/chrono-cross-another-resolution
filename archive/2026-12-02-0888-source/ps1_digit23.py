"""R23. Restore the upper curves of the small US menu digits on the R22 pair."""
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import unpack_from
import sys

from party_spacing import require
from ps1_headings import PAGES, STEM, Sectors, Target, compose, staged, verify_mapping
from verify_r22 import DISCS, check_sectors, stream_hash

ART='832e01b0621bf9b5dfb776b2223b79191b2c69e0a0d557e25179771d41f9607e'
TABLE='8194de22095c719b233acbac75e9756b6641e2cf3056e3e493fdd2e22610cd3b'
EXPECTED=(9,25,26,33,34,59,60,75,76,83,84)


def fit(art,table):
    require(sha256(art).hexdigest()==ART and sha256(table).hexdigest()==TABLE,
            'Unexpected R22 graphics or sprite directory')
    start,=unpack_from('<I',art,0x90)
    require(art[start+4:start+8]==b'wind' and
            unpack_from('<I4H',art,start+64)==(13580,832,0,64,106),'Wrong wind TIM')
    levels=[(c>>5)&31 for c in unpack_from('<16H',art,start+32)]
    require(levels==[0,11,*range(11,25)],'Wrong shade ramp')
    output=bytearray(art)
    changed=[]
    for digit in range(10):
        _,_,u,v,pal,w,h,page=unpack_from('<hhBBHBBH',table,0x37b0+16*digit)
        require((v,pal,h,page&0x19f)==(20,0x34f6,10,13) and u+w<=88,'Unexpected digit')
        for x in range(u,u+w):
            a=start+76+128*v+x//2
            shift=4*(x%2)
            first,second=[levels[(art[i]>>shift)&15] for i in (a,a+128)]
            # The opaque second pass can replace a bright first row with a
            # dim inside edge. Keep the original silhouette and transparency.
            if first==24 and 0<second<20:
                shade=(3*first+second+2)//4
                idx=levels.index(shade)
                output[a+128]=(output[a+128]&~(15<<shift))|(idx<<shift)
                changed.append(x)
    require(tuple(changed)==EXPECTED,'Unexpected stroke locations')
    return bytes(output)


def build(src,patch,d):
    require((sha256(src).hexdigest(),sha256(patch).hexdigest())==DISCS[d],
            'Expected verified R22 patch and matching clean US disc')
    check_sectors(src)
    prior=Target(src,patch)
    sectors=Sectors(prior)
    art=sectors.payload(1010,0,117864)
    revised=fit(art,sectors.payload(1068,0,38904))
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
            patch=build(src,(parent/STEM.format(22,d)).read_bytes(),d)
            (out/STEM.format(23,d)).write_bytes(patch)
