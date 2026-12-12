"""Trace the overlay text loop with mock glyph metrics. Do not infer live call routing."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from build_party_hp import BASE, resources
from menu_caller import Caller, TEXT
from menu_text_metrics import modules, cstring
from test_alphabet import run


class Lines(Caller):
    stops=(0x801d5f2c,)

    def start(self,r,m):
        self.regions=((BASE,self.main),)
        r[17],r[21],r[22],r[29]=TEXT,self.x,self.y,0xc000
        m.update({0x800e6908:0x30000,0x8007ee0c:0,0xc044:0x808080})
        for i in range(1,161):
            off=0x200+i*16
            m[0x30000+12+2*(i-1)]=off
            m[0x30000+off]=1
            m[0x30000+off+4]=0
            m[0x30000+off+12]=self.width-1
        return 0x801d5cb0   # after stack and brightness setup

    def instruction(self,pc):
        if pc in (0x801d562c,0x801d5630):
            return 0x03e00008 if pc==0x801d562c else 0
        assert 0x801d5cb0<=pc<0x801d5f2c
        return unpack_from('<I',self.main,pc-BASE)[0]

    def observe(self,pc,r,m):
        if pc==0x801d562c:
            self.draws.append((r[4]-self.x,r[5]-self.y,(r[6]-0x30200)//16))
        if pc in self.stops:
            self.result=(r[17]-TEXT,r[18],r[19])


def check(code,m,f,gfx,width):
    def trace(t):
        p=Lines(code,b'',0,42,96,width)
        run(b'',t,0,0,True,call=p)
        assert p.result[0]==len(t)
        return p.draws,p.result[1:]

    for control,x,y in (('',width,0),(' ',width+4,0),('\r',0,18),('\n',0,18),
                        ('\r\n',0,36),('\t',128,0),('\t\t',128,0),('\r\t',128,18)):
        assert trace('M'+control+'m')==([(0,0,30),(x,y,56)],(x+width,y))
    for t in ('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz','0123456789'):
        start={"A":18,"a":44,"0":8}[t[0]]
        assert trace(t)[0]==[(i*width,0,start+i) for i in range(len(t))]
    pos=0x1934
    for _ in range(28):
        end=gfx.index(0,pos+1)
        t=gfx[pos+1:end].decode('ascii')
        title,detail=t.split('\r')
        a,sa=trace(title)
        b,sb=trace(detail)
        assert a and b and sa[1]==sb[1]==0 and b[0][0]==0
        assert trace(t)==(a+[(x,18,g) for x,y,g in b],(sb[0],18))
        pos=end+2
    assert pos==0x1ef5
    long=[cstring(m,off) for off in (0x3aaf,0x3a0c,0x3a24,0x3b46)]
    long.extend([cstring(f,0x5c20),cstring(f,0x5d44),'M'*100])
    for t in long:
        d,(pen,y)=trace(t)
        assert len(d)==len(t.replace(' ','')),(t,d)
        assert all(row==0 for x,row,g in d) and y==0
        assert pen==width*len(d)+4*t.count(' ')
    assert pen>640
    print('Advance',width,'all letters and digits mapped, 28 chapter pairs reset correctly,',
          len(long),'single-line probes, 100 M pen',pen)


def load(path,disc):
    m,f=modules(path,disc)
    _,code,gfx=resources(path.read_bytes())
    return code,m,f,gfx


if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('disc1',type=Path)
    cli.add_argument('disc2',type=Path)
    args=cli.parse_args()
    if not __debug__:
        cli.error('Tests require assertions')
    data=load(args.disc1,1)
    assert data==load(args.disc2,2)
    code=data[0]
    calls=sum(unpack_from('<I',code,i)[0]==0x0c075701 for i in range(0,len(code),4))
    print('Both .888 overlays',sha256(code).hexdigest(),calls,'aligned JAL words to 801d5c04')
    for w in (7,9,12):
        check(*data,w)
    print('CR or LF adds 18, CR LF adds 36. Tab sets X offset 128. Pre-transform units.')
    print('Mock metrics and stubbed sprite submission. Live callers, clipping and wrapping upstream untested.')
