"""Verify native menu packets on the PS1 Layout 240p renderer and stress one Type 128 path."""
from pathlib import Path
from hashlib import sha256
from cached_text import CHARS, extract
from native_items import Native, FullPage, Inventory
from description_records import Transform
from build_ps1_layout import name
from test_origins import modules
from test_ps1_layout import Frame, unpack_pairs


def native_quads(f,commands):
    raw = f.draw(commands)
    result = unpack_pairs(raw)
    assert len(result)==len(commands)
    for cmd,out in zip(commands,result):
        assert len(cmd)==9 and cmd[0]>>24==0x2c
        assert out[::2]==cmd[::2]
        height = (cmd[5]-cmd[1])>>16
        assert all((a&65535)==(b&65535) and (cmd[1]>>17)+(i//2)*((height+1)//2)==(b>>16)
                   for i,(a,b) in enumerate(zip(cmd[1::2],out[1::2])))
        assert out[1]>>16 < out[5]>>16
    return len(raw)-len(commands)


def check(data, bank, gfx):
    main,_,_,overlay = data
    f = Frame(main,b'',0,0,0,0)
    for mode in (3,4):
        q = Native(overlay,b'',mode,0,0,0)
        f.mode = mode
        count = total = dual = 0
        for i in range(1,(len(bank[mode][1])-1)//3):
            cmds,_ = q.trace(gfx,bank[mode],i)
            if cmds:
                dual += native_quads(f,cmds)
                count += 1
                total += len(cmds)
        print('Equipment' if mode==3 else 'Items',count,'nonempty slots,',total,
              'inputs,',dual,'second samples. X, palette, source UV and order checked.')
    p = FullPage(overlay,b'',4,0,0,0)
    p.slots = Inventory(overlay,b'',4,0,0,0).entries(((1<<15)-1)<<36)
    p.row = 14
    p.label = bytes(32+CHARS[c] for c in 'M'+'i'*17)
    body,_ = p.trace(gfx,bank[4],51)
    cmds = p.name_packets+body
    assert len(cmds)==330
    native_quads(f,cmds)
    print('PS1 Layout 240p retained all 330 quads in the synthetic M-name inventory.')
    return cmds


if __name__ == '__main__':
    import sys
    from build_party_hp import resources
    from party_spacing import decoded_overlay, BASE_PATCHES
    from build_equipment_spacing import Sectors,Target
    from build_menu_type import MAIN_SIZE, FONT_SIZE
    p1,p2,out,prior = map(Path,sys.argv[1:])
    for disc,base in enumerate((p1,p2),1):
        patch = (out/(name(False)+str(disc)+'.bps')).read_bytes()
        old = (prior/f'Chrono_Cross_0888_Type128_Disc{disc}.bps').read_bytes()
        assert sha256(old).hexdigest()==('43c54b49b83c4f958d1a79ef6204265a82d3a304d3d95b502355170af2c6081e',
                                       'e5dc21a2412026e634f7c4b111a59da8053524392813fdb040a8e05d9758e703')[disc-1]
        assert sha256(base.read_bytes()).hexdigest()==BASE_PATCHES[disc]
        a,_,g=resources(base.read_bytes())
        s = Sectors(Target(a.source,patch))
        data_gfx = s.payload(5113,0x43c10,len(g))
        start = int.from_bytes(s.payload(24,6184*4,4),'little') & 0x7fffff
        c = decoded_overlay(s.payload(start,4096,36*2048))[0]
        direct = s.payload(263,0,MAIN_SIZE),s.payload(279,0,FONT_SIZE),s.payload(937,0,4096),c
        banks = extract(patch)
        prior_data = modules(old)
        if disc==1:
            first = direct,data_gfx,banks,prior_data
        else:
            assert first == (direct,data_gfx,banks,prior_data)
    cmds = check(direct,banks,data_gfx)
    q = Transform(prior_data[0],prior_data[2],4,0,0,0)
    _,n,error,rows = q.prepare(prior_data[1],cmds)
    assert n==320 and error and not q.output and not rows
    print('Type 128 with the same input hit the 320 record limit. Actual inventory reachability unknown.')
