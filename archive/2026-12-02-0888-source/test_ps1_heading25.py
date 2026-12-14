"""R25 host proofs. Run with 1.5 (R24) and Heading Test folders and clean US BINs."""
from hashlib import sha256
from mmap import ACCESS_READ,mmap
from pathlib import Path
from struct import unpack_from
import sys
import numpy as np

from ps1_heading25 import HEADINGS,HEIGHT,CAP,PIXELS,run,converter,STEM,DISCS,modules
from ps1_headings import Sectors,Target
from party_spacing import decoded_overlay
from test_ps1_layout import Frame
from test_ps1_digit23 import resources
from test_recovery import packet
from build_menu_type import CHECK_LOAD,MAIN_COPIES,stage,load_t3
from package_ps1_heading25 import PATCHES


def read(src,patch):
    art,table,_=resources(src,patch)
    main,font,extra,code=modules(patch)
    s=Sectors(Target(src,patch))
    assert all(s.payload(lba,off,len(main))==main for lba,off in MAIN_COPIES)
    assert code[CHECK_LOAD:CHECK_LOAD+8]==load_t3(sum(main))
    assert unpack_from('<I',s.payload(5113,112,4))[0]==sum(main)
    for i in (6186,6190):
        lo,hi=unpack_from('<II',s.payload(24,i*4,8))
        top=lo&0x7fffff
        body=s.payload(top,0,((hi&0x7fffff)-top)*2048)
        assert decoded_overlay(body,len(table),True)[0]==table
        stage(s,i-1,main+font)
    return art,table,main,font,extra,code


def inspect(old,new):
    a,t,base,font,extra,code=old
    b,r,main,f,h,c=new
    assert (font,extra)==(f,h)
    assert main==converter(base)
    assert c[:CHECK_LOAD]==code[:CHECK_LOAD] and c[CHECK_LOAD+8:]==code[CHECK_LOAD+8:]
    assert a[:PIXELS]==b[:PIXELS] and a[PIXELS+128*106:]==b[PIXELS+128*106:]
    def unpack(data):
        v=np.frombuffer(data,'uint8',128*106,PIXELS)
        return np.stack([v&15,v>>4],1).reshape(106,256)
    before,after=map(unpack,(a,b))
    allowed=np.zeros_like(before,bool)
    table=bytearray(t)
    palette=(np.array(unpack_from('<16H',b,PIXELS-44))>>5)&31
    assert HEIGHT==9 and CAP==7
    bounds=[]
    for k,(text,starts,parts) in HEADINGS.items():
        title=[]
        for pos,u,v,width,source_height in parts:
            x,y,U,V,clut,w,hh,page=unpack_from('<hhBBHBBH',r,pos)
            assert (U,V,w,hh,clut)==(u,49 if pos==0x3ac8 else v,width,9,0x34f6)
            assert (page&0x19f)==13 and (y==-6 if k==5 else y==-16)
            assert U+w<=256 and V+hh<=106
            box=np.s_[V:v+source_height,U:U+w]
            assert not allowed[box].any() and not before[V:v,U:U+w].any()
            allowed[box]=True
            table[pos+2:pos+4]=r[pos+2:pos+4]
            if pos==0x3ac8:
                table[pos+5]=49
            table[pos+9]=9
            title.append(after[V:V+hh,U:U+w])
            bounds.append(pos)
        ink=palette[np.hstack(title)]
        assert np.all(ink[8]==18)
        gaps=[]
        for char,left,right in run(k):
            cell=ink[:8,left:right]
            yy,xx=np.nonzero(cell>=16)
            assert len(xx)>0 and cell[:,-1].max()==0
            if char.isupper() or char in "bdfhil/":
                assert yy.min()==0
            if char not in "gpqy":
                assert not cell[7].any()
            if char in 'eoadb':
                assert (cell[3:6,1:-1]==0).any()
            if char=='i':
                assert not cell[1].any()
            if char!="'":
                assert cell[6].max()>=16
            if char=='M':
                assert cell[0,2:6].max()==0 and np.all(cell[:7,[0,7]]>=16)
            if char=='m':
                assert np.all(cell[4:7,[2,5]]==0)
            if char=='/':
                gaps=[left+xx.min()-last-1,right-left-1-xx.max()]
            last=left+xx.max()
        if k==42:
            assert gaps==[3,3]
            assert not ink[7].any()
        print(k,text,ink.shape[1],'columns',len(starts),'glyphs, full rule and clear letter gaps')
    assert bytes(table)==r and not (before[~allowed]!=after[~allowed]).any()
    # Rule out an unlisted WIND descriptor overlapping any of the new texels.
    controls=set()
    for pos in range(len(t)-11):
        _,_,u,v,p,w,hh,page=unpack_from('<hhBBHBBH',t,pos)
        if p!=0x34f6 or page&0x19f!=13 or pos in bounds:
            continue
        assert not allowed[v:v+hh,u:u+w].any(),hex(pos)
        if 0<w<=192 and 0<hh<32 and u+w<=255 and v+hh<=106:
            controls.add((0,0,u+v*256,p,w,hh,page&511))
    print('Allowed texels',allowed.sum(),'modified texels',(before!=after).sum())
    count=0
    for mode in range(9):
        m=Frame(main,b'',mode,0,0,0)
        for pos in bounds:
            desc=unpack_from('<hhHHBBH',r,pos)
            dx,dy,uv,pal,w,height,page=desc
            for quad in (True,False):
                cmds=packet(desc,16 if pos==0x34a0 else 490,25 if pos==0x34a0 else 35,quad,96)
                for gain in (128,78,0):
                    a=list(cmds[-1])
                    a[0]=a[0]&0xff000000 | gain*0x10101
                    out=m.draw(cmds[:-1]+[a])
                    z=out[-1]
                    assert len(out)==len(cmds) and z[0]==0x2c000000+gain*0x10101
                    assert [i>>16 for i in z[1::2]]==[9,9,18,18]
                    assert [i&65535 for i in z[2::2]]==[uv,uv+w,uv+9*256,uv+w+9*256]
                    assert z[1]&65535==a[1]&65535 and z[3]-z[1]==w
                    count+=1
    print(count,'renderer checks, all ten pieces, nine modes, three gains, sprite and quad')
    a=Frame(base,b'',0,0,0,0)
    for desc in sorted(controls):
        for quad in (False,True):
            batch=packet(desc,42,37,quad,96)
            assert m.draw(batch)==a.draw(batch),desc
    print(len(controls)*2,'other WIND cases unchanged')


if __name__=='__main__':
    assert __debug__
    parent,candidate,one,two=map(Path,sys.argv[1:])
    for disc,source in enumerate((one,two),1):
        a,b=[(dir/STEM.format(i,disc)).read_bytes() for dir,i in ((parent,24),(candidate,25))]
        assert sha256(b).hexdigest()==PATCHES[disc]
        with source.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            assert (sha256(src).hexdigest(),sha256(a).hexdigest())==DISCS[disc]
            pair=read(src,a),read(src,b)
        if disc==1:
            reference=pair
            inspect(*pair)
        assert pair==reference
        print('US Disc',disc,'resources verified in resident, cache and both compressed copies')
