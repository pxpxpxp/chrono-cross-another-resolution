"""R17. Reduce paired scanlines in selected US menu caption rectangles."""
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import unpack_from
import sys

from party_spacing import require
from ps1_headings import PAGES, STEM, Sectors, Target, compose, staged, verify_mapping
from verify_r16 import DISCS, check_sectors

ARCHIVE='7643427820aed16996c782513eb67ab6510ba9ea6251934f98554cd48d36d279'
# Local U and absolute V. Only full pairs inside the source rectangle.
# The nine-line INNATE and final "nts" keep their unpaired row.
CAPTIONS={
    b'icon': (0x18, 0x36b6, {
        'Key':(203,8,21,12),'Items':(224,8,31,10),
        'Profile':(131,20,36,10),'Customize':(168,20,60,10),
        'Elements':(126,32,53,10),'Analog':(70,44,40,12),
        'Controller':(110,44,58,10),'DUAL':(168,44,37,12),
        'SHOCK':(208,44,43,12),'TM':(215,57,12,6)}),
    b'wind': (0x90, 0x34f6, {
        'nts':(186,76,19,9),"Member's Condition":(8,85,109,10),
        'Allocate / Use Eleme':(112,95,114,10)}),
    b'maru': (0x98, 0x1832, {
        'ATK':(1,101,26,10),'DEF':(31,101,24,10),'HIT':(59,101,28,10),
        'EVD':(91,101,33,10),'MGC':(128,101,29,10),'M.DEF':(161,101,37,10),
        'INNATE':(202,102,35,9),'STR':(1,115,26,10),'RES':(31,115,26,10),
        'ACC':(60,115,28,10),'AGL':(91,115,23,10),'MAG':(118,115,29,10),
        'M.RES':(151,115,39,10),'STAMINA RECOVERY':(1,129,118,10)})
}


def reduce_rows(src):
    require(sha256(src).hexdigest()==ARCHIVE,'Unexpected R16 menu resource')
    result=bytearray(src)
    for tag,(slot,clut,words) in CAPTIONS.items():
        start=unpack_from('<I',src,slot)[0]
        require(src[start+4:start+8]==tag,'Caption record')
        size,x,y,w,h=unpack_from('<I4H',src,start+64)
        require(w==64 and x in (768,832) and size==12+128*h,'Expected 256-wide 4-bit TIM')
        colors=unpack_from('<16H',src,start+32)
        require(not colors[0] and all(colors[1:]),'Unexpected palette alpha')
        # Estimate uncovered brown at green 4/31. Give thin strokes a
        # slight bias over a box average. Never expand into a blank pair.
        levels=[4]+[(c>>5)&31 for c in colors[1:]]
        def blend(i,j):
            if i==j:
                return i
            a,b=sorted((levels[i],levels[j]))
            return min(range(1,16),key=lambda k:abs(5*levels[k]-2*a-3*b))
        for name,(u,v,width,height) in words.items():
            require(u+width<=256 and y<=v and v+height<=y+h,'Out of bounds')
            for row in range(v-y,v-y+height-1,2):
                for col in range(u,u+width):
                    a=start+76+128*row+col//2
                    shift=(col&1)*4
                    first=(src[a]>>shift)&15
                    second=(src[a+128]>>shift)&15
                    ink=blend(first,second)
                    # These icon sprites start on odd physical lines. Align
                    # against the actual scanout pairs, not the UV origin.
                    # Preserve the bottom edge within the original height.
                    prev=(src[a-128]>>shift)&15 if row>v-y else 0
                    if name in ('Elements','TM'):
                        ink=blend(prev,first)
                        if row==v-y+height-2:
                            ink=max(ink,second)
                    # Full-width rules on the final scanline of tall titles
                    # must not displace the text baseline. The suffix has a
                    # different origin and its own final unpaired line.
                    if tag==b'wind' and height==10:
                        if row==v-y+height-2:
                            ink=max(1,blend(prev,first))
                        elif row>v-y:
                            ink=blend(first,prev)
                    # All measured stat labels start on odd scanlines.
                    # Bias the earlier sample with a small contribution
                    # from its true scanout partner. Do not grow counters
                    # or fill a blank pair. Leave the 9-line badge alone.
                    if tag==b'maru' and height==10 and ink:
                        score=levels[prev]+6*levels[first]+3*levels[second]
                        ink=min(range(1,16),key=lambda k:abs(10*levels[k]-score))
                    # Single-sample icon captions need the result on both
                    # phases. In the two-pass route only the last (opaque)
                    # phase needs changing. Leave the first scanline intact.
                    for k in ((a,a+128) if tag==b'icon' else (a+128,)):
                        result[k]=(result[k]&~(15<<shift))|(ink<<shift)
    return bytes(result)


def build(source,parent,d):
    require(sha256(source).hexdigest()==DISCS[d][0] and sha256(parent).hexdigest()==DISCS[d][1],
            'Expected clean US BIN and its R16 patch')
    check_sectors(source)
    prior=Target(source,parent)
    s=Sectors(prior)
    original=s.payload(1010,0,117864)
    art=reduce_rows(original)
    for lba,offset in PAGES:
        require(s.payload(lba,offset,len(art),art)==original,'Direct or cached copy differs')
    for key in (6185,6189):
        staged(s,key,original,art)
    edits=dict(s.edits())
    q=Target(source,compose(prior,edits))
    verify_mapping(prior,q,edits)
    print('US',d,len(edits),'edited bytes including parity',sha256(q.patch).hexdigest())
    return q.patch


if __name__=='__main__':
    base,first,second,out=map(Path,sys.argv[1:])
    patches={}
    for d,src in enumerate([first,second],1):
        with src.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as source:
            patches[d]=build(source,(base/STEM.format(16,d)).read_bytes(),d)
    out.mkdir(exist_ok=False)
    for d,q in patches.items():
        (out/STEM.format(17,d)).write_bytes(q)
