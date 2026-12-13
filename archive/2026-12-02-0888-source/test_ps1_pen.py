"""Host-step measurement and drawing with the original PS1 directory. No GPU or live screens."""
from pathlib import Path
from collections import Counter
from string import ascii_letters
from struct import unpack_from
import sys

from build_party_hp import BASE
from cached_text import CHARS
from menu_type import strings
from native_items import FONT, QUADS, Native, descriptor, graphics
from ps1_tracking import STEM
from test_alphabet import TEXT, run
from test_origins import modules


class Pen(Native):
    stops=()

    def start(self,r,m):
        r[4:8]=[TEXT,32,64,0x808080]
        r[29]=0xc000
        self.regions=((FONT,self.gfx[0x8d3c:]),(BASE,self.main))
        m.update({0x800e6908:FONT,0x8007ee0c:0,0x1f800014:QUADS,0x801f40d4:128})
        self.commands=[]
        self.calls=[]
        self.ids=[]
        for i in range(0xbf00,0xc020,4):
            m[i]=0
        for i in range(QUADS,QUADS+128*40,4):
            m[i]=0
        return self.begin

    def observe(self,pc,r,m):
        if pc==0x801d562c:
            self.ids.append(self.directory[r[6]-FONT])
        if pc==0x800113a4:
            super().observe(pc,r,m)

    def case(self,txt,pc):
        self.begin=pc
        end=run(b'',txt,0,0,True,call=self)[0]
        assert len(self.ids)==len(self.commands)
        return end,self.ids,self.commands

    def setup(self,gfx):
        self.gfx=gfx
        self.directory={unpack_from('<H',gfx,0x8d3c+10+2*i)[0]:i for i in range(1,160)}


def check(old,new):
    p,q=[(folder/STEM.format(rev,1)).read_bytes() for folder,rev in ((old,4),(new,5))]
    m,f,_,c=modules(p)
    gfx=graphics(p)
    pens=[Pen(code,b'',0,0,0,0) for code in (c,modules(q)[3])]
    for pen in pens:
        pen.setup(gfx)

    def compare(text,encoded=False):
        begin=0x801d57c4 if encoded else 0x801d5c04
        msg=''.join(chr(CHARS[ch]+32) if ch!=' ' else ' ' for ch in text) if encoded else text
        old,new=[pen.case(msg,begin) for pen in pens]
        assert old[1]==new[1] and len(old[2])==len(new[2])
        for pen,result in zip(pens,(old,new)):
            measure=pen.case(msg,0x801d5440 if encoded else 0x801d59ac)[0]
            assert result[0]==measure,(text,measure,result[0])
        n=0
        for idx,a,b in zip(old[1],old[2],new[2]):
            n+=idx==63
            assert a[::2]==b[::2] and all(i+n==j for i,j in zip(a[1::2],b[1::2]))
        assert n==text.count('t') and new[0]==old[0]+n
        return n,old,new

    for encoded in (True,False):
        counts=Counter()
        for c in ascii_letters:
            for d in ascii_letters:
                n,a,b=compare(c+d,encoded)
                assert b[1]==[CHARS[c],CHARS[d]]
                gap=lambda x: (x[2][1][1]&65535)-(x[2][0][3]&65535)
                counts['pairs']+=1
                counts['R4_tight']+=gap(a)==0
                counts['R5_tight']+=gap(b)==0
                assert gap(b)==1
        print('Encoded' if encoded else 'ASCII',dict(counts))
    for pen in pens:
        for sample in ("_", "_ _", "_\xdb_", "\xdb_", "__\xdb", "\xdb\xdb", "_\x20\xdb_"):
            drawn=pen.case(sample,0x801d57c4)
            measured=pen.case(sample,0x801d5440)[0]
            assert drawn[0]==measured
            assert drawn[1]==[63 if c=="_" else 4 for c in sample if c!=" "]
    print('All 52 x 52 pairs on both paths have one clear column between cells.')
    samples,names=strings(m,f)
    samples['Customize']+=names
    for menu,entries in samples.items():
        shifts=[compare(s)[0] for s in entries]
        print(menu,len(entries),'string probes,',sum(x>0 for x in shifts),'grew, max',max(shifts),'pixels')
    pos=0x1934
    for _ in range(28):
        end=gfx.index(0,pos+1)
        one,two=gfx[pos+1:end].decode('ascii').split('\r')
        pos=end+2
        a,b=compare(one)[2],compare(two)[2]
        for control,dy in (('\r',18),('\n',18),('\r\n',36)):
            full=pens[1].case(one+control+two,0x801d5c04)
            assert full[0]==b[0] and full[1]==a[1]+b[1]
            assert full[2][:len(a[2])]==a[2]
            for x,y in zip(full[2][len(a[2]):],b[2]):
                assert x[::2]==y[::2] and all(r==s+(dy<<16) for r,s in zip(x[1::2],y[1::2]))
    assert pos==0x1ef5
    for separator in ('\t','\n','\r','\r\n',' ','  '):
        for pen in pens:
            a=pen.case('tt'+separator+'t',0x801d5c04)
            b=pen.case('tt'+separator+'M',0x801d5c04)
            assert (a[2][-1][1]-b[2][-1][1])==(0 if pen==pens[1] else -1)
    print('28 chapter pairs measured and drawn separately. CR, LF, CRLF, tab and spaces exercised.')
    print('Recovered strings are routed through the ASCII loop as fixtures. In-game dispatch remains unverified.')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
