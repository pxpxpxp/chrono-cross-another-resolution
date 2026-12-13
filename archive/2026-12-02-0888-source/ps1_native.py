"""R16. Use the resident PS1 lettering for card prompts, name entry and party loads."""
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import pack, unpack
import sys

from audit_hp_spacing import repack
from build_menu_type import MAIN_COPIES, CHECK_LOAD, stage, load_t3, replace
from build_party_hp import BASE as OVERLAY
from build_ps1_layout import BASE
from party_spacing import decoded_overlay, require
from ps1_asm import assemble
from ps1_margins import Target, Sectors, compose, verify_mapping, STEM, modules, PAYLOAD
from verify_r15 import DISCS, check_sectors

TITLE = 0x801f5668 - OVERLAY
NAME = 0x801d69ac
NAME_END = 0x801d751c
NAME_HASH = '31749726ed6df02914cac6119699a2bddefb5ad488177d82001f2010b6842abd'


def naming():
    parts = Path(__file__).with_name('ps1_naming.s').read_text()
    prologue, grid = parts.split('# converter')
    grid, epilogue = grid.split('# restore')
    base = Path(__file__).with_name('ps1_layout.s').read_text()
    # The last native keyboard row has blank rows 14 and 15. Stop
    # before the V seam even on the second sample (240 + 14 + 1).
    base = base.replace('dimensions:', '''dimensions:
    xori $at,$a2,124
    bne $at,$zero,normal_size
    nop
    lw $t4,8($a0)
    lui $at,0x3231
    ori $at,$at,0xf000
    srl $t4,$t4,8
    sll $t4,$t4,8
    bne $at,$t4,normal_size
    nop
    addiu $t3,$zero,14
normal_size:''')
    base = base[:base.index('\nshade:')] + '\nshade:\n' + grid + base[base.index('\nfilter:'):]
    # R4 had a branch in a branch delay slot at the native height check.
    # Keep the two decisions separate on the R3000, as in the R15 loop.
    base = base.replace('bne $t2,$t5,emit\nnative:', 'bne $t2,$t5,emit\n    nop\nnative:')
    require(base.count('j 0x8018b508')==2, 'Return sites')
    base = base.replace('j 0x8018b508','beq $zero,$zero,ret_name')
    body, = assemble([(NAME,prologue+base+epilogue)])
    require(len(body)<=NAME_END-NAME, 'Name renderer budget')
    return body.ljust(NAME_END-NAME,b'\0')


def install(main):
    # Unreachable R3 conversion body. The later entry at a7a8 stays intact.
    start = 0x8018a5fc
    first, last = Path(__file__).with_name('ps1_suspended.s').read_text().split('# end hook')
    prefix, = assemble([(start,first)])
    finish = start+len(prefix)
    suffix, = assemble([(finish,last)])
    require(finish+len(suffix)<=0x8018a7a8, 'Suspended helper budget')
    def redirect(data, pc, old, target):
        jump, = assemble([(pc,f'j {target}\nnop')])
        return replace(data,pc-BASE,pack('<2I',*old),jump)
    main = redirect(main,0x8018a5a8,(0x00402825,0x0220c825),start)
    main = redirect(main,0x8018b17c,(0x08062d42,0x02808825),finish)
    body = prefix+suffix
    return main[:start-BASE]+body+main[start-BASE+len(body):]


def build(p, source, d):
    require(sha256(p).hexdigest()==DISCS[d][1] and sha256(source).hexdigest()==DISCS[d][0],
            'Expected R15 and the corresponding clean US disc')
    check_sectors(source)
    main,font,head,code = modules(p)
    new = install(main)
    updated = replace(code,CHECK_LOAD,load_t3(sum(main)),load_t3(sum(new)))
    updated = replace(updated,TITLE,pack('<I',0x0c07d3c4),pack('<I',0x1021))
    prior = Target(source,p)
    s = Sectors(prior)
    require(sha256(s.payload(920,0,16*PAYLOAD)).hexdigest()==NAME_HASH,'Name overlay')
    s.payload(920,NAME-OVERLAY,NAME_END-NAME,naming())
    for start in (939,5120):
        for offset,length in [(TITLE,4),(CHECK_LOAD,8)]:
            span = slice(offset,offset+length)
            require(s.payload(start,offset,length,updated[span])==code[span], 'Overlay mismatch')
    for sector,off in MAIN_COPIES:
        require(s.payload(sector,off,len(main),new)==main, 'Renderer copy mismatch')
    require(s.payload(5113,112,4,pack('<I',sum(new)))==pack('<I',sum(main)), 'Cache checksum')
    packed = repack(updated)
    require(decoded_overlay(packed,len(code),True)[0]==updated,'Overlay repack failed')
    for i in (6184,6188):
        lo,hi = unpack('<II',s.payload(24,i*4,8))
        a,b = lo&0x7fffff,hi&0x7fffff
        budget = (b-a)*PAYLOAD-4096
        data = s.payload(a,4096,budget)
        used = (int.from_bytes(data[:4],'little')+7)&~7
        require(decoded_overlay(data,len(code),True)[0]==code and not any(data[used:])
                and budget-used==(lo>>24)*8, 'Staged overlay mismatch')
        free = (budget-len(packed))//8
        require(0<=free<=255, 'Staged overlay budget')
        s.payload(a,4096,budget,packed.ljust(budget,b'\0'))
        s.payload(24,i*4+3,1,bytes([free]))
        stage(s,i+1,main+font,new+font)
    edits = dict(s.edits())
    result = Target(source,compose(prior,edits))
    verify_mapping(prior,result,edits)
    require(modules(result.patch)==(new,font,head,updated),'Installed code differs')
    print('US',d,len(s.edited),'sectors',len(edits),'bytes',sha256(result.patch).hexdigest())
    return result.patch


if __name__=='__main__':
    r15,disc1,disc2,out = map(Path,sys.argv[1:])
    pair = {}
    for d,path in enumerate((disc1,disc2),1):
        with path.open('rb') as f, mmap(f.fileno(),0,access=ACCESS_READ) as src:
            pair[d]=build((r15/STEM.format(15,d)).read_bytes(),src,d)
    out.mkdir(exist_ok=False)
    for d,p in pair.items():
        (out/STEM.format(16,d)).write_bytes(p)
