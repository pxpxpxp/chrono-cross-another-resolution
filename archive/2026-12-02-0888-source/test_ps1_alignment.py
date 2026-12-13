"""Verify the full-intensity alignment in the actual R3 and R4 packet streams."""
from pathlib import Path
from string import ascii_letters
from collections import defaultdict, Counter
from hashlib import sha256
import sys

from build_ps1_layout import name
from cached_text import CHARS, extract
from native_items import graphics, descriptor
from test_origins import modules
from test_ps1_layout import Frame
from test_ps1_stride import expected, LineTrace
from test_recovery import packet


def alphabet(main, g):
    f=Frame(main,b'',0,0,0,0)
    samples=[]
    for page,pal in [(8,0x2c20),(10,0x2c28)]:
        for y in (88,89):
            for letter in ascii_letters:
                d=descriptor(g,CHARS[letter])
                desc=(*d[:3],pal,*d[4:6],page)
                c=packet(desc,44,y,True)[0]
                samples.append(c)
                want=expected(c)
                for form in (True,False):
                    cmds=packet(desc,44,y,form)
                    assert f.draw(cmds)==cmds[:-1]+want
                    for color in (0x72a2cc,0x658070,0x979797):
                        cmds[-1]=(cmds[-1][0]&0xff000000|color,*cmds[-1][1:])
                        out=f.draw(cmds)
                        assert out==cmds[:-1]+[(0x2c000000|color,*want[1][1:])],(letter,y,page,form,out)
    print(len(samples)*2,'neutral and',len(samples)*6,'colored or boosted alphabet probes agree on the primary sample')
    stream=(samples*4)[:820]
    both=f.draw(stream[:819])
    fallback=f.draw(stream)
    assert len(both)==1638 and len(fallback)==820
    assert fallback[:819]==both[1::2]
    assert fallback==[expected(c)[1] for c in stream]
    print('819 dual and 820 fallback quads retain the primary draw, including both letter cases and pages')


def indexed(old,new,gfx,bank):
    table={descriptor(gfx[0x8d3c:],CHARS[c])[2] for c in ascii_letters}
    assert len(table)==52
    for mode,menu in ((3,'Equipment'),(4,'Items')):
        q=LineTrace(new[3],b'',mode,0,0,0)
        frames=[Frame(d[0],b'',mode,0,0,0) for d in (old,new)]
        summary=Counter()
        for slot in range(1,(len(bank[mode][1])-1)//3):
            q.lines=[]
            cmds,_=q.trace(gfx,bank[mode],slot)
            if not cmds:
                continue
            assert len(q.lines)==len(cmds)
            results=[frame.draw(cmds) for frame in frames]
            assert all(len(draws)==len(cmds)*2 for draws in results)
            lines=defaultdict(lambda:[set(),set()])
            for i,c in enumerate(cmds):
                if c[2]&65535 not in table:
                    continue
                summary['letters']+=1
                for rev,draws in enumerate(results):
                    fg=draws[2*i+1]
                    assert fg[0]==0x2c808080
                    phase=(fg[2]-c[2])//256
                    assert phase in (0,1)
                    if rev:
                        assert phase==1
                    lines[q.lines[i]][rev].add(phase)
            for before,after in lines.values():
                summary['lines']+=1
                summary['mixed_R3']+=len(before)>1
                summary['mixed_R4']+=len(after)>1
        assert summary['mixed_R3']>0 and summary['mixed_R4']==0
        print(menu,dict(summary))
    print('A mixed line means more than one primary texture row parity among letters. No pixel or reachability inference.')


if __name__=='__main__':
    out,prior=map(Path,sys.argv[1:])
    p=(out/(name(False)+'1.bps')).read_bytes()
    before=prior.read_bytes()
    assert sha256(before).hexdigest()=='b2512b83b5200a68e68fd8849abe7a6f7242b8df4990bdc0e58b953cd349e56d'
    new,gfx,bank=modules(p),graphics(p),extract(p)
    assert gfx==graphics(before) and bank==extract(before)
    alphabet(new[0],gfx[0x8d3c:])
    indexed(modules(before),new,gfx,bank)
