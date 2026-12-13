"""Elements inverted quantity badge. Replace only the R11 drawing loop and branch displacements."""
from pathlib import Path
from ps1_asm import assemble
from build_ps1_layout import BASE, ENTRY, DETAIL
from party_spacing import require


def install(main):
    result = bytearray(main)
    def segments(file):
        return assemble([(pc,Path(__file__).with_name(f).read_text())
                         for pc,f in [(DETAIL,'ps1_clearance.s'),(ENTRY,file)]])
    old = segments('ps1_symbols.s')
    new = segments('ps1_badge.s')
    for pc,prior,after,end in zip((DETAIL,ENTRY),old,new,(0x8018a574,0x8018b200)):
        i = pc-BASE
        require(main[i:i+len(prior)]==prior and pc+len(after)<=end,'Wrong renderer or bounds')
        result[i:i+len(after)] = after
    return bytes(result)


from hashlib import sha256
from struct import pack
import sys
from build_menu_type import MAIN_COPIES, CHECK_LOAD, stage, load_t3, replace
from ps1_margins import Headers, Target, Sectors, compose, verify_mapping, STEM, modules, rewrite_block, PAYLOAD
from verify_r11 import DISCS


def build(p,d):
    require(sha256(p).hexdigest()==DISCS[d][1],'Expected pinned US R11')
    main,font,_,code = modules(p)
    new = install(main)
    checked = replace(code,CHECK_LOAD,load_t3(sum(main)),load_t3(sum(new)))
    # Refresh both direct and both compressed overlay checks before the module copies.
    partial = rewrite_block(p,d,code,checked,Headers(p),CHECK_LOAD//PAYLOAD*PAYLOAD,12,direct=(CHECK_LOAD%PAYLOAD,8))
    source = Headers(partial)
    old = Target(source,partial)
    sectors = Sectors(old)
    for sector,off in MAIN_COPIES:
        require(sectors.payload(sector,off,len(main),new)==main,'Unexpected main copy')
    require(sectors.payload(5113,112,4,pack('<I',sum(new)))==pack('<I',sum(main)),'Cache sum mismatch')
    for idx in (6185,6189):
        stage(sectors,idx,main+font,new+font)
    edits = dict(sectors.edits())
    result = Target(source,compose(old,edits))
    verify_mapping(old,result,edits)
    print('Final',STEM.format(12,d),sha256(result.patch).hexdigest(),len(edits),'module/cache byte changes')
    return result.patch


if __name__=='__main__':
    src,out = map(Path,sys.argv[1:])
    pair = {d:build((src/STEM.format(11,d)).read_bytes(),d) for d in (1,2)}
    out.mkdir(exist_ok=False)
    for d,p in pair.items():
        (out/STEM.format(12,d)).write_bytes(p)
