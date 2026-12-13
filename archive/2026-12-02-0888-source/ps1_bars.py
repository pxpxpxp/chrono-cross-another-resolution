"""R13. Restore the miniature bars and place equipped names at their callers."""
from hashlib import sha256
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import pack, unpack
import sys

from audit_hp_spacing import repack
from build_menu_type import MAIN_COPIES, CHECK_LOAD, stage, load_t3, replace
from build_party_hp import BASE as OVERLAY
from build_ps1_layout import BASE, ENTRY, DETAIL
from party_spacing import decoded_overlay, require
from ps1_asm import assemble
from ps1_margins import Target, Sectors, compose, verify_mapping, STEM, modules, PAYLOAD
from verify_r12 import DISCS, check_sectors

# Original Y offsets in 480-line units. Weapon, armor and three accessories.
# X, text content, pitch, encoded/ASCII advances and native textures stay fixed.
CALLERS = {
    0x801dcea8: (0x24c60010, 0x24c6000c),  # Status weapon, draw delay slot
    0x801dcebc: (0x24110010, 0x2411000c),  # Status armor and accessory base
    0x801e666c: (0x24110010, 0x2411000c),  # Equipment, replaces the R3 shift
}


def install(main):
    def source(name):
        return Path(__file__).with_name(name).read_text()
    helper, loop = source('ps1_clearance.s'), source('ps1_badge.s')
    before = assemble([(DETAIL,helper), (ENTRY,loop)])
    select = 'xori $at,$t8,0x2c20\n    beq $at,$zero,names'
    require(loop.count(select)==1 and helper.count('names:')==1, 'Wrong R12 source')
    loop = loop.replace(select,'xori $at,$t8,0x36f6\n    beq $at,$zero,bars')
    helper = helper.split('names:')[0] + source('ps1_bars.s')
    after = assemble([(DETAIL,helper), (ENTRY,loop)])
    for pc,old,new,end in zip((DETAIL,ENTRY), before, after, (0x8018a574,0x8018b200)):
        require(pc+len(old)==end and len(new)<=len(old), 'Renderer budget')
        main = replace(main, pc-BASE, old, new.ljust(len(old),b'\0'))
    return main


def revise(code, main, new, *, original_origins=False):
    for pc,(old,word) in CALLERS.items():
        # R14 keeps the original offsets in both menus. R13's renderer
        # already bypasses the older per-glyph Equipment shift.
        require(unpack('<I',code[pc-OVERLAY:pc-OVERLAY+4])[0]==old, 'Name caller mismatch')
        if not original_origins:
            code = replace(code,pc-OVERLAY,pack('<I',old),pack('<I',word))
    return replace(code,CHECK_LOAD,load_t3(sum(main)),load_t3(sum(new)))


def build(p, source, d, *, original_origins=False):
    require(sha256(p).hexdigest()==DISCS[d][1] and sha256(source).hexdigest()==DISCS[d][0],
            'Expected R12 and the corresponding clean US disc')
    check_sectors(source)
    main,font,head,code = modules(p)
    new = install(main)
    updated = revise(code,main,new,original_origins=original_origins)
    prior = Target(source,p)
    s = Sectors(prior)
    for start in (939,5120):
        for offset,length in [(pc-OVERLAY,4) for pc in CALLERS]+[(CHECK_LOAD,8)]:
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
    r12,disc1,disc2,out = map(Path,sys.argv[1:])
    pair = {}
    for d,path in enumerate((disc1,disc2),1):
        with path.open('rb') as f, mmap(f.fileno(),0,access=ACCESS_READ) as src:
            pair[d]=build((r12/STEM.format(12,d)).read_bytes(),src,d)
    out.mkdir(exist_ok=False)
    for d,p in pair.items():
        (out/STEM.format(13,d)).write_bytes(p)
