"""Build the private PS1 Layout pair from the pinned December 2 pair."""
from hashlib import sha256
from pathlib import Path
from struct import pack

from build_equipment_spacing import Sectors, Target, compose
from build_menu_type import CHECK_LOAD, MAIN_COPIES, MAIN_SIZE, FONT_SIZE, fnv, load_t3, replace, stage
from build_party_hp import resources, update, verify_mapping
from party_spacing import BASE_PATCHES, PAYLOAD, SOURCE_CRC, require
from ps1_asm import assemble

BASE = 0x8018a200
ENTRY = 0x8018aa00
DETAIL = 0x8018a4b4


def name(interlace):
    return 'Chrono_Cross_PS1_Layout_' + ('480i_R2' if interlace else '240p_R4') + '_Disc'


def install(main):
    require(sum(main) == 0xce8af, 'Unexpected base')
    # Leave acquire/release, suspended-state paths, counters and epilogue intact.
    addr = ENTRY-BASE
    helper,body = assemble([(DETAIL,Path(__file__).with_name('ps1_clearance.s').read_text()),
                            (ENTRY,Path(__file__).with_name('ps1_layout.s').read_text())])
    require(DETAIL+len(helper)<=0x8018a574, 'Clearance code touches suspended path')
    main = main[:DETAIL-BASE]+helper+main[DETAIL-BASE+len(helper):]
    require(ENTRY+len(body) <= 0x8018b200, 'Renderer exceeds the displaced drawing loop')
    op = pack('<II', 0x08000000 | ((ENTRY >> 2) & 0x3ffffff), 0)
    main = replace(main, 0x8018a4ac-BASE, pack('<II',0x3c018019,0x8c22e000), op)
    return main[:addr]+body+main[addr+len(body):]


def prepare(base, code, gfx, interlace):
    s = Sectors(base)
    main, font = s.payload(263,0,MAIN_SIZE), s.payload(279,0,FONT_SIZE)
    require(fnv(font)==0x96dbee3d, 'Wrong helper')
    new = main if interlace else install(main)
    # Reverse the three coordinates already recovered by PartialSource.
    revised = replace(code, 9*PAYLOAD+476, b'\x51', b'\x54')
    revised = replace(revised, 9*PAYLOAD+596, b'\x5d', b'\x60')
    sprites = replace(gfx, 0x34d8, b'\x70', b'\x72')
    for sector, offset in ((1068,0),(5113,0x43c10)):
        require(s.payload(sector, offset+0x34d8, 1, b'\x72') == b'\x70', 'M.RES. mismatch')
    if interlace:
        from ps1_interlace import native
        revised = native(s,revised)
        return update(base,code,gfx,revised,sprites,sectors=s)
    # The native glyphs can reach 20 rows. Keep the Type 126 24-row
    # Equipment pitch on the compact display. Leave the 480i overlay stock.
    from description_origins import origins
    revised = origins(revised,s)
    before, after = load_t3(sum(main)), load_t3(sum(new))
    revised = replace(revised, CHECK_LOAD, before, after)
    for lba, off in MAIN_COPIES:
        require(s.payload(lba,off,len(main),new)==main, 'Main mismatch')
    for lba in (1007,5188):
        require(s.payload(lba,1636,8,after)==before, 'Overlay mismatch')
    require(s.payload(5113,112,8,pack('<II',sum(new),fnv(font))) ==
            pack('<II',sum(main),fnv(font)), 'Cached sum mismatch')
    for index in (6185,6189):
        stage(s,index,main+font,new+font)
    return update(base,code,gfx,revised,sprites,sectors=s)


def build(path, disc, interlace):
    data = path.read_bytes()
    require(sha256(data).hexdigest()==BASE_PATCHES[disc], 'Use the December 2 Lighter pair')
    base, code, gfx = resources(data)
    edits = prepare(base,code,gfx,interlace)
    result = Target(base.source, compose(base,edits))
    verify_mapping(base,result,edits)
    require(int.from_bytes(result.patch[-12:-8],'little')==SOURCE_CRC[disc], 'Wrong disc')
    print(name(interlace)+str(disc),sha256(result.patch).hexdigest(),len(edits),'bytes changed vs Lighter')
    return result.patch


if __name__ == '__main__':
    import sys
    one,two,out = map(Path,sys.argv[1:])
    patches = {name(variant)+str(i): build(path,i,variant) for variant in (True,False)
               for i,path in enumerate((one,two),1)}
    out.mkdir(exist_ok=False)
    for stem,patch in patches.items():
        (out/f'{stem}.bps').write_bytes(patch)
