"""Check graphics, packed stages, caller integrity and the full US disc delta against R14."""
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import unpack, unpack_from
import sys

from native_items import graphics
from party_spacing import decoded_overlay, seal
from ps1_bars import stage, modules
from ps1_headings import (ARCHIVE, DIRECTORY, FIELDS, LAYOUT, PAGES, PIXELS, TABLES, STEM,
                          Sectors, Target, letters, PAYLOAD)
from ps1_native_ink import USFO
import verify_r14
import verify_r15


def art_test(a,b,d,e):
    assert sha256(a).hexdigest()==ARCHIVE and sha256(d).hexdigest()==DIRECTORY
    assert sha256(b[unpack_from('<I',b,0xb0)[0]+4:]).hexdigest()==USFO
    assert d[0x8d34:]==e[0x8d34:]
    # Test each changed nibble, including transparent areas and the unused half
    # of the edge bytes. The s addresses the last five rows of Accessories.
    mask=bytearray(len(a))
    for word,(x,y,w,h) in LAYOUT.items():
        lines=letters(word)
        for v in range(h):
            for u in range(w):
                k=PIXELS+(y+v)*128+(x+u)//2
                shift=((x+u)&1)*4
                assert (b[k]>>shift)&15==lines[v//2][u]
                assert bool(mask[k]&(15<<shift))==(word=='s')
                mask[k]|=15<<shift
    assert all(not ((x^y)&~z) for x,y,z in zip(a,b,mask))
    offsets={pos:name for name,items in FIELDS.items() for pos in items}
    assert len(offsets)==15
    for data in (d,e):
        # Check every candidate using the same CLUT and 4-bit texture page.
        for pos in range(0,len(data)-11,2):
            x,y,u,v,clut,w,h,page=unpack_from('<hhBBHBBH',data,pos)
            if clut!=0x36b6 or page&0x19f!=12:
                continue
            if any(u<l+dx and l<u+w and v<t+dy and t<v+h for l,t,dx,dy in LAYOUT.values()):
                assert pos in offsets,hex(pos)
    restored=bytearray(e)
    for pos,word in offsets.items():
        x,y,u,v,clut,w,h,page=unpack_from('<hhBBHBBH',e,pos)
        assert clut==0x36b6 and page&0x19f==12
        assert (u,v,w,h)==LAYOUT[word]
        assert (x,y)=={'Weapon':(36,-2),'Armor':(38,-2),'Accessories':(36,-2),'s':(78,0)}[word]
        for start,end in ((0,6),(8,10)):
            restored[pos+start:pos+end]=d[pos+start:pos+end]
    assert restored==d
    print('15 sprite references. Only heading texels and positions/dimensions changed.',
          'Both sampling phases, shared s, USFO, palette and glyph table checked.')


def test_disc(old,new,clean,disc,*,revs=(14,15),checks=(verify_r14,verify_r15),audit=art_test):
    p,q=[(folder/STEM.format(rev,disc)).read_bytes() for folder,rev in zip((old,new),revs)]
    for patch,v in zip((p,q),checks):
        assert sha256(patch).hexdigest()==v.DISCS[disc][1]
    main,font,header,overlay=modules(p)
    assert modules(q)==(main,font,header,overlay)
    with clean.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
        assert sha256(src).hexdigest()==checks[1].DISCS[disc][0]
        checks[1].check_sectors(f)
        a,b=Target(src,p),Target(src,q)
        prior,now=Sectors(a),Sectors(b)
        assert a.size==b.size
        allowed={}
        def allow(lba,offset,size):
            while size:
                sec,i=divmod(lba*PAYLOAD+offset,PAYLOAD)
                n=min(size,PAYLOAD-i)
                allowed.setdefault(sec,bytearray(PAYLOAD))[i:i+n]=b'\xff'*n
                size-=n
                offset+=n
        art,records=[],[]
        for copies,size,keys,result in ((PAGES,117864,(6185,6189),art),
                                        (TABLES,38904,(6186,6190),records)):
            for lba,offset in copies:
                allow(lba,offset,size)
            for s,patch in ((prior,p),(now,q)):
                direct,cache=[s.payload(lba,off,size) for lba,off in copies]
                assert direct==cache
                result.append(direct)
                if copies==TABLES:
                    assert direct==graphics(patch)
                for key in keys:
                    lo,hi=unpack('<II',s.payload(24,key*4,8))
                    first=lo&0x7fffff
                    n=((hi&0x7fffff)-first)*PAYLOAD
                    allow(24,key*4+3,1)
                    allow(first,0,n)
                    payload=s.payload(first,0,n)
                    end=(unpack_from('<I',payload)[0]+7)&~7
                    assert decoded_overlay(payload,size,True)[0]==direct
                    if copies==PAGES:
                        assert stage(s,key,main+font)==payload[:end]
                        tail=payload[end:end+4+unpack_from('<I',payload,end)[0]]
                        if s is prior:
                            old_tail=tail
                        else:
                            assert tail==old_tail
                    else:
                        assert not any(payload[end:]) and n-end==(lo>>24)*8
        audit(*art,*records)
        digest=sha256()
        changes=set()
        for pos in range(0,b.size,2352*256):
            n=min(2352*256,b.size-pos)
            before,after=a.read(pos,n),b.read(pos,n)
            digest.update(after)
            if before==after:
                continue
            for j in range(0,n,2352):
                u,v=before[j:j+2352],after[j:j+2352]
                if u==v:
                    continue
                k=(pos+j)//2352
                assert k in allowed and u[:24]==v[:24] and seal(v)==v
                assert all(ok or x==y for x,y,ok in zip(u[24:],v[24:],allowed[k]))
                changes.add(k)
        assert checks[1].stream_hash(src,q)[1]==digest.hexdigest()
        print('US',disc,len(changes),'changed sectors. EDC/ECC, copies, packed stages,',
              'renderer, overlay and font passed. Output',digest.hexdigest())
        return [sha256(chunk).hexdigest() for chunk in (art[1],records[1])]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    old,new,one,two=map(Path,sys.argv[1:])
    result=[test_disc(old,new,src,d) for d,src in enumerate((one,two),1)]
    assert result[0]==result[1]
    print('Matching archive and directory on both discs',*result[0])
