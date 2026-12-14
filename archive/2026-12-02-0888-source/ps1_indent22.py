"""R22. Restore US Key Items origins and fit Einlanzer's third row locally."""
from hashlib import sha256
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import iter_unpack, pack, unpack_from
import sys

from cached_text import extract
from ps1_card20 import BASE, STEM, assemble, install, modules, require
from verify_r21 import DISCS, check_sectors

CODE = '625ce2a9b3ab63e781cd336333325ff4c74a8341e3cafd77cb04b89f9fc473fc'
HELPER = 0x801f4f88   # following the R21 title helper, in the retired substitution path
BLANK = 0x801d594c


def update(code):
    require(sha256(code).hexdigest() == CODE, 'Unexpected R21 menu overlay')
    body, = assemble([(HELPER, Path(__file__).with_suffix('.s').read_text())])
    require(len(body) == 44 and unpack_from('<II', code, HELPER-BASE-8) ==
            (0x0807d699, 0), 'Expected end of R21 sampler')
    # Refuse any jump, branch or pointer to the space being reclaimed.
    for i,(w,) in enumerate(iter_unpack('<I', code)):
        pc, op = BASE+4*i, w>>26
        dest = w
        if op in (2,3):
            dest = ((pc+4)&0xf0000000) | ((w & 0x3ffffff)<<2)
        elif op in (1,4,5,6,7):
            dest = pc+4+4*(((w & 65535)^32768)-32768)
        require(not HELPER <= dest < HELPER+len(body), 'Occupied helper location')
    changes = [(HELPER-BASE,body)]
    # R6 moved these blocks by +25 and -4. The heading string already
    # contains 5 leading blanks. Restore the same +8 pen for every line.
    for pc,old,new in [(0x801e77b4,0x26e50021,0x26e50008),
                       (0x801e77c0,0x26e50004,0x26e50008),
                       (BLANK,0x26520004,0x08000000 | ((HELPER>>2)&0x3ffffff))]:
        require(unpack_from('<I', code, pc-BASE)==(old,), 'Unexpected instruction')
        changes.append((pc-BASE,pack('<I',new)))
    for pc,w in [(0x801d57f8,0xafbf0038),(0x801d5800,0xafb30024),
                 (BLANK+4,0x92220000),(BLANK+8,0),(0x801e77a4,0x26730001),
                 (0x801e77cc,0x0c0755f1)]:
        require(unpack_from('<I', code, pc-BASE)==(w,), 'Unexpected draw ABI at '+hex(pc))
    out = bytearray(code)
    for off,block in changes:
        out[off:off+len(block)] = block
    return bytes(out),changes


def build(src,patch,d):
    require((sha256(src).hexdigest(),sha256(patch).hexdigest()) == DISCS[d],
            'Expected verified R21 and clean US disc')
    check_sectors(src)
    bank,offsets = extract(patch)[4]
    line = bank[offsets[20]:offsets[21]-1]
    require(line.count(32)==5 and all(32<=ch<190 for ch in line), 'Check line 20')
    parts = modules(patch)
    new,changes = update(parts[3])
    return install(src,patch,d,parts,new,changes)


if __name__=='__main__':
    old,one,two,dest = map(Path,sys.argv[1:])
    patches = {}
    for d,path in enumerate((one,two),1):
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            patches[d] = build(src,(old/STEM.format(21,d)).read_bytes(),d)
    dest.mkdir(exist_ok=False)
    for d,p in patches.items():
        (dest/STEM.format(22,d)).write_bytes(p)
