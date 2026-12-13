"""Read the US TIM in memory from the pinned private patches. Do not export pixels."""
from hashlib import sha256
from struct import unpack_from
import numpy as np

from party_spacing import decoded_overlay, parse, projection, raw_offset, require
from test_ps1_card_disc import DIGEST
from ps1_tracking import STEM, R4
from native_items import graphics
from test_origins import modules
from cached_text import extract

DRP = '47717f1a49f0221ca2c1d96c7c26dea2e426b4f2ff2881b4ecf3a6c69b930e95'
USFO = '6520274d526979911ed144a73d2a6b35d8d76e773033955a14e6ce6689a92731'


def texture(patch, expected_drp=DRP):
    read = projection(patch,parse(patch)[3])
    def block(lba,start,count):
        # A source-copy byte would be None and reject the entire read.
        return bytes(read(raw_offset(lba,i)) for i in range(start,start+count))
    def catalog(n):
        return int.from_bytes(block(24,n*4,4),'little') & 0x7fffff
    bank = catalog(6108)
    addr,size = unpack_from('<II',block(bank,24,8))
    require((bank,addr,size)==(5113,0x804a6fa8,0x1cc68),'Wrong graphics cache')
    data = block(bank,addr-0x80480000,size)
    require(sha256(data).hexdigest()==expected_drp and data.startswith(b'drp\0'),'Wrong archive')
    for key in (6185,6189):
        a,b = catalog(key),catalog(key+1)
        require(b-a==47,'Unexpected stage length')
        packed = block(a,0,(b-a)*2048)
        require(decoded_overlay(packed,size)[0]==data,'Staged texture differs')
    tail = unpack_from('<I',data,0xb0)[0]+4
    record = data[tail:]
    require(record[:4]==b'usfo' and sha256(record).hexdigest()==USFO,'Unexpected US font')
    require(unpack_from('<III4H',record,8)==(16,8,44,512,176,16,1),'Unexpected TIM CLUT')
    require(unpack_from('<I4H',record,60)==(20492,512,0,64,160),'Unexpected 4-bit page')
    colors = np.frombuffer(record,'<u2',16,28)
    require(colors[0]==0 and np.all(colors[1:]!=0),'Unexpected transparency')
    rgb5 = np.stack([(colors>>i)&31 for i in (0,5,10)],axis=1).astype(int)
    packed = np.frombuffer(record,np.uint8,offset=72)
    pixels = np.stack((packed&15,packed>>4),axis=1).reshape(160,256)
    return rgb5,pixels,data


def pinned(r4,r8):
    for disc in (1,2):
        for folder,rev,digest in ((r4,4,R4),(r8,8,DIGEST)):
            patch = (folder/STEM.format(rev,disc)).read_bytes()
            require(sha256(patch).hexdigest()==digest[disc],'Wrong BPS')
            palette,page,archive = texture(patch)
            gfx = graphics(patch)
            require(gfx[0x8d34:0x8d38]==b'usfo' and
                    unpack_from('<4H',gfx,0x8d40)==(512,0,512,176),'Wrong directory')
            if (disc,rev)==(1,4):
                directory = gfx[0x8d34:]
            require(directory==gfx[0x8d34:],'Changed glyph table')
            if rev==8:
                parts = modules(patch),gfx,extract(patch)
                if disc==1:
                    first = parts
                require(parts==first,'R8 US modules differ')
            print('Disc',disc,'R'+str(rev),'cache and both stages agree',flush=True)
    print('Native US font SHA-256',USFO,flush=True)
    return (*first, Ink(palette,page,archive))


class Ink:
    """Axis-aligned neutral quads. Opaque nonzero texels, no dither or filtering."""
    def __init__(self,palette,page,archive):
        self.archive = archive
        self.page = page
        self.palette = palette

    def quad(self,q):
        x,y = q[1]&65535,q[1]>>16
        w,h = (q[3]&65535)-x,(q[5]>>16)-y
        u,v = q[2]&255,q[2]>>8&255
        gain = q[0]&255
        assert q[0]==0x2c000000+gain*0x10101 and q[2]>>16==0x2c20 and q[4]>>16==8
        assert (q[4]&65535)-(q[2]&65535)==w and q[8]==q[6]+w
        step,rem = divmod(q[6]-(q[2]&65535),256*h)
        assert not rem and step in (1,2)
        idx = self.page[v:v+step*h:step,u:u+w]
        assert idx.shape==(h,w)
        # RGB555 channel modulation truncated individually, reported on a 0..248 scale.
        return x,y,(np.minimum(31,self.palette*gain//128)*8).mean(axis=1)[idx]

    def pair(self,cmds):
        x,y,a = self.quad(cmds[0])
        u,v,b = self.quad(cmds[1])
        assert (x,y)==(u,v) and a.shape[1]==b.shape[1] and len(a)-len(b) in (0,1)
        a[:len(b)] = np.where(b>0,b,a[:len(b)])
        return x,y,a


    def art(self,q,phase=0,*,suji_origin=None):
        """Sample a known 4-bit TIM with the packet's actual page and CLUT."""
        banks = {0x36b6:b'icon',0x1832:b'maru',0x34f6:b'wind',0x35f6:b'lbut',0x35b6:b'lrke'}
        if suji_origin is not None:
            banks[0x3636] = b'suji'
        bank = banks[q[2]>>16]
        addr, = [a+4 for a in unpack_from('<42I',self.archive,12)
                 if self.archive[a+4:a+8]==bank]
        record = self.archive[addr:]
        tag,flags,n,cx,cy,cw,ch = unpack_from('<III4H',record,8)
        assert (tag,flags,n,cw,ch)==(16,8,44,16,1)
        assert (cx//16+64*cy)==q[2]>>16
        colors = np.frombuffer(record,'<u2',16,28)
        assert colors[0]==0 and np.all(colors[1:]!=0)
        size,bx,by,bw,bh = unpack_from('<I4H',record,60)
        if bank==b'suji':
            # The archived sign matches UV relative to page 13. Require explicit opt-in.
            assert (bx,by,bw,bh)==(851,162,40,12) and suji_origin==(832,0)
            bx,by = suji_origin
        assert size==12+2*bw*bh
        packed = np.frombuffer(record,np.uint8,size-12,72)
        tex = np.stack((packed&15,packed>>4),axis=1).reshape(bh,4*bw)
        palette = np.stack([(colors>>i)&31 for i in (0,5,10)],axis=1).astype(int)
        page = q[4]>>16
        u = (q[2]&255)+4*(64*(page&15)-bx)
        v = (q[2]>>8&255)+256*((page>>4)&1)-by
        x,y = q[1]&65535,q[1]>>16
        w,h = (q[3]&65535)-x,(q[5]>>16)-y
        height = (q[6]-(q[2]&65535))//256
        assert (q[4]&65535)==(q[2]&65535)+w and 0<=u<=bw*4-w
        assert q[0]==0x2c000000+(q[0]&255)*0x10101
        rows = v+(2*np.arange(h)*height+phase*h)//(2*h)
        assert 0<=rows.min()<=rows.max()<bh
        idx = tex[rows,u:u+w]
        return x,y,((palette*(q[0]&255)//128)*8).mean(axis=1)[idx]
