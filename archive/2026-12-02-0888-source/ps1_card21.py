"""R21. Align rounded capitals in the title card renderer on verified R20."""
from hashlib import sha256
from mmap import mmap, ACCESS_READ
from pathlib import Path
from struct import iter_unpack, pack, unpack_from
import sys

from ps1_card20 import BASE, STEM, assemble, install, modules, require
from verify_r20 import DISCS, check_sectors

CODE = 'fa6cb138efcaec52ff1fdb39c9666beeda5fe91cce16d058a10592b10e48e4b7'
ENTRY = 0x801f4f10
HOOK = 0x801f5680


def no_callers(code,size):
    # The old substitution function was disabled at R16. Reject any
    # remaining direct transfer or absolute pointer to its prefix.
    for i,(word,) in enumerate(iter_unpack('<I',code)):
        pc = BASE + 4*i
        op = word >> 26
        if op in (2,3):
            dest = ((pc+4)&0xf0000000)|((word&0x3ffffff)<<2)
        elif op in (1,4,5,6,7):
            dest = pc+4+4*(((word&65535)^32768)-32768)
        else:
            dest = word
        require(not ENTRY<=dest<ENTRY+size, 'Old font substitution entry is referenced')


def update(code):
    require(sha256(code).hexdigest()==CODE,'Wrong R20 overlay')
    body, = assemble([(ENTRY,Path(__file__).with_suffix('.s').read_text())])
    require(len(body)==120,'Helper budget')
    no_callers(code,len(body))
    # Redirect only the non-15-row branch. Retain its original load delay.
    pc = HOOK-BASE
    require(unpack_from('<III',code,pc-4)==(0x38630f00,0x14600009,0x9666001a),
            'Expected R20 source height check')
    disp = (ENTRY-HOOK-4)//4
    require(-32768<=disp<=32767,'Branch out of range')
    changes = [(ENTRY-BASE,body),(pc,pack('<I',0x14600000|(disp&65535)))]
    updated = bytearray(code)
    for offset,block in changes:
        updated[offset:offset+len(block)] = block
    return bytes(updated),changes


def build(source,patch,disc):
    require((sha256(source).hexdigest(),sha256(patch).hexdigest())==DISCS[disc],
            'Expected paired R20 patch and clean US BIN')
    check_sectors(source)
    parts = modules(patch)
    updated,changes = update(parts[3])
    return install(source,patch,disc,parts,updated,changes)


if __name__=='__main__':
    parent,one,two,out = map(Path,sys.argv[1:])
    results = {}
    for d,path in enumerate((one,two),1):
        with path.open('rb') as f,mmap(f.fileno(),0,access=ACCESS_READ) as src:
            results[d] = build(src,(parent/STEM.format(20,d)).read_bytes(),d)
    out.mkdir(exist_ok=False)
    for d,data in results.items():
        (out/STEM.format(21,d)).write_bytes(data)
