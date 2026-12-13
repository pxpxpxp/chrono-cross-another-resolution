"""Check graphics, packed stages, caller integrity and the full US disc delta against R16."""
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import unpack, unpack_from
import sys

from native_items import graphics
from party_spacing import decoded_overlay, seal
from ps1_bars import stage, modules
from ps1_headings import LAYOUT, PAGES, TABLES, STEM, Sectors, Target, PAYLOAD
from ps1_caption import ARCHIVE, CAPTIONS, reduce_rows
from ps1_native_ink import USFO
import verify_r16
import verify_r17


def art_test(a,b,d,e):
    assert sha256(a).hexdigest()==ARCHIVE and b==reduce_rows(a)
    assert sha256(b[unpack_from('<I',b,0xb0)[0]+4:]).hexdigest()==USFO
    assert d==e
    mask=bytearray(len(a))
    total=0
    for tag,(slot,clut,words) in CAPTIONS.items():
        start=unpack_from('<I',a,slot)[0]
        y=unpack_from('<H',a,start+70)[0]
        for name,(x,v,w,h) in words.items():
            total+=1
            if tag==b'icon':
                assert all(x+w<=u or x>=u+width or v+h<=t or v>=t+height
                           for u,t,width,height in LAYOUT.values())
            found=False
            for off in range(0,len(d)-11,2):
                u0,v0,c,w0,h0,p=unpack_from('<BBHBBH',d,off+4)
                if c!=clut or p&0x19f!=(13 if tag==b'wind' else 12):
                    continue
                if u0>=x+w or u0+w0<=x or v0>=v+h or v0+h0<=v:
                    continue
                if (u0,v0,w0,h0)==(x,v,w,h):
                    found=True
                else:
                    assert name=='Elements' and (u0,v0,w0,h0)==(126,32,46,10)
            assert found,name
            count=0
            for col in range(x,x+w):
                for line in range(0,h-1,2):
                    i=start+76+128*(line+v-y)+col//2
                    shift=4*(col%2)
                    def pair(data):
                        return tuple((data[k]>>shift)&15 for k in (i,i+128))
                    old,new=pair(a),pair(b)
                    if tag==b'icon':
                        assert new[0]==new[1]
                    else:
                        assert old[0]==new[0]
                    if name not in ('Elements','TM') and tag!=b'wind':
                        assert bool(any(old))==bool(any(new))
                    count+=old!=new
                    for index in (i,i+128):
                        assert not mask[index]&(15<<shift)
                        mask[index]|=15<<shift
            assert count>0,name
    assert all(not ((x^y)&~z) for x,y,z in zip(a,b,mask))
    print(total,'fixed caption rectangles. UVs, palettes, R15 headings, USFO and directory unchanged.')


def test_disc(old,new,clean,disc):
    p,q=[(folder/STEM.format(rev,disc)).read_bytes() for folder,rev in ((old,16),(new,17))]
    for patch,v in ((p,verify_r16),(q,verify_r17)):
        assert sha256(patch).hexdigest()==v.DISCS[disc][1]
    main,font,header,overlay=modules(p)
    assert modules(q)==(main,font,header,overlay)
    with clean.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
        assert sha256(src).hexdigest()==verify_r17.DISCS[disc][0]
        verify_r17.check_sectors(f)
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
            if copies==PAGES:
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
                    if copies==PAGES:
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
        art_test(*art,*records)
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
        assert verify_r17.stream_hash(src,q)[1]==digest.hexdigest()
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
