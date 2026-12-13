"""R2 480i vs R5 240p. Host geometry fixtures and exact indexed call positions."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

from cached_text import extract, CHARS
from menu_type import STRESS, strings
from native_items import graphics, descriptor
from ps1_tracking import STEM
from test_origins import modules
from test_ps1_layout import Frame,unpack_pairs
from test_ps1_samples import MODES
from test_ps1_pen import Pen
from test_ps1_stride import LineTrace
from test_recovery import packet

HASHES=('dffa875e175c93fd8445fc094be7c8b01c9a75b3eb553d40348baf62e378b978',
        'fa7d25096dfbd9111ca5f088beda5b6e0029147422bf45a9ff3a98f995782052')


def compare(old,new):
    for disc in (1,2):
        p=(old/f'Chrono_Cross_PS1_Layout_480i_R2_Disc{disc}.bps').read_bytes()
        q=(new/STEM.format(5,disc)).read_bytes()
        assert sha256(p).hexdigest()==HASHES[disc-1]
        a,b,gfx,bank=modules(p),modules(q),graphics(p),extract(p)
        assert graphics(q)==gfx and extract(q)==bank
        if disc==1:
            first=(a,b,gfx,bank)
        else:
            assert first==(a,b,gfx,bank)
    print('R2 480i companion and R5 240p each agree across US discs, matching original graphics and text banks.')
    examples,names=strings(a[0],a[1])
    examples['Customize']+=names
    pens=[Pen(m[3],b'',0,0,0,0) for m in (a,b)]
    for pen in pens:
        pen.setup(gfx)
    f=Frame(b[0],b'',0,0,0,0)
    for screen,mode in MODES.items():
        labels=examples[screen]+STRESS[screen]
        f.mode=mode
        fixtures=[]
        for text in labels:
            before,after=[pen.case(text,0x801d5c04) for pen in pens]
            assert before[1]==after[1]
            assert all(x[::2]==y[::2] and [v>>16 for v in x[1::2]]==[v>>16 for v in y[1::2]]
                       for x,y in zip(before[2],after[2]))
            fixtures.append(after[2])
        total=Counter()
        for i in range(128):
            # Move one fixture through 128 distinct Y origins. Keep X out
            # of the dedicated equipped-name selector. Do not infer dispatch.
            cmds=fixtures[i%len(fixtures)]
            stream=[]
            for c in cmds:
                parts=tuple(v+((i+8-64)<<16)+200 if j%2 else v for j,v in enumerate(c))
                if mode==6:
                    # Synthetic alternate page and CLUT, same source rectangle.
                    parts=(*parts[:2],(parts[2]&65535)|0x2c280000,parts[3],
                           (parts[4]&65535)|0x000a0000,*parts[5:])
                stream.append(parts)
            out=unpack_pairs(f.draw(stream))
            assert len(out)==len(stream)
            for inp,draw in zip(stream,out):
                t=inp[1]>>16
                h=(inp[5]-inp[1])>>16
                top,bot=draw[1]>>16,draw[5]>>16
                assert top==t//2 and abs(2*(bot-top)-h)<=1
                total[2*top-t]+=1
        print(screen,'128 position fixtures,',sum(total.values()),'glyphs, top shifts in 480i lines',dict(total))
    for mode,label in ((3,'Equipment'),(4,'Items')):
        callers=[LineTrace(m[3],b'',mode,0,0,0) for m in (a,b)]
        f.mode=mode
        counts=Counter()
        for slot in range(1,(len(bank[mode][1])-1)//3):
            for c in callers:
                c.lines=[]
            ref,latest=[c.trace(gfx,bank[mode],slot)[0] for c in callers]
            assert callers[0].lines==callers[1].lines and len(ref)==len(latest)
            if not latest:
                continue
            results=unpack_pairs(f.draw(latest))
            assert len(results)==len(ref)
            for j,(x,z) in enumerate(zip(ref,results)):
                line=callers[0].lines[j]
                shift=(z[1]>>16)-(x[1]>>17)
                assert shift==(4*line if mode==3 else 0)
            for line in set(callers[0].lines):
                counts[line+1]+=1
        print(label,dict(counts),'indexed nonempty lines by position. Offsets from halved R2 origins',
              [0,4,8] if mode==3 else [0,0,0])
    f.mode=3
    for dy in (0,-1,-2):
        bottom=[]
        for c in 'Mygjpq':
            d=descriptor(gfx[0x8d3c:],CHARS[c])
            bottom.append((c,8-(d[5]+1)//2-dy))
            if dy==-2:
                out=f.draw(packet(d,82,260,True))
                assert 138-max(p[5]>>16 for p in out)==bottom[-1][1]
        print('Name offset',dy,'clearance to divider in output rows',dict(bottom))
    print('Negative clearance is box overlap. Zero is adjacent. Host fixtures and packet traces only.')


if __name__=='__main__':
    compare(*map(Path,sys.argv[1:]))
