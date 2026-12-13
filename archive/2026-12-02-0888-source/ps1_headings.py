"""R15. Small, hand-fitted labels in the existing menu texture. Requires R14 and clean US inputs."""
from hashlib import sha256
from pathlib import Path
from struct import unpack_from, pack_into
from mmap import ACCESS_READ, mmap
import sys

from audit_hp_spacing import repack
from party_spacing import decoded_overlay, require, PAYLOAD
from ps1_margins import Sectors, Target, compose, verify_mapping, STEM
from verify_r14 import DISCS, check_sectors

# Original small lettering for the three headings. Values are 4-bit indices
# into the existing menu palette. The body is five lines tall. A/W use six,
# the dot on i has one clear row, and the descender on p uses the seventh.
GLYPHS = {
    'W': ('F6..E..6F','D9.5F5.9D','BC.9A9.CB','6F4C.C4F6','3EDE.EDE3','.ED...DE.'),
    'A': ('..9F9..','..E8E..','.AB.BA.','.F4.4F.','6FFFFF6','EC...CE'),
    'e': ('.BEEC.','EC..AD','FFFFFE','EB....','.CEEEA'),
    'a': ('9EEE9','...9E','AEFFE','EB.9E','9EECE'),
    'p': ('EBEE8','EB.7F','EB.7F','EB.7F','EFEE8','EB...'),
    'o': ('.DEED.','EC..CE','EB..BE','EC..CE','.DEED.'),
    'n': ('ECED5','EB.9F','EB.9F','EB.9F','EB.9F'),
    'r': ('EADE','FF6.','EB..','EB..','EB..'),
    'm': ('FCECDE9','E7.E.9E','E7.E.9E','E7.E.9E','E7.E.9E'),
    'c': ('.CEEA','EC...','EC...','EC...','.CEEA'),
    's': ('.BEEEA','EB....','.CEEC.','....BE','AEEEB.'),
    'i': ('DE','..','CE','CE','CE','CE'),
}
# Existing icon page. All positions are in 4-bit texels. The spare area over
# Accessories lets us fit the extra row without growing the texture or moving
# frame art. The plural suffix uses our last s, independently of Elements.
LAYOUT = {'Weapon':(129,2,41,14),'Armor':(171,2,32,12),'Accessories':(43,32,69,12),
          's':(106,34,6,10)}
FIELDS = {
    'Weapon':(0x3de4,0x47e0,0x709c,0x7870),
    'Armor':(0x3f08,0x4910,0x7244,0x79dc),
    'Accessories':(0x32cc,0x4014,0x4a70,0x6168,0x73ec,0x7b48),
    's':(0x47b0,),
}
ARCHIVE='47717f1a49f0221ca2c1d96c7c26dea2e426b4f2ff2881b4ecf3a6c69b930e95'
DIRECTORY='e0be88e430e8216c948cb57d4905e6ff3215dbf7c592fdceebca516e665e8fab'
PIXELS=0x1824+76
PAGES=((1010,0),(5113,0x26fa8))
TABLES=((1068,0),(5113,0x43c10))


def letters(word):
    _,_,width,height=LAYOUT[word]
    grid=[bytearray(width) for _ in range(height//2)]
    col=0
    for char in word:
        rows=GLYPHS[char]
        top=0 if char in 'AWi' or word=='s' else 1
        for j,line in enumerate(rows):
            require(len(line)==len(rows[0]) and col+len(line)<=width,'Heading overflow')
            for i,value in enumerate(line):
                grid[top+j][col+i]=int(value.replace('.','0'),16)
        col+=len(rows[0])+1
    require(col-1==width,'Unexpected width for '+word)
    return grid


def redraw(archive,directory):
    require(sha256(archive).hexdigest()==ARCHIVE and sha256(directory).hexdigest()==DIRECTORY,
            'Expected original PS1 layout graphics')
    pixels=bytearray(archive)
    records=bytearray(directory)
    for word,(x,y,w,h) in LAYOUT.items():
        if word!='s':
            for j,line in enumerate(letters(word)):
                # Duplicate each row so either sample phase produces the same ink.
                for v in (y+2*j,y+2*j+1):
                    for i,c in enumerate(line):
                        at=PIXELS+v*128+(x+i)//2
                        bit=((x+i)&1)*4
                        pixels[at]=(pixels[at] & ~(15<<bit)) | (c<<bit)
        for pos in FIELDS[word]:
            # Preserve palette, texture page, primitive flags and command order.
            # The armor icon protrudes two texels farther to the right.
            left,top={'Weapon':(36,-2),'Armor':(38,-2),
                      'Accessories':(36,-2),'s':(78,0)}[word]
            pack_into('<hhH',records,pos,left,top,x+256*y)
            pack_into('BB',records,pos+8,w,h)
    return bytes(pixels),bytes(records)


def staged(s,index,before,after):
    start,next_=unpack_from('<II',s.payload(24,index*4,8))
    first=start&0x7fffff
    budget=((next_&0x7fffff)-first)*PAYLOAD
    original=s.payload(first,0,budget)
    split=(unpack_from('<I',original)[0]+7)&~7
    require(decoded_overlay(original,len(before),True)[0]==before,'Unexpected staged resource')
    tail=b''
    if index in (6185,6189):
        # The renderer and font immediately follow the compressed texture.
        # Keep the complete length-prefixed stream without recompressing it.
        tail=original[split:split+4+unpack_from('<I',original,split)[0]]
    end=split+len(tail)
    require(not any(original[end:]) and (budget-end)//8==start>>24,'Unexpected stage padding')
    body=repack(after)
    require(decoded_overlay(body,len(after),True)[0]==after,'In-place expansion failed')
    output=body.ljust((len(body)+7)&~7,b'\0')+tail
    free=(budget-len(output))//8
    require(0<=free<=255,'Resource does not fit the fixed stage')
    s.payload(first,0,budget,output.ljust(budget,b'\0'))
    s.payload(24,index*4+3,1,bytes([free]))
    print('Index',index,'payload',len(output),'of',budget,'unused units',free)


def build(source,parent,d):
    require(sha256(source).hexdigest()==DISCS[d][0] and sha256(parent).hexdigest()==DISCS[d][1],
            'Expected clean US BIN and its R14 patch')
    check_sectors(source)
    prior=Target(source,parent)
    s=Sectors(prior)
    original,records=s.payload(1010,0,117864),s.payload(1068,0,38904)
    art,table=redraw(original,records)
    for copies,indices,old,new in ((PAGES,(6185,6189),original,art),
                                   (TABLES,(6186,6190),records,table)):
        for lba,offset in copies:
            require(s.payload(lba,offset,len(new),new)==old,'Direct or cached copy differs')
        for idx in indices:
            staged(s,idx,old,new)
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
            patches[d]=build(source,(base/STEM.format(14,d)).read_bytes(),d)
    out.mkdir(exist_ok=False)
    for d,q in patches.items():
        (out/STEM.format(15,d)).write_bytes(q)
