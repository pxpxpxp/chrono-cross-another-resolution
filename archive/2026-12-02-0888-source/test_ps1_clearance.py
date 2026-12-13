"""Check the name positions against the five observed Equipment calls."""
from pathlib import Path
from struct import unpack_from
import sys
from build_ps1_layout import name
from cached_text import CHARS
from name_caller import Slots
from native_items import graphics,descriptor
from test_origins import modules
from test_ps1_layout import Frame,unpack_pairs
from test_recovery import packet


def check(data,gfx):
    main,_,head,code = data
    slots = Slots(main,head,3,0,0,0).origins(code)
    source = [212,260,308,332,356]
    assert slots==[(i,82,y,0x808080) for i,y in enumerate(source)]
    print('Five native equipped-name calls at X 82, Y',source)
    f = Frame(main,b'',3,0,0,0)
    g = gfx[0x8d3c:]
    table = gfx[0x3090:]
    count=0
    for group,divider in zip(source,(0x3e08,0x3f44,0x4008,0x4038,0x402c)):
        rule = unpack_from('<hhHHBBH',gfx,divider)
        rule_top = (group-16 if group<=308 else 292)+rule[1]
        assert rule_top==group+16
        for ch in 'MmWygpq0i.-,':
            desc = descriptor(g,CHARS[ch])
            for x in (82,130,198):
                for form in (True,False):
                    inp=packet(desc,x,group,form)
                    out=unpack_pairs(f.draw(inp))[-1]
                    assert out[1]&65535==x+desc[0]
                    assert out[1]>>16==(group+desc[1])//2-2
                    assert out[5]>>16<=rule_top//2
                    count+=1
    print(count,'name probes. M clears the rule by two rows and y ends immediately above it.')
    for mode in range(8):
        f.mode=mode
        for n in (7,47,52,110):
            k=unpack_from('<H',table,10+2*n)[0]
            items=[unpack_from('<hhHHBBH',table,k+4+12*j) for j in range(unpack_from('<I',table,k)[0])]
            line,=[d for d in items if d[2]==0x1158]
            for form in (True,False):
                out = f.draw(packet(line,42,42,form))[-1]
                assert out[0]==0x2c484848 and out[5]-out[1]==65536
                assert out[1]&65535==50 and out[1]>>16==33
                for j in (2,3,4,5,6):
                    changed=list(line)
                    changed[j]+=1
                    assert f.draw(packet(changed,42,42,form))[-1][0]==0x2c808080
    print('64 exact party rules reduced to 72/128 intensity. 320 near matches unchanged.')
    count=0
    for mode in range(8):
        f.mode=mode
        for x in (80,81,215,216):
            for y in (210,212,224,226,258,260,272,274,306,308,320,322,330,332,344,346,354,356,368,370):
                pos=f.draw(packet(descriptor(g,30),x,y,True))[0][1]
                shift=2 if mode==3 and 81<=x<216 and any(v<=y<=v+12 for v in source) else 0
                assert pos&65535==x and pos>>16==y//2-shift
                count+=1
    print(count,'mode and boundary probes passed')


if __name__=='__main__':
    for disc in (1,2):
        patch = (Path(sys.argv[1])/(name(False)+str(disc)+'.bps')).read_bytes()
        data,gfx=modules(patch),graphics(patch)
        if disc==1:
            first=data,gfx
        else:
            assert first==(data,gfx)
    check(data,gfx)
