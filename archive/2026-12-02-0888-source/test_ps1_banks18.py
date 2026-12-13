"""Rerun the native-ink tests on the verified R18 pair."""
from hashlib import sha256
from ps1_native_ink import texture, Ink, STEM, USFO
from test_origins import modules
from native_items import graphics
from cached_text import extract
from test_ps1_native_ink import banks,alphabet,controller_art,recovery
from pathlib import Path
from verify_r18 import DISCS

def data(folder):
    expected='832e01b0621bf9b5dfb776b2223b79191b2c69e0a0d557e25179771d41f9607e'
    for d in (1,2):
        patch=(folder/STEM.format(18,d)).read_bytes()
        assert sha256(patch).hexdigest()==DISCS[d][1]
        rgb,pixels,drp=texture(patch,expected)
        gfx=graphics(patch)
        assert sha256(gfx).hexdigest()=='8194de22095c719b233acbac75e9756b6641e2cf3056e3e493fdd2e22610cd3b'
        pack=modules(patch),gfx,extract(patch)
        if d==1: first=pack
        else: assert first==pack
        print('US',d,'passed, native USFO SHA-256',USFO,flush=True)
    return *first,Ink(rgb,pixels,drp)
if __name__=='__main__':
    import sys
    if not __debug__: sys.exit('Enable assertions')
    folder,out=map(Path,sys.argv[1:])
    parts=data(folder)
    counts=banks(parts,out)
    alphabet(parts,counts,out)
    controller_art(parts,out)
    recovery(parts,out)
