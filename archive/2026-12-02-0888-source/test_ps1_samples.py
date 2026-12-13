"""Probe the R4 menu overlay with streams of native-sized synthetic commands."""
from pathlib import Path
from struct import unpack_from
from hashlib import sha256
import sys
from build_ps1_layout import name
from native_items import descriptor
from test_origins import modules
from test_ps1_layout import Frame, unpack_pairs, xy
from build_party_hp import resources
from party_spacing import BASE_PATCHES

MODES = {'Main':0, 'Status':1, 'Equipment':3, 'Items':4, 'Elements':2,
         'Profile':1, 'Controller':5, 'Customize':5, 'Memory card':6}


def exercise(main, gfx, *, positional_lift=True):
    # Compare the exact packet list against expected fields. Mode 7 also
    # covers allocation. The Controller and Customize overlay uses mode 5.
    table = gfx[0x8d3c:]
    letters = {}
    for i in range(1,85):
        _,_,uv,_,w,h,_ = descriptor(table,i)
        for k in range(78):
            key,bits = unpack_from('<HH',main,0x3c5c+4*k)
            char = chr(bits&127)
            if key == uv and char.isalpha():
                letters[char] = uv,w,h
    assert len(letters)==52
    names = ['M','m']+sorted(set(letters)-{'M','m'})
    for menu,mode in MODES.items():
        f = Frame(main,b'',mode,0,0,0)
        for trial in range(128):
            if menu=='Elements':
                f.mode = 2 if trial<64 else 7
            page,palette = (10,0x2c28) if mode==6 else (8,0x2c20)
            uv,w,h = letters[names[trial%52]]
            x = 45+(trial*37)%405
            y = 20+(trial*17)%382
            sprite = (0x64808080,xy(x,y),palette<<16|uv,xy(w,h))
            quad = (0x2c808080,xy(x,y),sprite[2],xy(x+w,y),page<<16|(uv+w),
                    xy(x,y+h),uv+(h<<8),xy(x+w,y+h),uv+w+(h<<8))
            tag = (0xe1000000|page,)
            line = (0x40808080,xy(x,y+h+2),xy(x+w+7,y+h+2))
            ref = (tag, sprite if trial&1 else quad, line)
            stream = [sum(ref,())] if trial&2 else ref
            raw = f.draw(stream)
            assert len(raw)==4 and raw[1][0]==0x2c404040
            _,glyph,rule = unpack_pairs(raw)
            lift = 2 if (positional_lift and mode==3 and 81<=x<216 and
                         any(start<=y//2<=start+6 for start in (106,130,154,166,178))) else 0
            assert glyph[::2]==quad[::2] and glyph[1::2]==tuple(
                xy(c&65535,y//2-lift+(j//2)*((h+1)//2)) for j,c in enumerate(quad[1::2]))
            assert rule==(line[0],xy(x,(y+h+2)//2),xy(x+w+7,(y+h+2)//2))
        print(menu,'128 synthetic streams passed, A–Z and a–z included')
    # Reject palette mismatches, shading, warped quads, UV seams and flipped sprites.
    q = list(quad)
    for where,value in [(0,0x2e808080),(0,0x2cffffff),(2,0x12340000|uv),
                        (3,q[3]-1),(4,q[4]+1),(6,q[6]+256),(8,q[8]^0x100)]:
        trial = q.copy()
        trial[where] = value
        assert len(f.draw([trial]))==1
    print('Seven negative eligibility checks passed')


if __name__ == '__main__':
    p1,p2,out = map(Path,sys.argv[1:])
    for disc,path in enumerate((p1,p2),1):
        patch = path.read_bytes()
        assert sha256(patch).hexdigest()==BASE_PATCHES[disc]
        _,_,g = resources(patch)
        m = modules((out/(name(False)+str(disc)+'.bps')).read_bytes())[0]
        if disc==1:
            previous = m,g
        else:
            assert (m,g)==previous
    print('Shared installed code and source character descriptors verified.')
    exercise(m,g)
